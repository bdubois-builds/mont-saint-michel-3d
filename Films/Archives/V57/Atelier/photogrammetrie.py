"""Projections du relevé Drones-Center, CMN 2022, CC BY 4.0. Voir Droits/Atlas.md."""
from repere import *
import json
import sys,ctypes as ct
# Fichier source externe, à fournir en argument.
source=Path(sys.argv[1])
from releve_cmn import GLB,M
mod=GLB(source)
def parties():
 for mesh in mod.json['meshes']:
  for prim in mesh['primitives']:
    p=mod.acc(prim['attributes']['POSITION'])
    v=p@M[:3,:3].T+M[:3,3]
    if zone in ("r","m"):v=local(v)
    x,y,z=v.T;k=(x>lo[0])&(x<hi[0])&(y>lo[1])&(y<hi[1])&(z>lo[2])&(z<hi[2])
    if not k.any():continue
    t=mod.acc(prim['indices']).reshape(-1,3)
    yield v,t[k[t].any(1)],mod.acc(prim['attributes']['TEXCOORD_0']),prim['material']

raster=ct.CDLL(str(D/'relief.so')).projet
raster.argtypes=[ct.c_int]*5+[ct.c_void_p]*6;raster.restype=None
import io

from PIL import Image
def tex(m):
 b=mod.json['bufferViews'][mod.json['images'][m]['bufferView']]
 with open(mod.path,'rb')as f:
    f.seek(mod.offset+b['byteOffset'])
    return np.asarray(Image.open(io.BytesIO(f.read(b['byteLength']))))
zone=sys.argv[2]
lo,hi={'v':([65,-10,28],[94,19,56]),'s':([35,-55,30],[82,-16,64]),'t':([-26,1,71],[17,34,116]),'g':([-128,-73,1],[-93,-22,43]),'b':([80,-101,4],[129,-31,41]),'f':([-114,-88,2],[-72,-38,39]),'r':([-1,-20,72],[47,20,112]),'m':([31,4,63],[60,44,110])}[zone]
mes=[];textures={};pts=[];fs=[];uvs=[];n=0
for v,t,uv,m in parties():
 mes.append(np.full(len(t),m))
 if m not in textures:textures[m]=tex(m)
 pts.append(v);fs.append(t+n);uvs.append(uv);n+=len(v)
v=np.ascontiguousarray(np.vstack(pts),'f');t=np.ascontiguousarray(np.vstack(fs),'i');uv=np.vstack(uvs)[t]
mes=np.concatenate(mes)
codes=np.arange(len(t),dtype='I')+1
def rendu(n,c,ang,el,k,W,H):
 a,z=np.radians([ang,el]);x,y=np.sin(a),np.cos(a)
 M=np.array([[-y*k,x*k,0],[x*np.sin(z)*k,y*np.sin(z)*k,-np.cos(z)*k],[x*np.cos(z),y*np.cos(z),np.sin(z)]])
 R=np.ascontiguousarray(np.c_[M,np.array([W/2,H/2,0])-M@c],'f')
 d=np.full((H,W),-1e4,'f');i=np.zeros((H,W),'I')
 raster(len(v),len(t),1,W,H,*(z.ctypes.data for z in (R,v,t,codes,d,i)))
 u=(v@R[:2,:3].T+R[:2,3])[t]
 r=np.linalg.pinv(np.concatenate((u,np.ones((len(t),3,1))),axis=2))@uv
 h,w=np.nonzero(i)
 coord=np.einsum('ij,ijk->ik',np.c_[w,h,np.ones(len(h))],r[i[h,w]-1])
 p=np.zeros((H,W,3),'B')
 for j,im in textures.items():
    sel=mes[i[h,w]-1]==j
    p[h[sel],w[sel]]=im[tuple(((coord[sel,::-1]%1)*im.shape[:2]).astype(int).T)]
 Image.fromarray(p).save('Images/DC-'+n+'.jpg',quality=94)
if zone=='f':
    rendu('Courtine',(-99.81,-61.872,10.5),237,1,92,1850,1120)
    rendu('Escalier',(-99.81,-61.872,15.5),54,56,83,1840,1060)
    rendu('Ouest',(-93,-70.3,12.4),270,5,102,1710,1500)
    rendu('Atelier',(-87,-58.5,16.75),222,8,113,1610,1000)
    rendu('Retour',(-93,-70.4,13.5),126,45,92,1360,1100)
    rendu('Volige',(-93,-70.4,13.5),177,32,96,1360,1100)
    rendu('Fanils',(-91,-65,17),180,90,42,1850,1830)
    rendu('Gabriel',(-91,-65,17),235,27,38,1840,1100)
    rendu('Enclos',(-91,-65,17),53,48,46,1670,1060)
elif zone=='r':
    rendu('Rayon',(22,0,88),93,24,52,1980,1460)
    rendu('Deambulatoire',(22,-6,88),151,38,49,2000,1340)
elif zone=='m':
    rendu('Pignon',(45,22,84),82,8,57,1590,1710)
    rendu('Jardin',(44,22,81),58,40,51,1720,1750)

elif zone=='b':
    rendu('GrandeRue',(103,-66,20),180,90,29,1478,1990)
    for j,x,y,z in [(3,102.1,-71.62,23.7),(5,110.21,-50.95,22.2),(7,96.93,-82.19,16.9)]:
        rendu('Rue'+str(j),(x,y,z),180,89,94,1300,1290)
        rendu('Ville'+str(j),(x,y,z),75,52,72,1340,1120)
elif zone=='g':
    rendu('Tour',(-111,-45,20),180,90,57,1540,1560)
    rendu('Moulin',(-111,-45,21),218,9,57,1500,1680)
    rendu('Entree',(-111,-45,20),136,35,52,1490,1210)
elif zone=='v':
    for n,A,inclinaison,pas in [('Terrasse',(79,5,39),90,71),('Gloriette',(79,4,39),31,90),('Palier',(79,4,39),170,78)]:
        rendu(n,A,109,inclinaison,pas,1312,1180)
elif zone=='s':
    rendu('Verger',(66,-33,39),76,90,52,1420,1130)
    rendu('Pied',(67,-32,38),99,39,71,1420,1100)
    rendu('Jumeaux',(48,-46,44),180,67,48,1230,1140)
elif zone=='t':
    rendu('Cloitre',(-11.8,10.2,80),180,82,67,1450,1210)
    rendu('Renfoncement',(2.4,15,89),180,88,72,1260,1200)
    rendu('Angle',(2.4,15,90),17,41,62,1290,1020)
