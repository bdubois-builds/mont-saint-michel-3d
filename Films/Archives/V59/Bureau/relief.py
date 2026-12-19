from fond import *
import numpy as np,base64,zlib
from scipy import ndimage as nd
import scipy.spatial as sp
from PIL import Image, ImageDraw
d=lire('Controle/sols.json')
t=lire('Atelier/voies-axes.json')['voies']
noms=d['noms']+['vide']
routes={v['id']:np.array(v['xyz']) for v in t}
xyz=np.vstack(list(routes.values()))
def extract(k,dtype):return np.frombuffer(zlib.decompress(base64.b64decode(d[k])),dtype=dtype)
points=extract('points','<f4').reshape(-1,3)
contacts=extract('donnees','<i2').reshape(-1,3).astype(float)/[10000,1000,1]
h,w=d['dimensions']
def grid(escalier):
 raw=contacts[len(points):len(points)+w*h].copy()
 alt=np.full(w*h,18.55)
 if escalier:
  ix=extract('indices','<i4')
  raw[ix]=contacts[len(points)+w*h:]
  alt[ix]=extract('z','<f4')
 return [a.reshape(h,w)for a in (raw[:,0],raw[:,1],raw[:,2].astype(int),raw[:,0]+alt)]
def montrer(escalier=False,visite=None,nom='avant'):
 dz,nz,objet,z=grid(escalier)
 a=np.zeros((h,w,3),np.uint8);a[:]=[50,55,66];a[dz<-.4]=[19,30,45]
 a[dz>.4]=[125,70,51]
 a[(nz>.55)&(abs(dz)<=.4)]=[235,231,221]
 a[(nz>.55)&(abs(dz)<=.4)&(z<18.40)]=[178,204,194]
 a[(nz>.55)&(abs(dz)<=.4)&(z<16.40)]=[109,163,161]
 img=Image.fromarray(a[::-1]);cr=ImageDraw.Draw(img)
 def posit(p):return round((p[0]+123)/.05),h-1-round((p[1]+58)/.05)
 for k in ('w41667881','w948249092'):
  cr.line([posit(p)for p in routes[k]],fill='#ed5949',width=1)
  if visite and k in visite:cr.line([posit(p) for p in visite[k]],fill='#0c6249',width=2)
 for x in range(-122,-102,2):
  i,_=posit([x,-58])
  cr.text((i,h-14),str(x),'white',anchor='mt')
 for y in range(-56,-38,2):
  _,j=posit([-123,y])
  cr.text((0,j),str(y),'white',anchor='lm')
 img.save('Bureau/'+nom+str(int(escalier))+'.png')
if __name__=='__main__':
 montrer();montrer(True)
