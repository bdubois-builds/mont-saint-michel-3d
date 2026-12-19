"""Rejouer les rayons du master dans l'extrait rouvert. Mesurer les deux parcours dans leur contexte."""
import bpy, csv, json, numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
from controles import sous_ensemble, D, array
from collections import Counter

bpy.ops.wm.open_mainfile(filepath=str(D/'Midi-V51.blend'),load_ui=False,use_scripts=False)
sc=bpy.context.scene
tir=sous_ensemble(sc,[-30,-28,79.9],[5,-6,96.7])
sondes=list(csv.DictReader(open(D/'Mesures/sondes.csv')))
assert len(sondes)==450
compte=Counter();meme=0
for s in sondes:
    a,b=(np.array([float(s[k+i])for k in 'xyz']) for i in ('1','2'))
    t=np.linalg.norm(b-a)
    o,d=tir(a,(b-a)/t,t)
    if o==s['surface']:meme+=1
    cibles=('vide',) if s['zone'] in ('Ouest','Sud') else ('Tripartition','V51 • 04') if s['zone']=='Clair-étage' else ('Bas-côté','V51 • 04') if s['zone']=='Collatéral' else ('Bras sud','Verrières')
    if o.startswith(cibles):compte[s['zone']]+=1
    else:print(s['zone'],o,s['surface'])
print('Extrait',compte,meme,flush=True)
assert sum(compte.values())==len(sondes)
del tir
positions=[]
for nom in ('Le long des baies','Autour de l’oratoire'):
    cam=sc.objects['Visite • '+nom]
    q={c.array_index:c for c in cam.animation_data.action.fcurves if c.data_path=='location'}
    positions.extend([[q[k].evaluate(i)for k in range(3)]for i in range(1,362)])
positions=np.array(positions)
dg=bpy.context.evaluated_depsgraph_get()
proches=[]
for o in sc.objects:
    if o.type!='MESH' or o.hide_render:continue
    a=o.evaluated_get(dg);m=a.data;M=np.asarray(a.matrix_world)
    v=array(m.vertices,'co',3,'f')@M[:3,:3].T+M[:3,3]
    f=array(m.loop_triangles,'vertices',3)
    tree=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
    d=np.array([tree.find_nearest(p)[3]for p in positions])
    proches.append((float(d.min()),o.name,int(d.argmin())))
    del tree
print('Dégagement',min(proches))
z,n,t=min(proches)
assert z>.2 and len(proches)==71
(D/'Mesures/extrait.json').write_text(json.dumps(dict(sondes=compte,premier_objet_identique=meme,distances=len(positions),objets=len(proches),distance_min_m=z,proche=n,parcours=1+t//361,image=t%361+1),ensure_ascii=False,indent=2))

