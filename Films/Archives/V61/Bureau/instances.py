"""Complément de la vérification sur les collections instanciées (mobilier, statuaire).
Réaliser temporairement les exemplaires proches des tracés. Ne pas réenregistrer le .blend.
"""
import sys,os,json,bpy,numpy as np
from pathlib import Path as P
from mathutils import Matrix,Vector
sys.path.insert(0,str(P('Atelier').resolve()))
from verifier import evaluer
from commun import sha
source=P(sys.argv[1]).resolve()
bpy.ops.wm.open_mainfile(filepath=str(source),use_scripts=False,load_ui=False)
s=bpy.context.scene
routes=json.loads(s['Trajets'])
boites=[]
for r in routes:
    z=np.array(r['points'])
    boites.append((z.min(0)-[1,1,1],z.max(0)+[1,1,2.5]))
def exemplaires(o,M):
    col=o.instance_collection
    mat=M@Matrix.Translation(-col.instance_offset)
    for child in col.all_objects:
        if child.hide_render:continue
        C=mat@child.matrix_world
        if child.instance_type=='COLLECTION' and child.instance_collection:
            yield from exemplaires(child,C)
        elif child.type=='MESH':
            yield child,C
dg=bpy.context.evaluated_depsgraph_get()
obj=[]
bronze=[]
for ob in list(s.objects):
    if ob.hide_render or not ob.visible_get() or ob.instance_type!='COLLECTION' or not ob.instance_collection:continue
    for enfant,m in exemplaires(ob,ob.matrix_world):
        ev=enfant.evaluated_get(dg)
        box=np.array([m@Vector(p) for p in ev.bound_box])
        if not any((box.min(0)<v).all() and (box.max(0)>u).all() for u,v in boites):continue
        me=bpy.data.meshes.new_from_object(ev,depsgraph=dg)
        if not len(me.polygons):continue
        o=bpy.data.objects.new('Ex. '+ob.name,me)
        o.matrix_world=m
        obj.append(o)
        if ob.name=='Statue du parvis • bronze patiné':
            pts=np.empty(len(me.vertices)*3,np.float32)
            me.vertices.foreach_get('co',pts)
            bronze.extend(pts.reshape(-1,3)@np.array(m)[2,:3]+m.translation.z)
for o in obj:s.collection.objects.link(o)
bpy.context.view_layer.update()
print('Exemplaires',len(obj),'Bronze',len(bronze),min(bronze),max(bronze),flush=True)
avant=P.cwd()
(avant/'Controle/indirect/Controle').mkdir(exist_ok=True,parents=True)
os.chdir(avant/'Controle/indirect')
essais=[evaluer(s,r) for r in routes]
rapport=dict(scene=sha(source),copies=len(obj),bronze=dict(sommets=len(bronze),z_min=min(bronze),z_max=max(bronze),sommet_socle=24.35),
             parcours=[{k:d[k] for k in ('id','appuis','anomalies','couverture')}for d in essais])
(avant/'Controle/instances.json').write_text(json.dumps(rapport,ensure_ascii=False,indent=1))
print('FIN',flush=True)
