"""Enveloppe de sécurité de la caméra dans le lot isolé et contrôle des surfaces."""
import bpy,json,numpy as np,hashlib
from pathlib import Path
from mathutils.bvhtree import BVHTree
import solides
from ensemble import COL,NOMS
from vues import vues
from repere import xyz
from visite import itineraire
import bmesh
from repere import monde
from vues import proches as cadres
f=Path('Poulain-V55.blend').resolve()
bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)
scene=bpy.context.scene
assert not bpy.data.libraries
lot=scene.collection.children[COL];assert len(lot.objects)==NOMS
images=[i for i in bpy.data.images if i.source=='FILE']
assert all(i.packed_file for i in images)
ev=bpy.context.evaluated_depsgraph_get()
camera=np.loadtxt('Mesures/camera-master.csv',delimiter=',',skiprows=1);assert len(camera)==2304
assert scene.frame_end==361
# Comparaison des géométries de contexte avec le fichier complet, après évaluation des modificateurs.

master=np.load('secteur-apres.npz')
lookup={x[0]:j for j,x in json.load(open('secteur-apres.json')).items()}
for n in cadres:
    i=lookup[n]
    o=scene.objects[n].evaluated_get(ev)
    co=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',co)
    mat=np.array(o.matrix_world)
    v=co.reshape(-1,3)@mat[:3,:3].T+mat[:3,3]
    assert np.allclose(v,monde(master[str(i)+'v']),rtol=0,atol=2.e-5),n
tours=[]
for j,nom in enumerate(['Le long des infirmeries','Devant les trois lancettes']):
    c=scene.objects['Visite • '+nom]
    loc={k.array_index:k for k in c.animation_data.action.fcurves if k.data_path=='location'}
    for f in range(1,362):
        pos=np.array([loc[i].evaluate(f) for i in range(3)])
        assert max(abs(pos-itineraire(j,(f-1)/360.)[0]))<.0001
        tours.append(pos)
dt=np.full(len(tours),np.inf)
d=np.full(len(camera),np.inf);z={};mat=set()
lignes=[]
for o in lot.objects:
    a=o.evaluated_get(ev);m=a.data
    assert m.uv_layers.active and not o.hide_render
    assert all(i and i.use_nodes for i in m.materials)
    mat.update(i.name for i in m.materials)
    uv=np.empty(2*len(m.loops),'f')
    m.uv_layers.active.data.foreach_get('uv',uv);assert np.isfinite(uv).all()
    # Les sommets du lot sont exprimés dans le repère monde.
    assert np.max(np.abs(np.array(a.matrix_world)-np.eye(4)))<1.e-6
    bm=bmesh.new();bm.from_mesh(m)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    assert min(f.calc_area()for f in bm.faces)>1.e-10
    assert bm.calc_volume(signed=True)>0,o.name
    bm.free()
    lignes.append(solides.controle(o,m))
    bvh=BVHTree.FromObject(o,ev)
    dt=np.minimum(dt,np.array([bvh.find_nearest(p)[3] for p in tours]))
    dist=np.array([bvh.find_nearest(p)[3]for p in camera[:,1:]])
    z[o.name]=dict(triangles=len(m.loop_triangles),distance=round(float(dist.min()),4),image=int(dist.argmin()+1))
    d=np.minimum(d,dist)
solides.ecrire(lignes)
assert d.min()>.5 and len(images)>0
assert dt.min()>.65,dt.min()
r=dict(positions_visite=len(tours),distance_visite_m=round(float(dt.min()),4),images_integrees=len(images),materiaux=sorted(mat),cameras=len([i for i in scene.objects if i.type=='CAMERA']),objets=z,
    image_proche=int(1+d.argmin()),distance_minimale_m=round(float(d.min()),4),positions=len(camera))
Path('Mesures/controle.json').write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
Path('Mesures/cadrages.json').write_text(json.dumps({k:vues[k] for k in vues},ensure_ascii=False,indent=2)+'\n')
print('V55',r['images_integrees'],len(mat),r['cameras'],r['image_proche'],r['distance_minimale_m'])
