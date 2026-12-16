"""Contrôler dans Blender 4.5 les maillages évalués de la variante. Lecture seule."""
import bpy, os, csv, json, hashlib
import numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parents[1]
V=Path(os.getenv("VOUTES",D.parent/'Voutes-Transept'))
src=V/'Mont-Saint-Michel-Voutes.blend'
assert hashlib.sha256(src.read_bytes()).hexdigest()=='2543b51467df7fa342aeebd181226019e908892cf01fb67fed3a98e64f925fb7'
liens=json.loads((V/'Bibliotheques.json').read_text())
assert len(liens)==9
for nom,digest in liens.items():
    h=hashlib.sha256()
    with (V.parent/nom).open('rb') as f:
        while b:=f.read(1024*1024):h.update(b)
    assert h.hexdigest()==digest,nom
bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
assert len(bpy.data.scenes)==32 and len(bpy.data.libraries)==9 and not any(o.is_missing for o in bpy.data.objects)
sc=next(s for s in bpy.data.scenes if s.name.startswith('00 •'))
bpy.context.window.scene=sc
dg=bpy.context.evaluated_depsgraph_get()
def objet(o):return o.evaluated_get(dg)
rep=objet(sc.objects['Croisée • quatre ogives et œil de cloches']).matrix_world.copy()
rep[2][3]=0
M=rep.inverted()
def geom(o):
    eo=objet(o);m=eo.data
    A=np.array(M@eo.matrix_world)
    p=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',p)
    t=np.empty(len(m.loop_triangles)*3,'i');m.loop_triangles.foreach_get('vertices',t)
    return p.reshape((-1,3))@A[:3,:3].T+A[:3,3],t.reshape((-1,3))
def arbre(*prefix):
    vv=[];tt=[];n=0
    for o in sc.objects:
        if o.type!='MESH' or not o.name.startswith(prefix):continue
        v,t=geom(o)
        if not len(t):continue
        vv.append(v);tt.append(t+n);n+=len(v)
    return BVHTree.FromPolygons(np.concatenate(vv),np.concatenate(tt),all_triangles=True)
def table(f,en,l):
    with (D/f).open('w',encoding='utf-8',newline='') as out:
        w=csv.writer(out,lineterminator='\n');w.writerow(en.split());w.writerows(l)
# Extraction de la section des fûts, sans dépendre de la numérotation des faces.
v,t=geom(sc.objects["Dix piles, deux colonnes et supports des chapelles"])
T=v[t]
coupes=[]
for z in (73.5,74.,74.5):
    U=np.roll(T,-1,axis=1)
    sel=(T[:,:,2]<=z)&(U[:,:,2]>z)
    X,Y=T[sel],U[sel]
    p=X[:,:2]+(Y-X)[:,:2]*((z-X[:,2])/(Y[:,2]-X[:,2]))[:,None]
    for j,(e,n) in enumerate([(13.88,5),(16.61,5),(19.04,3.68),(20.41,1.36),
                              (20.41,-1.36),(19.04,-3.68),(16.61,-5),(13.88,-5)],1):
        q=p[np.linalg.norm(p-[e,n],axis=1)<1.08]
        span=np.ptp(q,axis=0)
        assert len(q)>80 and np.all((1.4<span)&(span<1.75)),(j,len(q),span)
        c=(q.min(0)+q.max(0))/2
        coupes.append([j,z,len(q),*np.round(c,6),*np.round(span,6)])
table("Piles.csv","pile Z sommets E N portee_E portee_N",coupes)

# Les premières faces incluent le parement. On conserve les impacts bruts.
tirs=[]
for k,n,z0,prefixes in [
    ("TC",13.52,74.57254,("V • TC • Abside et","V • TC • Assises courbes")),
    ("SM",-14.71,73.95,("V • CR • SM •","V • SM • Claveaux","V • SM • Petit appareil"))]:
    b=arbre(*prefixes)
    for dz in (-.25,0,.25):
        for i in range(102,129):
            e=i/20
            h=[b.ray_cast((e,n,z0+dz),(0,sign,0),5)[0] for sign in (-1,1)]
            if any(x is None for x in h):
                print("hors du parement",k,e,dz)
                continue
            s,u=[round(x[1],5) for x in h]
            tirs.append([k,e,round(z0+dz,5),dz,s,u,round((s+u)/2,6)])
table("Cordes.csv","zone E Z ecart_Z sud nord milieu",tirs)
print(len(coupes),"centres de pile et",len(tirs),"cordes, 32 scènes et 9 bibliothèques.")
