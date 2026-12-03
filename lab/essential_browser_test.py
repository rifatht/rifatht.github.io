"""Test user workflows with local data; external providers intentionally blocked.
Requires playwright, bs4, pyshp, rasterio, numpy, shapely."""
from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
from io import BytesIO
from zipfile import ZipFile
from rasterio.io import MemoryFile
from shapely.geometry import shape
import shapefile, numpy as np, shutil, os, xml.etree.ElementTree as ET
root=Path(__file__).resolve().parent
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium'),args=['--no-sandbox','--disable-dev-shm-usage']);errors=[]
 def load(app):
  p=b.new_page(viewport={'width':1440,'height':1000},accept_downloads=True);p.route('**/*',lambda r:r.abort());p.on('pageerror',lambda e:errors.append(str(e)));path=root/app/'index.html';h=BeautifulSoup(path.read_text(),'html.parser')
  for t in h.select('link[rel=stylesheet],script[src]'):
   if t.name=='link':st=h.new_tag('style');st.string=(path.parent/t['href']).read_text()
   else:st=h.new_tag('script');st.string=(path.parent/t['src']).read_text()
   t.replace_with(st)
  p.set_content(str(h),wait_until='load');return p
 def wait(p,s):p.wait_for_function('s=>document.querySelector("#status").textContent.includes(s)',arg=s,timeout=15000)
 def dl(p,id):
  with p.expect_download() as d:p.locator(id).click()
  return Path(d.value.path()).read_bytes()
 def read_shp(raw,name):
  with ZipFile(BytesIO(raw)) as z:
   assert all(name+'.'+x in z.namelist() for x in ('shp','shx','dbf','prj','cpg'))
   return shapefile.Reader(shp=BytesIO(z.read(name+'.shp')),shx=BytesIO(z.read(name+'.shx')),dbf=BytesIO(z.read(name+'.dbf')),encoding='utf8')
 p=load('map');wait(p,'Built-in shapefile: Natural Earth countries');p.locator('#clear').click();p.locator('#embedded-choice').select_option('city_proximity');wait(p,'Built-in shapefile: Bangladesh city');raw=dl(p,'#shp-layer');r=read_shp(raw,'points');assert len(r)==14 and any('Dhaka' in str(x) for x in r.records());p.locator('#buffer-m').fill('1000');p.locator('#buffer-layer').click();wait(p,'14 separate point buffer');raw=dl(p,'#shp-layer');r=read_shp(raw,'polygons');assert len(r)==14 and all(shape(x.__geo_interface__).is_valid for x in r.shapes());assert all(float(x['BUFFER_M'])==1000 for x in r.records());kml=dl(p,'#export-layer');assert len(ET.fromstring(kml).findall('.//{*}Polygon'))==14;p.locator('#files').set_input_files({'name':'buffers.zip','mimeType':'application/zip','buffer':raw});wait(p,'Import complete');print('PASS real city layer, 14 valid 1 km buffers, SHP/SHX/DBF/PRJ/CPG, KML and SHP re-import')
 p.locator('#clear').click();p.locator('#go-place').click();p.locator('#feature-name').fill('Survey A');p.locator('[data-mode=point]').click();p.locator('#map').click(position={'x':260,'y':230});p.locator('#append-drawing').check();p.locator('#feature-name').fill('Survey B');p.locator('[data-mode=point]').click();p.locator('#map').click(position={'x':310,'y':250});assert p.locator('#layer-count').inner_text()=='1';r=read_shp(dl(p,'#shp-layer'),'points');assert [x['NAME'] for x in r.records()]==['Survey A','Survey B'];assert len(ET.fromstring(dl(p,'#export-layer')).findall('.//{*}Point'))==2
 p.locator('[data-mode=line]').click();p.locator('#map').click(position={'x':260,'y':230});p.locator('#map').click(position={'x':310,'y':250});p.locator('#finish').click();r=read_shp(dl(p,'#shp-layer'),'lines');assert len(r)==1 and len(r.shape(0).points)==2
 p.locator('[data-mode=polygon]').click();p.locator('#map').click(position={'x':220,'y':180});p.locator('#map').click(position={'x':350,'y':220});p.locator('#map').click(position={'x':220,'y':280});p.locator('#finish').click();r=read_shp(dl(p,'#shp-layer'),'polygons');assert len(r)==1 and shape(r.shape(0).__geo_interface__).is_valid;assert len(ET.fromstring(dl(p,'#export-selected')).findall('.//{*}Polygon'))==1
 p.locator('#buffer-layer').click();wait(p,'Buffer stopped');p.set_viewport_size({'width':390,'height':844});assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');p.close();print('PASS named multi-point drawing, line/polygon maker, KML/SHP exports, unsupported buffer rejected, mobile')
 p=load('terrasense');wait(p,'Catalogue unavailable');assert p.locator('#download-rgb').is_disabled();p.locator('#mode').select_option('upload');
 for k in ('red','green','blue','nir'):p.locator('#A-'+k).set_input_files(str(root/'terrasense/demo/before'/f'{k}.tif'))
 p.locator('#preview').click();wait(p,'Analysis complete');rgb=dl(p,'#download-rgb');png=dl(p,'#download-png');assert png[:8]==b'\x89PNG\r\n\x1a\n'
 with MemoryFile(rgb) as f,f.open() as d:assert d.count==4 and d.crs.to_epsg()==4326 and d.dtypes==('uint8',)*4 and d.colorinterp[-1].name=='alpha' and np.any(d.read(4)==255);bounds=d.bounds
 p.locator('#op').select_option('NDVI');p.locator('#run').click();wait(p,'Analysis complete');data=dl(p,'#download-index');assert not p.locator('#download-rgb').is_disabled()
 with MemoryFile(data) as f,f.open() as d:assert d.count==1 and d.crs.to_epsg()==4326 and d.nodata==-9999 and d.bounds==bounds;idx=d.read(1,masked=True)
 with ZipFile(BytesIO(dl(p,'#export'))) as z:
  assert 'true-colour-A.tif' in z.namelist()
  with MemoryFile(z.read('bands/A-red.tif')) as f,f.open() as d:red=d.read(1,masked=True)
  with MemoryFile(z.read('bands/A-nir.tif')) as f,f.open() as d:nir=d.read(1,masked=True)
  assert np.allclose(idx,(nir-red)/(nir+red),atol=1e-6)
 p.locator('#preset').select_option(index=1);assert p.locator('#download-rgb').is_disabled() and p.locator('#download-index').is_disabled();p.close();assert not errors,errors;b.close();print('PASS local TIFF RGB GeoTIFF/PNG, numerical NDVI TIFF checked against NumPy, ZIP, stale downloads disabled')
