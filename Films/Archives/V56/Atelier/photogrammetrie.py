"""Projections du relevé Drones-Center, CMN 2022, CC BY 4.0. Voir Droits/Levant.md."""
from repere import *
import json
import sys,ctypes as ct
# Fichier source externe, à fournir en argument.
source=Path(sys.argv[1])
class GLB:

    def __init__(self,path):
        self.path=path
        with open(path,'rb') as f:
            f.seek(12);n=int.from_bytes(f.read(4),'little')
            f.seek(20)
            self.json=json.loads(f.read(n))
            self.offset=f.tell()+8
    def acc(self,i):
        a=self.json['accessors'][i];b=self.json['bufferViews'][a['bufferView']]
        offset=self.offset + b.get('byteOffset',0)+a.get('byteOffset',0)
        shape=(a['count'],) if a['type']=='SCALAR' else (a['count'],int(a['type'][-1]))
        return np.memmap(self.path,{5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']],mode='r',shape=shape,offset=offset)
    def chunks(self):
        for mesh in self.json['meshes']:
            for prim in mesh['primitives']:
                yield self.acc(prim['attributes']['POSITION']),self.acc(prim['indices']).reshape(-1,3)


mod=GLB(source)
M=np.array([[0.9912210949506641, 0.05659347669111735, 0.0012971888418600165, 122.18846572454511], [-0.05660239148736664, 0.9911865077592192, 0.008321027104056697, 65.49466508250892], [-0.0008207196783229601, -0.00838144439625448, 0.9928005042238427, 10.642920740414517], [0.0, 0.0, 0.0, 1.0]])
def parties():
 for mesh in mod.json['meshes']:
  for prim in mesh['primitives']:
    p=mod.acc(prim['attributes']['POSITION'])
    v=local(p@M[:3,:3].T+M[:3,3])
    x,y,z=v.T;k=(x>36)&(x<66)&(y>-23)&(y<18)&(z>50)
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
rendu("Est",tuple([49.949,-8.,70.4]),111.26,0,95,1530,1850)
rendu("Porte",tuple([49.949,-8.,64.]),111.26,0,99,1420,1160)
rendu("Angle",tuple([49.949,-8.,73.8]),145,28,55,1570,1440)
rendu("Comble",tuple([43.04,-5.32,78.]),111.26,74,62,1610,1490)
rendu("Girouette",tuple([44.72,-5.995,82.]),88,13,107,1360,1090)
