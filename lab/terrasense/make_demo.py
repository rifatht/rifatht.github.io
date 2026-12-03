"""Developer fixture generator; optional numpy + rasterio, not a runtime dependency."""
import rasterio, numpy as np
from rasterio.transform import from_bounds
from pathlib import Path
n=64; y,x=np.mgrid[:n,:n]; base=(np.sin(x/8)*np.cos(y/10)+1)/2
for date in ['before','after']:
 d=Path(__file__).resolve().parent/'demo'/date;d.mkdir(parents=True,exist_ok=True)
 for k,a in {'red':.12+.12*base,'green':.16+.1*base,'blue':.08+.08*base,'nir':.3+.35*base,'swir':.16+.22*base}.items():
  a=a.copy()
  if date=='after' and k=='nir':a[25:48,26:52]*=.5
  if date=='after' and k=='red':a[25:48,26:52]+=.07
  with rasterio.open(d/(k+'.tif'),'w',driver='GTiff',height=n,width=n,count=1,dtype='float32',crs='EPSG:4326',transform=from_bounds(90.36,23.72,90.40,23.76,n,n),nodata=-9999) as f:f.write(a.astype('float32'),1)
