"""Relevé photogrammétrique Drones-Center 2022, repère des Fanils tourné de 45°."""
from pathlib import Path
import json,sys
import numpy as np
D=Path(__file__).resolve().parents[1]
R=np.array([[1.,-1.,0.],[1.,1.,0.],[0.,0.,np.sqrt(2.)]])/np.sqrt(2.)
def local(v):return v@R.T+[0,124,0]
def extraire(rep):
    path=rep/'Drones-Center.glb'
    mat=np.array(json.loads((rep/'recalage_Drones.json').read_text())['raw_to_local'])
    with open(path,'rb')as f:
        f.seek(12);l=int.from_bytes(f.read(4),'little');f.read(4);j=json.loads(f.read(l));debut=f.tell()+8
    def table(n):
        a=j['accessors'][n];b=j['bufferViews'][a['bufferView']]
        assert b.get('byteStride',0) in (0,(12 if a['type']=='VEC3' else 4))
        return np.memmap(path,{5126:'<f4',5125:'<u4'}[a['componentType']],mode='r',offset=debut+b.get('byteOffset',0)+a.get('byteOffset',0),shape=(a['count'],3)if a['type']=='VEC3' else (a['count'],))
    parties=[]
    for mesh in j['meshes']:
        for p in mesh['primitives']:
            v=local(table(p['attributes']['POSITION'])@mat[:3,:3].T+mat[:3,3])
            f=table(p['indices']).reshape(-1,3)
            masque=((v>[-23,-6,3])&(v<[36,25,30])).all(1)
            parties.append(v[f[masque[f].any(1)]].astype('f'))
    return np.vstack(parties)
def projeter(t,lim=(-20,35,3,30),res=25):
    x1,x2,z1,z2=lim
    w=int((x2-x1)*res);h=int((z2-z1)*res)
    gris=np.full((h,w),np.inf,'f')
    pp=(t[:,:,[0,2]]-[x1,z1])*res
    a,b,c=pp.transpose(1,0,2)
    s=b-a;t0=c-a;det=s[:,0]*t0[:,1]-s[:,1]*t0[:,0]
    for i in np.where(abs(det)>.00001)[0]:
        xp,zp=np.maximum(np.floor(pp[i].min(0)).astype(int),0)
        X,Z=np.minimum(np.ceil(pp[i].max(0)).astype(int),[w,h])
        if xp>=X or zp>=Z:continue
        x=np.arange(xp,X)+.5-a[i,0];z=np.arange(zp,Z)[:,None]+.5-a[i,1]
        u=(x*t0[i,1]-z*t0[i,0])/det[i];v=(z*s[i,0]-x*s[i,1])/det[i]
        r=(1-u-v)*t[i,0,1]+u*t[i,1,1]+v*t[i,2,1]
        d=gris[zp:Z,xp:X]
        np.minimum(d,r,where=(u>=0)&(v>=0)&(u+v<=1),out=d)
    return gris
if __name__=='__main__':
    t=extraire(Path(sys.argv[1]))
    print(len(t))
    np.savez_compressed(D/'Atelier-local/releve.npz',tri=t,depth=projeter(t))

