"""Cinq plans de lecture de la visite. Coupes dépliées dans le repère des Chevaliers."""
from controle import fixe,cadre
from pathlib import Path
import bpy,sys,json,numpy as np
from scipy.spatial import cKDTree
import shapely as shp
from mathutils import Vector as V
f,cible=map(Path,sys.argv[1:3])
bpy.ops.wm.open_mainfile(filepath=str(f.resolve()),load_ui=True,use_scripts=False)
sc=next(s for s in bpy.data.scenes if s.name.startswith('25 •'))
inv=fixe(sc.camera.parent).inverted()
poses=cadre(sc)
res=dict(unite='m',origine=sc.camera.parent.name,altitude=70.35,
         camera=poses[:,[0,1,2,5]].round(5).tolist(),plans=[])
identites=[
    ['La forêt de pierre','Le double vaisseau','De la table des moines','HT • Des Hôtes'],
    ['La forêt de pierre','Crypte Saint-Martin','Salle de la Roue','Liaisons sous le transept'],
    ['Salle de la Roue','Chapelle Saint-Étienne','Galerie nord-sud','Promenoir des moines'],
    ['Promenoir des moines','Salle des Chevaliers','Liaisons de la Merveille'],
    ['Cellier','CL • Contrechamp','Liaisons de la Merveille']]
limites=[(1,1585),(1585,3409),(3409,5291),(5291,6798),(6798,8496)]
for k,(debut,fin) in enumerate(limites):
    objets=[]
    for c in sc.collection.children:
        if any(tag in c.name for tag in identites[k]):
            objets.extend(o for o in c.all_objects if o.type=='MESH' and not o.hide_render)
    secteur=poses[debut-1:fin]
    if k==3:secteur=secteur[:1050]
    if k==4:secteur=secteur[485:]
    arbre=cKDTree(secteur[:,:2])
    lignes=[]
    for ob in objets:
        M=np.array(inv@fixe(ob));me=ob.data
        vs=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',vs)
        P=vs.reshape((-1,3))@M[:3,:3].T+M[:3,3]
        if not len(P):continue
        # Les plans de la vis se recouvrent en projection. Séparer l'étage haut et le Cellier.
        if k==3 and P[:,2].max()<-.24:continue
        if k==4 and P[:,2].min()>-4.5:continue
        q=P[:,2].copy()
        if k==0:
            if 'trois volées' in ob.name or 'Descente •' in ob.name or ob.name.startswith('HT •'):
                y=(np.array(fixe(sc.objects['HT • Repère des Hôtes']).inverted()@fixe(sc.camera.parent))[1])
                yp=P@y[:3]+y[3]
                niveau=.242+2.44*np.clip((.438-yp)/5.14,0,1)
                if 'trois portes' in ob.name:niveau=.315
            elif 'Passage' in ob.name or 'piles' in ob.name or 'déambulatoire' in ob.name or 'bas-chœur' in ob.name:
                niveau=2.702
            else:niveau=np.where(P[:,1]<-18.,2.7,.24)
        elif k==4:
            niveau=-7.36
        else:
            dist,j=arbre.query(P[:,:2])
            niveau=secteur[j,2]-.292
            if k==3 and 'Chevaliers' in ob.name:niveau=1.19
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
cible.write_text(json.dumps(res,separators=(',',':'),ensure_ascii=False))
