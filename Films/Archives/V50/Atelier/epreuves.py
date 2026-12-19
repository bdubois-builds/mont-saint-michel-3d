"""Études Cycles des matériaux du master V49 ou V50. Chargement sélectif, sans modification du fichier."""
from pathlib import Path
import json
from vues import vues
D=Path(__file__).resolve().parents[1]
import bpy,sys,math
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
from voisinage import liste,choeur
with bpy.data.libraries.load(str(Path(sys.argv[1]).resolve()),link=False)as (src,out):
    out.objects=[n for n in src.objects if n in liste or n in choeur or n.startswith(('V49 •','V50 •'))]
for ob in out.objects:
    if ob:sc.collection.objects.link(ob)
print('Extrait',len(sc.objects),'objets',len(bpy.data.materials),'matières',len(bpy.data.images),'images')
for im in bpy.data.images:
    if im.source=='FILE' and im.packed_file is None and not Path(bpy.path.abspath(im.filepath,library=im.library)).exists(): print('Image absente',im.name)
sc.frame_set(398)
if sys.argv[4].startswith('Test'):
    from ensemble import construire
    construire(sc)
    bpy.context.view_layer.update()
if (D/'Atelier'/'cibles.py').exists() and sys.argv[4] in ('V49','V50'):
    from reperage import relever
    relever(sc,sys.argv[4])
if sys.argv[5:]==['Repere']:sys.exit(0)
r=sc.render;r.engine='CYCLES';r.threads_mode='FIXED';r.threads=4
r.resolution_x=int(sys.argv[2]);r.resolution_y=round(r.resolution_x*.6);r.resolution_percentage=100
r.image_settings.file_format='JPEG';r.image_settings.quality=97
sc.cycles.samples=int(sys.argv[3]);sc.cycles.max_bounces=4;sc.cycles.use_denoising=True
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.world=bpy.data.worlds.new('Ciel de contrôle');sc.world.use_nodes=True
sky=sc.world.node_tree.nodes['Background'];sky.inputs[0].default_value=(.76,.858,1,1)
sky.inputs[1].default_value=1.16
light=bpy.data.lights.new('Matin','SUN');light.energy=5;light.angle=.078;light.color=(1,.887,.748)
ob=bpy.data.objects.new('Matin',light);sc.collection.objects.link(ob)
ob.rotation_euler=Vector((-.88,-.61,-.84)).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.cameras.new('Détail');sc.camera=bpy.data.objects.new('Détail',cam);sc.collection.objects.link(sc.camera)
cam.clip_start=.05;cam.clip_end=25000
for nom in (sys.argv[5:]or list(vues)):
    pos,cible,f=vues[nom];sc.camera.location=pos;cam.lens=f
    sc.view_settings.exposure=.34;sc.camera.rotation_euler=(Vector(cible)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    ob.rotation_euler=Vector((.48,1.11,-1)).to_track_quat('-Z','Y').to_euler()
    # Élimination par les plans latéraux du cadre, sans enlever les lanceurs d'ombre proches.
    matrice=sc.camera.rotation_euler.to_matrix().transposed()
    for o in sc.objects:
        if o.type!='MESH':continue
        if o.name in choeur and nom not in ('Parvis','Entree'):
            o.hide_render=True
            continue
        p=[matrice@(o.matrix_world@Vector(p)-sc.camera.location)for p in o.bound_box]
        o.hide_render=(all(q.z>5. for q in p) or any(all(sign*q[j]>m*max(-q.z,0.)+13. for q in p)
           for j,m in enumerate((18./f,10.8/f))for sign in (-1,1)))
    r.filepath=str(D/'Images'/(sys.argv[4]+'-'+nom+'.jpg'));bpy.ops.render.render(write_still=True)
