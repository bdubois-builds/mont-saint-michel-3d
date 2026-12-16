"""Couper les maillages de la scène 27 et conserver l'origine commune HT, en mètres."""
import bpy,numpy as np,shapely as sp
from pathlib import Path
from controle import fixe,cadre
from mouvement import N
import sys,json

src,out=map(Path,sys.argv[1:3])
bpy.ops.wm.open_mainfile(filepath=str(src.resolve()),load_ui=True,use_scripts=False)
s=next(sc for sc in bpy.data.scenes if sc.name.startswith('27 •'))
ref=fixe(s.camera.parent)
ht=fixe(s.objects['HT • Repère des Hôtes'])
local=np.array(ht.inverted()@ref)
mv=np.array(ref.inverted()@ht)
poses=cadre(s)
tr=poses[:N+1,:3]@local[:3,:3].T+local[:3,3]
cible=out.parent
meubles={'tables et bancs','bancs à semelles'}
# Rectangles de découpe dans les deux axes de lecture de chaque coupe.
axes={
 'plan':(2,10.20,[0,1],(-15.,-12.,51.91,12.1)),
 'table':(2,9.744,[0,1],(16.,-2.,51.,9.)),
 'banc':(2,9.43,[0,1],(16.,-2.,51.,9.)),
 'travers':(0,15.45,[1,2],(1.2,8.78,5.78,12.36)),
 'long':(1,3.49,[0,2],(10.28,8.80,19.9,14.3))}
segments={k:[] for k in axes}
def coupe(P,T,key):
    j,val,xy,rect=axes[key]
    q=P[:,j]-val
    if not (q.min()<0<=q.max()):return
    h=q[T];u=T[(h.min(1)<0)&(h.max(1)>=0)]
    if not len(u):return
    a=u.ravel();b=np.roll(u,-1,axis=1).ravel()
    sel=(q[a]<0)!=(q[b]<0)
    a=a[sel];b=b[sel]
    r=(q[a]/(q[a]-q[b]))[:,None]
    S=(P[a]+r*(P[b]-P[a]))[:,xy].reshape((-1,2,2))
    segments[key].extend(S.round(4))
actifs=set()
for col in s.collection.children:
    if col.name.startswith(('RF • Vue vers le préau','CL •','Réfectoire •','RF • Réfectoire')):
        actifs.update(o for o in col.all_objects if o.type=='MESH' and not o.hide_render)
actifs.update(o for o in s.objects if o.name.startswith('Réfectoire • banquettes'))
for ob in sorted(actifs,key=lambda o:o.name):
    me=ob.data
    if not len(me.vertices):continue
    M=np.array(ht.inverted()@fixe(ob))
    b=np.array(ob.bound_box)
    if not np.all(b==-1):
        bb=b@M[:3,:3].T+M[:3,3]
        if bb[:,2].max()<8.78 or bb[:,2].min()>14.31:continue
        if bb[:,2].min()>10.21 and bb[:,0].max()<10.27:continue
        if bb[:,2].max()<9.35 and bb[:,0].max()<10.27:continue
    pts=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',pts)
    p=pts.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    t=np.empty(len(me.loop_triangles)*3,'i');me.loop_triangles.foreach_get('vertices',t)
    t=t.reshape(-1,3)
    if any(k in ob.name.lower() for k in meubles):
        coupe(p,t,'table');coupe(p,t,'banc')
    else:coupe(p,t,'plan')
    if p[:,0].max()>=10.27 and p[:,0].min()<19.91:
        coupe(p,t,'travers');coupe(p,t,'long')
lignes={}
def rangs(g,eps=0.0006):
    g=sp.simplify(g,eps)
    return [np.round(np.asarray(a.coords),4).tolist() for a in sp.get_parts(g) if a.geom_type in ('LineString','LinearRing') and a.length>.001]
for k,L in segments.items():
    domaine=sp.box(*axes[k][3])
    g=sp.intersection(sp.MultiLineString(L),domaine)
    g=sp.line_merge(sp.unary_union(g,grid_size=.0005))
    lignes[k]=rangs(g,.001 if k in ['plan','banc','table'] else .0005)
    print(k,len(L),len(lignes[k]))
    assert len(lignes[k])>3
# Relevé vectoriel réutilisable. Les coordonnées ne sont pas le tracé épaissi du lecteur.
releve=dict(unite='m',repere='HT',repere_monde=np.array(ht).round(8).tolist(),
            vers_visite=mv.round(8).tolist(),sections=axes,lignes=lignes,trajet_HT=tr.round(5).tolist())
(cible/'Releve-HT.json').write_text(json.dumps(releve,ensure_ascii=False,separators=(',',':')))
def projection(g):
    u=np.asarray(g)
    return (u@mv[:2,:2].T+mv[:2,3]).round(3).tolist()
coll=[]
for keys,w in [(('plan',),.045),(('table','banc'),.022)]:
    f=sp.MultiLineString([g for k in keys for g in lignes[k]])
    r=sp.simplify(sp.buffer(f,w,quad_segs=2),.019,preserve_topology=True)
    for p in sp.get_parts(r):
        if p.area<.007:continue
        for i,ring in enumerate([p.exterior,*p.interiors]):
            if i and sp.Polygon(ring).area<.01:continue
            coll.append(projection(ring.coords))
ancien=json.loads((Path(__file__).resolve().parents[2]/'Refectoire/Coupe.json').read_text())
camera=poses[:,[0,1,2,5]].round(5).tolist()
assert ancien['camera']==camera[N:] and ancien['origine']==s.camera.parent.name
for plan in ancien['plans']:
    for cle in ['debut','fin']:plan[cle]+=N
ancien['camera']=camera
ancien['plans'].insert(0,dict(debut=1,fin=N+1,section=coll))
out.write_text(json.dumps(ancien,ensure_ascii=False,separators=(',',':')))
print('Lecture',len(coll),'polygones, 7 plans, traçage et repères cohérents')

