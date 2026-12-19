"""Sondage des deux volées et des appuis. Les scènes complètes sont relues au même instant."""
from ensemble import *
from mathutils.bvhtree import BVHTree
from collections import Counter
from inventaire import objets,charger
from atlas import array
import sys,json,csv
def trajectoires():
    # Cas de surface limite. Ne pas échantillonner exactement sur les nez des marches.
    for i,v in enumerate(np.linspace(.065,1.102,9)):
        for j,u in enumerate(np.arange(.05537,9.265,.014)):
            h=64.422
            for a,b,_,n,pas in VOLEES:
                if u>=a:h-=pas*min(n,1+int((u-a-.014)/((b-a)/(n-1))))
            yield i,j,u,v,S(u,v,h)
def verifier(V,T,labels,ids,nom):
    bvh=BVHTree.FromPolygons(V,T,all_triangles=True)
    res=Counter();h0={};dep=0;hors=[];sal=[]
    for i,j,u,v,p in trajectoires():
        x,y,h=p
        q,n,k,d=bvh.ray_cast((x,y,h+2.04),(0,0,-1),3.1)
        z=q.z if q else 0.
        if i in h0:dep=max(dep,abs(z-h0[i]))
        h0[i]=z
        s=labels[ids[k]]if k is not None else 'vide'
        res[s]+=1;sal.append((i,j,round(u,4),round(v,4),round(h,4),round(z,4),s))
        if abs(z-h)>.0121:hors.append(sal[-1])
    print('contrôle',nom,'hors',len(hors),'max',round(dep,4),res)
    for a in hors[::max(1,len(hors)//8)][:8]:print(a)
    with open(D/('Mesures/volées-'+nom+'.csv'),'w')as f:
        w=csv.writer(f);w.writerow(['ligne','point','u','d','attendu','mesure','objet']);w.writerows(sal)
    return dict(points=len(sal),hors=len(hors),ressaut=round(dep,5),objets=res)
def rapide():
    objs=[Maille(n)for n in NOMS]
    ouest(*objs[:5]);est(*objs[5:12]);retours(objs[0],objs[1],objs[2],objs[5],objs[10],objs[11])
    v=[];t=[];ids=[];labels=[]
    def add(n,p,T):
        for f in T:
            for j in range(1,len(f)-1):
                t.append([int(f[q])+len(v)for q in (0,j,j+1)]);ids.append(len(labels))
        v.extend(p);labels.append(n)
    for o in objs[5:12]:add(o.nom,o.v,o.f)
    l=np.load('assises.npz')
    for i in [8,17,19,70,1261,1262,1263,337]:
        add(str(i),l[str(i)+'v'],l[str(i)+'t'])
    verifier(v,t,labels,ids,'essai')
def scene(sc,nom):
    v=[];t=[];ids=[];labels=[];nodup=Counter();visibles=set()
    dg=bpy.context.evaluated_depsgraph_get()
    for o in objets(sc):
        if o.type!='MESH' or o.name=='Atmosphère de l’abbatiale':continue
        a=o.evaluated_get(dg);m=a.data;mat=np.asarray(a.matrix_world)
        bb=np.array(a.bound_box)@mat[:3,:3].T+mat[:3,3]
        if not o.name.startswith('V47 •')and ((bb.max(0)<[40,-10,56]).any()or(bb.min(0)>[53,-3,69]).any()):continue
        p=array(m.vertices,'co',3,'f')@mat[:3,:3].T+mat[:3,3]
        f=array(m.loop_triangles,'vertices',3)
        if o.name.startswith('V47 •'):
            assert o.data.uv_layers.active
            assert all(mm.use_nodes for mm in o.data.materials)
            for tri in np.rint(p[f]*10000).astype('i'):
                k=tuple(sorted(u.tobytes()for u in tri))
                if k in visibles:nodup[o.name]+=1
                visibles.add(k)
        if not len(f):continue
        ok=((p[f].max(1)>[40,-10,56])&(p[f].min(1)<[53,-3,69])).all(1)
        if not ok.any():continue
        j,inv=np.unique(f[ok].ravel(),return_inverse=True)
        t.extend((inv.reshape(-1,3)+len(v)).tolist());v.extend(p[j].tolist());ids.extend([len(labels)]*ok.sum());labels.append(o.name)
    r=verifier(v,t,labels,ids,nom);r['triangles']=len(visibles);r['doublons']=nodup
    print('doublons',nodup)
    (D/('Mesures/virage-'+nom+'.json')).write_text(json.dumps(r,indent=2,ensure_ascii=False))
if __name__=='__main__':
    if len(sys.argv)==1:rapide()
    else:scene(charger(sys.argv[1]),'V47')
