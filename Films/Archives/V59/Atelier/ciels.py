"""Ciels HDRI CC0 de Poly Haven. Mesure du disque solaire et du ciel hors disque."""
import concurrent.futures as cf, hashlib, pathlib as p, urllib.request as u, json, time, math
from pathlib import Path
def lire(name):
 out=Path('Ciels')/(name+'_4k.hdr')
 out.parent.mkdir(exist_ok=True)
 url='https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/4k/'+out.name
 if not out.is_file():
  for k in range(3):
   try:
    with u.urlopen(url,timeout=28)as f:b=f.read()
    assert b.startswith(b'#?') and len(b)>500000
    out.write_bytes(b)
    break
   except Exception as e:print(e,flush=True);time.sleep(2)
 return out
def main():
 import bpy, numpy as np
 names=['kloofendal_48d_partly_cloudy_puresky','qwantani_morning_puresky','kloofendal_28d_misty_puresky','kloppenheim_06_puresky','qwantani_late_afternoon_puresky','qwantani_dawn_puresky']
 with cf.ThreadPoolExecutor(4)as pool:tab=list(pool.map(lire,names))
 out={}
 for fn in tab:
  if not fn.is_file():continue
  im=bpy.data.images.load(str(fn.resolve()))
  w,h=im.size;v=np.empty(w*h*4,dtype=np.float32);im.pixels.foreach_get(v);v=v.reshape(h,w,4)
  lum=v[:,:,:3]@np.array([.2126,.7152,.0722],dtype=np.float32)
  j,i=np.unravel_index(np.argmax(lum),lum.shape)
  avg=lum[h//2:,:];limit=float(np.percentile(avg,99.7))
  d=dict(name=fn.stem[:-3],path=str(fn),sha256=hashlib.sha256(fn.read_bytes()).hexdigest(),az=round(180-(int(i)+.5)*360/w,3),alt=round((int(j)+.5)*180/h-90,3),mean=float(np.minimum(avg,limit).mean()),peak=float(lum.max()),limit=limit)
  print(d,flush=True);out[d['name']]=d;bpy.data.images.remove(im)
 Path('lumieres.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':main()
