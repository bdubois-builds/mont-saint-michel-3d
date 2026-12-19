"""Contrôles de visibilité, hauteur libre et jonctions sur les surfaces évaluées."""
from ensemble import *
from inventaire import objets
from atlas import array
from mathutils.bvhtree import BVHTree
import csv
def sous_ensemble(sc,bas,haut,sans=()):
    dg=bpy.context.evaluated_depsgraph_get()
    V=[];T=[];noms=[];ids=[]
    for o in objets(sc):
        if o.name.startswith(sans) or o.type!='MESH' or o.name=='Atmosphère de l’abbatiale':continue
        a=o.evaluated_get(dg);m=a.data;M=np.asarray(a.matrix_world)
        bb=np.array(a.bound_box)@M[:3,:3].T+M[:3,3]
        if (bb.max(0)<bas).any()or(bb.min(0)>haut).any():continue
        p=array(m.vertices,'co',3,'f')@M[:3,:3].T+M[:3,3]
        f=array(m.loop_triangles,'vertices',3)
        if not len(f):continue
        ok=((p[f].max(1)>bas)&(p[f].min(1)<haut)).all(1)
        if not ok.any():continue
        j,inv=np.unique(f[ok].ravel(),return_inverse=True)
        T.extend((inv.reshape(-1,3)+len(V)).tolist());V.extend(p[j].tolist());ids.extend([len(noms)]*ok.sum());noms.append(o.name)
    tree=BVHTree.FromPolygons(V,T,all_triangles=True)
    def lancer(p,dir,limite,distance=False):
        q,_,k,t=tree.ray_cast(p,dir,limite)
        if q is None:return 'vide',0.
        return noms[ids[k]],t if distance else q.z
    return lancer
def autres(sc):
    t={};sondes=[];charges=Counter()
    cast=sous_ensemble(sc,[31,-19,68],[44,-1,78])
    for u,z,h,w in BAIES:
        for v in [-.26,0,.26]:
            p=L(u+v*w,.698,z+.57*h)
            n,_=cast(p,(-L.s,L.c,0.),2.65)
            charges[n]+=1
            sondes.append(['Logis',*p,n,None])
    t['baies']=charges
    cast=sous_ensemble(sc,[-54,-31,61],[-38,-19,69])
    sols=Counter();plafonds=Counter();libre=[];deltes=[]
    for x,r,s,h in OUV[:2]:
        for u in np.linspace(x-r*.72,x+r*.72,11):
            for d in np.linspace(-2.615,-.185,15):
                a,b=O.uv(*B(u,d,0)[:2]);h0=63.321-.0295*a-.015*b
                p=B(u,d,h0+1.25)
                n,z=cast(p,(0.,0.,-1.),2.)
                m,Z=cast(p,(0.,0.,1.),4.6)
                sols[n]+=1;plafonds[m]+=1;libre.append(Z-z);deltes.append(z-max(63.219,h0+.041))
                sondes.append(['Sol',*p,n,z]);sondes.append(['Voûte',*p,m,Z])
    t.update(sols=sols,voutes=plafonds,hauteur_min=round(min(libre),4),ecart_sol=[round(float(e),4)for e in (min(deltes),max(deltes))])
    # Les deux sommets de chaque rail doivent coïncider à la coupe Y=-31,40.
    def coupe(prefix):
        obj=next(i for i in sc.objects if i.name.startswith(prefix))
        a=monde(obj,obj.data.vertices)
        return a[(abs(a[:,1]+31.4)<.0001)&(a[:,2]>69.36)]
    points=coupe('Poulain • voie du traîneau')
    b=coupe('V48 • 17')
    assert len(points)==4
    t['rails_mm']=[round(float(1000*np.linalg.norm(b-p,axis=1).min()),4)for p in points]
    for p,e in zip(points,t['rails_mm']):sondes.append(['Rail',*p,'Distance (mm)',e])
    with (D/'Mesures/sondes.csv').open('w')as f:
        w=csv.writer(f);w.writerow(['secteur','x','y','z','premier impact ou test','altitude ou distance']);w.writerows(sondes)
    print('Sondes',t)
    return t
