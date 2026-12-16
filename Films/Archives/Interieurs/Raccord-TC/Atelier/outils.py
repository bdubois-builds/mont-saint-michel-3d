"""Accès en lecture aux triangles et au repère de la chapelle."""
import bpy, json, math, os, csv
import numpy as np
from mathutils.bvhtree import BVHTree
from pathlib import Path
from bisect import bisect_right
D=Path(__file__).resolve().parents[1]
TC=D.parent/'Trente-Cierges'
cache=Path(os.environ.get("TC_CACHE",str(D/'calculs')))
meta=json.loads((cache/'objets.json').read_text())
pack=np.load(cache/'zone.npz')
objets={k:(name,pack[k+'v'],pack[k+'f']) for k,name,*r in meta['mailles']}
def arbre():
    points=[];faces=[];noms=[];indi=[]
    for k,(n,v,t) in objets.items():
        noms.append(k);indi.append(len(faces))
        faces.extend((t+len(points)).tolist())
        points.extend(v.tolist())
    bvh=BVHTree.FromPolygons(points,faces,all_triangles=True)
    def ray(p,d,l=15):
        pt,_,i,r=bvh.ray_cast(p,d,l)
        return ('',None,None) if pt is None else (noms[bisect_right(indi,i)-1],float(r),tuple(pt))
    return ray
def lire(f):
    with f.open(encoding='utf-8-sig') as fd:return list(csv.DictReader(fd))
def ecrire(f,head,data):
    with f.open('w',encoding='utf-8-sig',newline='') as fd:
        w=csv.writer(fd,lineterminator='\n');w.writerow(head);w.writerows(data)
def trace():
    return np.loadtxt(TC/'Trajectoire.csv',delimiter=',',skiprows=1,usecols=(2,3,4))
def sol_ciel(ray,x,y):
    a,b,c=ray((x,y,1.),(0,0,-1),2.)
    f,g,h=ray((x,y,1.),(0,0,1),6.1)
    return (c[2] if c else None,h[2] if h else None,a,f)
