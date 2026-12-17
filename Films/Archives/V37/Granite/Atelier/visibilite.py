"""Chercher les ruptures de profondeur à un pixel des bords libres.
Le contrôle reste conservateur. Un décrochement peut représenter une silhouette, un retrait ou une ouverture.
"""
import sys,bpy,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from resultats import ouvrir,ecrire
from prises import cadre
from math import tan,radians
bpy.ops.wm.open_mainfile(filepath=str(Path(sys.argv[1]).resolve()),load_ui=False,use_scripts=False)
s=bpy.context.scene;s.frame_set(398);g=bpy.context.evaluated_depsgraph_get()
noms=list(ouvrir('contacts'))+['Abbatiale','Châtelet et logis','Merveille']
verts=[];faces=[];ids=[]
for n in noms:
    o=s.objects[n].evaluated_get(g);m=o.data;i=len(verts)
    verts.extend(o.matrix_world@v.co for v in m.vertices)
    m.calc_loop_triangles()
    faces.extend(tuple(x+i for x in f.vertices)for f in m.loop_triangles)
    ids.extend([n]*len(m.loop_triangles))
a=BVHTree.FromPolygons(verts,faces,all_triangles=True);del verts,faces
print('Triangles',len(ids))
bords=ouvrir('bords')['supports']
E=[];N=[];T=[]
for n,d in bords.items():
    for j,(u,v,classes) in enumerate(d['partiellement_libres']):
        for i,c in enumerate(classes,1):
            if c!='Libre':continue
            E.append(np.array(u)+(np.array(v)-u)*i/6)
            T.append(np.array(v)-u)
            N.append((n,j,i))
E=np.array(E);T=np.array(T)
def lecture(q,w,h,f):
    eye=np.array(q['oeil']);ori=Vector(eye)
    B=np.array(q['base'])
    vec=E-eye
    xyz=vec@B.T
    x,y,z=xyz.T
    dx,dy,dz=(T@B.T).T
    onscreen=(z>0)&(abs(x*f)<z*(w/2-1))&(abs(y*f)<z*(h/2-1))
    candidats=0;exemples=[];visibles=0
    for i in np.flatnonzero(onscreen):
        p=Vector(vec[i]);long=p.length
        k=a.ray_cast(ori,p,long+.025)
        if k[3]!=None and k[3]<long-.025:continue
        candidats+=1
        delta=(dy[i]*z[i]-dz[i]*y[i])*B[0]-(dx[i]*z[i]-dz[i]*x[i])*B[1]
        if np.linalg.norm(delta)<1e-9:continue
        dev=Vector(delta/np.linalg.norm(delta)*z[i]/f)
        pts=[a.ray_cast(ori,p+j*dev) for j in [-1,1]]
        dep=[round(t[3]-long,4) if t[3]!=None else 999 for t in pts]
        if min(abs(r)for r in dep)<.10:
            visibles+=1
            if max(dep)>.25:
                exemples.append(dict(bord=N[i],xy=[round(w/2+f*x[i]/z[i]),round(h/2-f*y[i]/z[i])],ecarts=dep,objets=[ids[t[2]]if t[2]!=None else None for t in pts]))
    return dict(dans_le_champ=int(onscreen.sum()),candidats=candidats,proches=visibles,ruptures=len(exemples),exemples=exemples[:6])
def vue(i):
    q=cadre(i)
    return lecture(q,3840,2160,1920/tan(radians(q['champ']/2)))
etude=[vue(i)for i in range(1,241)]
c=ouvrir('apres')['camera']
z=np.array(c['cible'])-c['position'];z/=np.linalg.norm(z)
x=np.cross(z,[0.,0.,1.]);x/=np.linalg.norm(x)
r=lecture(dict(oeil=c['position'],base=[x,np.cross(x,z),z]),2160,3840,1920/tan(c['vertical']/2))
ecrire('visibilite',dict(images=etude,E03=r,points=len(E),objets=noms))
for i in range(4):
    groupe=etude[i*60:i*60+60]
    print(i+1,{k:sum(v[k] for v in groupe) for k in ['dans_le_champ','candidats','proches','ruptures']})
print('E03',{k:v for k,v in r.items()if k!='exemples'})
