"""Six plans de lecture de la visite. Coupes dépliées dans le repère des Chevaliers."""
from controle import fixe,cadre
from pathlib import Path
import bpy,sys,json,numpy as np
import shapely as shp
from mathutils import Vector as V
f,cible=map(Path,sys.argv[1:3])
bpy.ops.wm.open_mainfile(filepath=str(f.resolve()),load_ui=True,use_scripts=False)
sc=next(s for s in bpy.data.scenes if s.name.startswith('26 •'))
inv=fixe(sc.camera.parent).inverted()
poses=cadre(sc)
res=dict(unite='m',origine=sc.camera.parent.name,altitude=70.35,
         camera=poses[:,[0,1,2,5]].round(5).tolist(),plans=[])
# Coupe du tronçon ajouté. Les cinq plans issus des salles suivantes
# restent dans le même repère. La ligne de coupe du degré se replie aux paliers.
identites=[['Réfectoire','De la table des moines','RF • Escalier']]
decalage=len(poses)-8496
limites=[(1,1237)]
HT=np.array(fixe(sc.objects['HT • Repère des Hôtes']).inverted()@fixe(sc.camera.parent))
for k,(debut,fin) in enumerate(limites):
    objets=[]
    for c in sc.collection.children:
        if any(tag in c.name for tag in identites[k]):
            objets.extend(o for o in c.all_objects if o.type=='MESH' and not o.hide_render)
    lignes=[]
    for ob in objets:
        M=np.array(inv@fixe(ob));me=ob.data
        vs=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',vs)
        P=vs.reshape((-1,3))@M[:3,:3].T+M[:3,3]
        if not len(P):continue
        # Coupe au niveau des tables, puis à hauteur d'appui dans l'escalier.
        x,y,z=(P@HT[:3,:3].T+HT[:3,3]).T
        q=z.copy()
        if 'réfectoire' in ob.name.lower() or 'cloître' in ob.name.lower():niveau=9.742
        elif 'trois volées' in ob.name or 'Descente •' in ob.name or ob.name.startswith('RF •'):
            haut=9.-3.45*np.clip((x-23.63)/6.20,0,1)
            bas=2.44+3.11*np.clip((x-24.25)/5.58,0,1)
            niveau=1.14+np.where(y<-6.182,bas,haut)
        elif 'Passage' in ob.name:continue
        else:niveau=1.16
        q-=niveau
        if q.max()<0 or q.min()>0:continue
        t=np.empty(len(me.loop_triangles)*3,'i');me.loop_triangles.foreach_get('vertices',t)
        tris=t.reshape((-1,3));s=q[tris]
        tris=tris[(s.min(1)<0)&(s.max(1)>0)]
        if not len(tris):continue
        # Les deux arêtes qui changent de signe donnent le segment de section.
        l=tris.ravel();r=np.roll(tris,-1,axis=1).ravel();sel=(q[l]>=0)!=(q[r]>=0)
        u=l[sel];w=r[sel]
        x=P[u,:2]+(P[w,:2]-P[u,:2])*(q[u]/(q[u]-q[w]))[:,None]
        lignes.extend(x.reshape((-1,2,2)).round(3))
    geom=shp.MultiLineString(lignes)
    g=shp.simplify(shp.buffer(geom,.05,quad_segs=2),.037,preserve_topology=True)
    polys=[]
    for a in shp.get_parts(g):
        if a.area<.02:continue
        for j,ring in enumerate([a.exterior,*a.interiors]):
            if j and abs(shp.Polygon(ring).area)<.024:continue
            polys.append([[round(x,2),round(y,2)] for x,y in ring.coords])
    print(k,len(objets),len(polys),np.round(g.bounds,2),flush=True)
    res['plans'].append(dict(debut=debut,fin=fin,section=polys))
ancien=json.loads((Path(__file__).resolve().parents[2]/'Hotes/Coupe.json').read_text())
assert ancien['origine']==res['origine'] and ancien['camera']==res['camera'][decalage:]
for plan in ancien['plans']:
    for cle in ('debut','fin'):plan[cle]+=decalage
    res['plans'].append(plan)
res['plans'][1]['debut']=1237
cible.write_text(json.dumps(res,separators=(',',':'),ensure_ascii=False))
