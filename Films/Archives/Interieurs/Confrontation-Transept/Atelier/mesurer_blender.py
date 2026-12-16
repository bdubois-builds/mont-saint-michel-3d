"""Contrôler dans Blender 4.5 les maillages évalués de la variante. Lecture seule."""
import bpy, os, csv, sys, json, hashlib
import numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parents[1]
V=Path(os.getenv("VOUTES",D.parent/'Voutes-Transept'))
src=V/'Mont-Saint-Michel-Voutes.blend'
assert hashlib.sha256(src.read_bytes()).hexdigest()=='2543b51467df7fa342aeebd181226019e908892cf01fb67fed3a98e64f925fb7'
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
def hit(a,O,d,i):
    p=a.ray_cast(O,d,16)[0]
    assert p is not None,(O,d)
    return round(p[i],5)
def table(f,en,l):
    with (D/f).open('w',encoding='utf-8',newline='') as out:
        w=csv.writer(out,lineterminator='\n');w.writerow(en.split());w.writerows(l)
niveaux=[];axes=[]
pl=arbre('VT • Croisée et deux bras du transept')
for k,n,ap,z,ban,dals,par in [
    ('TC',14.7078,13.52,74.57254,['V • TC • Deux travées','V • TC • Pénétrations','V • TC • Arc en plein','V • TC • Badigeon','V • TC • Piles et'],['V • TC • Dallage de pierre'],['V • TC • Abside et','V • TC • Assises courbes']),
    ('SM',-14.3944,-14.71,73.95,['V • SM • Petit appareil','V • SM • Claveaux','V • CR • SM •'],['V • SM • Dallage','V • SM • Lit de sable'],['V • CR • SM •','V • SM • Claveaux','V • SM • Petit appareil'])]:
    bas=arbre(*dals);a=arbre(*ban);b=arbre(*par)
    for e in (-2.,.002,2.):
        def h(t,y,s):return hit(t,(e,n,y),(0,0,s),2)
        sol,intra,haut,lit,sup=h(bas,75,-1),h(a,75,1),h(a,81,-1),h(pl,79,1),h(pl,82,-1)
        assert sol<intra<haut<lit<sup
        niveaux.append([k,e,n,sol,intra,haut,lit,sup,round(sup-sol,5),round(intra-sol,5),round(sup-intra,5)])
        print(niveaux[-1])
    for e in np.arange(111,124)/20:
        t,u=[hit(b,(e,ap,z),(0,i,0),1) for i in (-1,1)]
        axes.append([k,e,z,t,u,round((t+u)/2,5)])
        if e==5.85:print(axes[-1])
table('Blender.csv','zone E N sol intrados sommet_maille sous_face dallage hauteur_etage hauteur_libre dalle_vers_intrados',niveaux)
table('Absides.csv','zone E Z face_sud face_nord milieu',axes)
print('Nombre de vues et de liens',len(bpy.data.scenes),len(bpy.data.libraries))
