"""Browser regression tests for RGB-first and product layers. The provider success fixture
uses synthetic local TIFFs, never real satellite data; the live provider is not verified."""
from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
import shutil, os, zipfile
root=Path(__file__).resolve().parent
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium'),args=['--no-sandbox','--disable-dev-shm-usage']);errors=[]
 def load(mock=False):
  p=b.new_page(viewport={'width':1440,'height':1000},accept_downloads=True);p.on('pageerror',lambda e:errors.append(str(e)));p.route('**/*',lambda r:r.abort());h=BeautifulSoup((root/'index.html').read_text(),'html.parser')
  for t in h.select('link[rel=stylesheet]'):
   st=h.new_tag('style');st.string=(root/t['href']).read_text();t.replace_with(st)
  for t in h.select('script[src]'):
   st=h.new_tag('script');src=(root/t['src']).read_text()
   if mock and t['src']=='satellite.js':
    src=src.replace("$('real-demo').click();",'''json=async()=>({features:[{id:'TEST-FIXTURE-NOT-SATELLITE',collection:'sentinel-2-l2a',bbox:[90.35,23.71,90.41,23.77],properties:{datetime:'2025-02-15T00:00:00Z','eo:cloud_cover':0,platform:'sentinel-2a','earthsearch:boa_offset_applied':true},assets:Object.fromEntries(['red','green','blue','nir','swir16','scl'].map(k=>[k,{href:'https://fixture.invalid/'+k+'.tif','raster:bands':[{scale:1,offset:0,nodata:-9999}]}]))}]});remoteImage=async url=>{let k=url.split('/').pop().replace('.tif','');let path='demo/before/'+(k==='swir16'?'swir':k==='scl'?'red':k)+'.tif';let im=C.simpleTiff(Uint8Array.from(atob(TERRA_DEMOS[path]),c=>c.charCodeAt(0)).buffer);if(k==='scl')im.read=async ([x,y,x1,y1])=>new Float64Array((x1-x)*(y1-y)).fill(4);return im};$('real-demo').click();''')
   st.string=src;t.replace_with(st)
  p.set_content(str(h),wait_until='load');return p
 def wait(p,s):p.wait_for_function('s=>document.querySelector("#status").textContent.includes(s)',arg=s,timeout=15000)
 p=load();wait(p,'Catalogue unavailable');assert p.locator('#mode').input_value()=='sentinel';assert p.locator('#rgb-overlay').count()==0 and p.locator('#raster-overlay').count()==0 and p.locator('#export').is_disabled();p.close();print('PASS live default + blocked provider: no synthetic substitution')
 p=load(True);wait(p,'Analysis complete');assert p.locator('#rgb-overlay').count()==1 and p.locator('#raster-overlay').count()==0;assert 'TEST-FIXTURE' in p.locator('#image-info').inner_text();p.locator('#op').select_option('NDVI');p.locator('#run').click();wait(p,'Analysis complete');assert p.locator('#rgb-overlay').count()==1 and p.locator('#raster-overlay').count()==1;assert 'NDVI' in p.locator('#layer-legend').inner_text();p.locator('#overlay-opacity').fill('30');assert p.locator('#raster-overlay').get_attribute('opacity')=='0.3';p.locator('#overlay').uncheck();assert p.locator('#rgb-overlay').count()==1 and p.locator('#raster-overlay').count()==0;p.locator('#overlay').check();p.locator('#op').select_option('NDWI');p.locator('#run').click();wait(p,'Analysis complete');assert p.locator('#index-product option').count()==3;p.locator('#index-product').select_option('NDVI');assert 'NDVI' in p.locator('#layer-legend').inner_text();assert p.locator('#rgb-overlay').count()==1
 with p.expect_download() as dl:p.locator('#export').click()
 with zipfile.ZipFile(dl.value.path()) as z:assert 'scene-A.tif' in z.namelist() and 'true-colour-A.png' in z.namelist() and 'scene-metadata.json' in z.namelist()
 p.locator('#op').select_option('CUSTOM');p.locator('#formula-name').fill('My vegetation index');p.locator('#formula').fill('(B08-B04)/(B08+B04)');p.locator('#validate-formula').click();assert 'Valid formula' in p.locator('#formula-feedback').inner_text();p.locator('#run').click();wait(p,'Analysis complete');assert p.locator('#rgb-overlay').count()==1 and p.locator('#raster-overlay').count()==1;assert 'My vegetation index' in p.locator('#layer-legend').inner_text();assert 'min–max stretch' in p.locator('#layer-legend').inner_text();assert p.locator('#index-product').input_value()=='Formula: My vegetation index'
 with p.expect_download() as dl:p.locator('#export').click()
 import json
 with zipfile.ZipFile(dl.value.path()) as z:assert json.loads(z.read('scene-metadata.json'))['formula']=='(B08-B04)/(B08+B04)' and 'scene-A.tif' in z.namelist()
 p.locator('#formula-name').fill('Binary vegetation');p.locator('#formula').fill('where(NIR>0.4,1,0)');p.locator('#run').click();wait(p,'Analysis complete');p.locator('#index-product').select_option('Formula: My vegetation index');assert 'My vegetation index' in p.locator('#layer-legend').inner_text();p.locator('#formula').fill('red.constructor');p.locator('#validate-formula').click();assert 'Unexpected' in p.locator('#formula-feedback').inner_text();p.locator('#run').click();wait(p,'Analysis stopped');assert p.locator('#export').is_disabled() and p.locator('#raster-overlay').count()==0 and p.locator('#rgb-overlay').count()==1;print('PASS custom calculator: named layers, formula export, invalid input, preserved RGB')
 p.locator('#preset').select_option(index=1);assert p.locator('#rgb-overlay').count()==0 and p.locator('#raster-overlay').count()==0 and p.locator('#index-product option').count()==1;p.close();print('PASS mocked catalogue and raster adapters: RGB first, index visibility, opacity, retained products, export, AOI invalidation')
 p=load();wait(p,'Catalogue unavailable');p.locator('#mode').select_option('demo');p.locator('#run').click();wait(p,'Analysis complete');assert 'SYNTHETIC DIAGNOSTIC' in p.locator('#image-info').inner_text();p.locator('#result-layer').select_option('B');assert p.locator('#rgb-date').input_value()=='B';p.locator('#result-layer').select_option('change');assert 'B − A' in p.locator('#layer-legend').inner_text();assert p.locator('#rgb-overlay').count()==1 and p.locator('#raster-overlay').count()==1;p.locator('#rgb-visible').uncheck();assert p.locator('#rgb-overlay').count()==0;p.locator('#rgb-visible').check();p.set_viewport_size({'width':390,'height':844});assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');p.close();print('PASS opt-in diagnostic: B/date synchronization, change overlay, RGB visibility, mobile')
 assert not errors,errors;b.close()
