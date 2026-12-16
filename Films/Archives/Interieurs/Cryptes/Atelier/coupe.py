"""Coupe horizontale à hauteur variable suivant les niveaux. Géométrie des maillages Blender."""
import bpy,sys,json,numpy as np,math
from mathutils import Vector as V
from pathlib import Path
import shapely as shp
from controle import fixe,cadre
f,cible=map(Path,sys.argv[1:3])
bpy.ops.wm.open_mainfile(filepath=str(f.resolve()),load_ui=True,use_scripts=False)
v=next(s for s in bpy.data.scenes if s.name.startswith('24 •'))
rep=fixe(v.objects['CR • Repère de Saint-Martin'])
inv=rep.inverted()
film=cadre(v)
m=inv@fixe(v.camera.parent)
rap=[]
for i,row in enumerate(film[:1825]):
    pos=m@V(row[:3])
    rap.append([*(round(p,4) for p in pos),round(float(row[5]+m.to_euler().z),5)])
objets=[]
for col in v.collection.children:
    if any(k in col.name for k in ['La forêt de pierre','Crypte Saint-Martin','Salle de la Roue','Liaisons sous le transept']):
        objets.extend(o for o in col.all_objects if o.type=='MESH' and not o.hide_render)
# La face ouest appartient au raccord de Saint-Étienne.
objets.extend(o for o in v.objects if o.type=="MESH" and not o.hide_render and (o.name.startswith("SE • Roue •") or "SE • Sept marches" in o.name) and o not in objets)
print('Objets',len(objets))
segments=[]
for o in objets:
    tr=np.array(inv@fixe(o))
    me=o.data
    vs=np.empty(len(me.vertices)*3,'f')
    me.vertices.foreach_get('co',vs)
    pts=vs.reshape(-1,3)@tr[:3,:3].T+tr[:3,3]
    x,y,z=pts.T
    niveau=np.interp(x,[-17,-16.34,-11.84,-8.07,-6.64,-6.07,-4.85,-3.94,2.5,3.85],
                      [-1.14,-1.14,1.225,1.225,.562,.417,.417,0,0,.76])
    t=np.empty(len(me.loop_triangles)*3,'i')
    me.loop_triangles.foreach_get('vertices',t)
    tris=t.reshape(-1,3)
    hauteurs=z-niveau-1.217
    a=hauteurs[tris]
    keep=(a.min(1)<0)&(a.max(1)>0)
    for tri in tris[keep]:
        lin=[]
        for l,r in [(0,1),(0,2),(1,2)]:
            u,w=tri[l],tri[r]
            if (hauteurs[u]>0)!=(hauteurs[w]>0):
                q=hauteurs[u]/(hauteurs[u]-hauteurs[w])
                lin.append(tuple(np.round(pts[u,:2]*(1-q)+q*pts[w,:2],2)))
        if len(lin)==2 and lin[0]!=lin[1]:segments.append(lin)
g=shp.MultiLineString(segments)
# Une seule encre pour l'épaisseur de chaque parement, traits secondaires supprimés.
g=shp.simplify(shp.buffer(g,.049,quad_segs=2),.034,preserve_topology=True)
polys=[]
for q in shp.get_parts(g):
    if q.area<.02:continue
    for i,ring in enumerate([q.exterior,*q.interiors]):
        if i and abs(shp.Polygon(ring).area)<.024:continue
        polys.append([[round(x,3),round(y,3)] for x,y in ring.coords])
res=dict(unite='m',origine='CR • Repère de Saint-Martin',section=polys,camera=rap)
print(len(polys),'contours',len(rap),'poses')
cible.write_text(json.dumps(res,separators=(',',':'),ensure_ascii=False))
