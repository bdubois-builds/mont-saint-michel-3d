"""Intersections horizontales avec les maillages finaux, en repère local du sol.
Ne se servir que des objets construits et repris dans les deux maisons.
"""
import sys, json, bpy, numpy as np
from pathlib import Path as P
sys.path.insert(0,str(P('Atelier').resolve()))
from commun import ecrire,sha
import maison,office
f=P(sys.argv[1]).resolve()
bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)
s=bpy.context.scene
def trancher(verts,triangles,n):
    z=verts[:,2]-n
    dz=z[triangles]
    act=triangles[(dz.min(1)<0)&(dz.max(1)>=0)]
    if not len(act):return []
    a=act.reshape(-1)
    b=np.roll(act,-1,axis=1).reshape(-1)
    t=(z[a]<0)!=(z[b]<0)
    a,b=a[t],b[t]
    r=verts[a,:2]+(verts[b,:2]-verts[a,:2])*(z[a]/(z[a]-z[b]))[:,None]
    r=np.round(r.reshape(-1,4),4)
    return r[(r[:,:2]!=r[:,2:]).any(1)].tolist()
result=dict(scene=sha(f))
for name,zone,M,extra,id in [
    ('057','Séjour sur la terrasse',maison.T,['057   Maison','Baies   ·   Maison.021','Vitrage et détails · Baies   ·   Maison.021'],'CO5'),
    ('041','Cellier sous les combles',office.M,['041   Maison','V60 • Cour en contrebas • deux niveaux et onze marches'],'CO3')]:
    local=np.linalg.inv(np.array(M))
    coll=next(c for c in s.collection.children if c.name=='V61 • '+zone)
    route=next(r for r in json.loads(s['Trajets']) if r['id']==id)
    etude=json.loads(P('Controle/etude.json').read_text())['maison' if name=='057' else 'office']['details']
    def xy(p):return np.round((local@np.r_[p,1])[:2],4).tolist()
    section=dict(axe=[xy(p)for p in route['points']],id=id,contour=[xy(p)for p in etude['contour']],pieces={})
    for o in [*coll.all_objects,*(s.objects[n] for n in extra)]:
        if o.type!='MESH':continue
        ma=o.data
        p=np.empty(len(ma.vertices)*3,np.float32)
        ma.vertices.foreach_get('co',p)
        a=local@np.array(o.matrix_world)
        v=p.reshape(-1,3)@a[:3,:3].T+a[:3,3]
        t=np.empty(len(ma.loop_triangles)*3,np.int32)
        ma.loop_triangles.foreach_get('vertices',t)
        niveaux={}
        for n in (.436,.763,.938,1.21):
            contours=trancher(v,t.reshape(-1,3),n)
            if contours:niveaux[str(n)]=contours
        if niveaux:section['pieces'][o.name]=niveaux
    result[name]=section
    print('Coupes',name,list(section['pieces']),flush=True)
ecrire('Controle/coupes.json',result)
print('FIN')
