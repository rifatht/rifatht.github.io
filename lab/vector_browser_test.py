"""Browser interaction tests using packaged source and actual ZIP/KML files.
Direct HTML loading is used because environment browser navigation is restricted.
"""
from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
import zipfile, shutil, os, tempfile, xml.etree.ElementTree as ET
root=Path(__file__).resolve().parent
output=Path(os.environ.get("RHT_TEST_OUTPUT",tempfile.mkdtemp(prefix="rht-browser-tests-")));output.mkdir(parents=True,exist_ok=True)
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium'),args=['--no-sandbox','--disable-dev-shm-usage']);errors=[]
 def load(app):
  page=b.new_page(viewport={'width':1400,'height':980},accept_downloads=True);page.on('pageerror',lambda e:errors.append(str(e)));page.route('**/*',lambda r:r.abort());path=root/app/'index.html';h=BeautifulSoup(path.read_text(),'html.parser')
  for t in h.select('link[rel=stylesheet]'):
   st=h.new_tag('style');st.string=(path.parent/t['href']).read_text();t.replace_with(st)
  for t in h.select('script[src]'):
   st=h.new_tag('script');st.string=(path.parent/t['src']).read_text();t.replace_with(st)
  page.set_content(str(h),wait_until='load');return page
 def wait(p,text):p.wait_for_function('(text)=>document.querySelector("#status").textContent.includes(text)',arg=text,timeout=10000)
 def upload(p,id,paths):p.locator(id).set_input_files([str(x) for x in paths])
 def kml_from_demos(p,app):return p.evaluate('''async app=>{let layers=await VectorAdapter.demo(app);return VectorIO.kml(layers.flatMap(l=>l.data.features),app)}''',app)
 def mobile(p):p.set_viewport_size({'width':390,'height':844});p.wait_for_timeout(150);assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
 p=load('map');wait(p,'Built-in shapefile: Natural Earth countries');assert p.locator('#layer-count').inner_text()=='1';p.screenshot(path=str(output/'map.png'),full_page=True);p.locator('#clear').click();p.locator('#embedded-choice').select_option('south_asia_boundaries');wait(p,'Natural Earth South Asia');assert p.locator('#layer-count').inner_text()=='1'
 # Click actual rendered feature, not only its table row.
 f=p.locator('#vectors .feature path').first;f.wait_for();point=f.evaluate("e=>{let b=e.getBBox(),m=e.getScreenCTM();for(let i=1;i<20;i++)for(let j=1;j<20;j++){let q=new DOMPoint(b.x+b.width*i/20,b.y+b.height*j/20);if(e.isPointInFill(q)){let p=q.matrixTransform(m);if(document.elementFromPoint(p.x,p.y)===e)return [p.x,p.y]}}return null}");assert point; p.mouse.click(*point);assert 'Feature 1' in p.locator('#selection').inner_text(),p.locator('#selection').inner_text();print('PASS actual polygon map click selects feature',flush=True)
 with p.expect_download() as dl:p.locator('#export-layer').click()
 k=Path(dl.value.path()).read_bytes();p.locator('#files').set_input_files({'name':'roundtrip.kml','mimeType':'application/vnd.google-earth.kml+xml','buffer':k});wait(p,'Import complete');assert p.locator('#layer-count').inner_text()=='2'
 upload(p,'#files',[root/'map/data/demo_roads.zip']);wait(p,'Import complete');assert p.locator('#layer-count').inner_text()=='3'
 p.locator('#demo').click();wait(p,'Three built-in shapefiles');p.get_by_role('button',name='Distance',exact=True).click();p.locator('#map').click(position={'x':220,'y':180});p.locator('#map').click(position={'x':350,'y':220});p.locator('#finish').click();assert 'Length:' in p.locator('#selection').inner_text();p.get_by_role('button',name='Area',exact=True).click();p.locator('#map').click(position={'x':220,'y':180});p.locator('#map').click(position={'x':350,'y':220});p.locator('#map').click(position={'x':220,'y':280});p.locator('#finish').click();assert 'Area:' in p.locator('#selection').inner_text()
 p.locator('#demo').click();wait(p,'Three built-in shapefiles');p.screenshot(path=str(output/'map-dhaka.png'),full_page=True);mobile(p);p.close();print('PASS map shapefile selection, polygon click, KML roundtrip, ZIP upload, distance, area, mobile',flush=True)
 p=load('terrasense');wait(p,'Catalogue unavailable');assert p.locator('#rgb-overlay').count()==0;p.select_option('#mode','demo');p.locator('#run').click();wait(p,'Analysis complete');assert p.locator('#outputs canvas').count()==3
 with p.expect_download() as dl:p.locator('#export').click()
 with zipfile.ZipFile(dl.value.path()) as z:assert 'scene-A.tif' in z.namelist() and 'change.tif' in z.namelist();(output/'terra-preview-export.tif').write_bytes(z.read('scene-A.tif'))
 p.select_option('#mode','upload');upload(p,'#A-red',[root/'terrasense/demo/before/red.tif']);upload(p,'#A-nir',[root/'terrasense/demo/before/nir.tif']);p.locator('#run').click();wait(p,'Analysis complete');assert p.locator('#outputs canvas').count()==1
 p.locator('#aoi').set_input_files({'name':'area.kml','mimeType':'application/vnd.google-earth.kml+xml','buffer':b'<kml xmlns="http://www.opengis.net/kml/2.2"><Placemark><Polygon><outerBoundaryIs><LinearRing><coordinates>90.36,23.72 90.40,23.72 90.40,23.76 90.36,23.76 90.36,23.72</coordinates></LinearRing></outerBoundaryIs></Polygon></Placemark></kml>'});wait(p,'Study area imported');mobile(p);p.close();print('PASS TerraSense offline embedded TIFF, raster ZIP export, real TIFF upload, KML AOI, mobile',flush=True)
 assert not errors,errors;b.close();print('PASS no uncaught browser exceptions',flush=True)
