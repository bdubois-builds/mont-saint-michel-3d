"""Études Cycles des matériaux du master V44. Chargement sélectif, sans modification du fichier."""
from secteur import *
import bpy,sys,math
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
noms=np.load(D/'apres.npz')['noms']
liste=[str(n)for i,n in enumerate(noms)if i<=10 or 14<=i<=27 or i>=44]
with bpy.data.libraries.load(str(Path(sys.argv[1]).resolve()),link=False)as (src,out):
    out.objects=liste
for ob in out.objects:
    if ob:sc.collection.objects.link(ob)
assert len([o for o in sc.objects if o.name.startswith('V44 •')])==12
print('Extrait',len(sc.objects),'objets',len(bpy.data.materials),'matières',len(bpy.data.images),'images')
for im in bpy.data.images:
    if im.source=='FILE' and im.packed_file is None and not Path(bpy.path.abspath(im.filepath,library=im.library)).exists(): print('Image absente',im.name)
sc.frame_set(398)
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
vues={
    'Seuil':((48.084,21.10,55.515),(-.035,-1,-1.04),22,.88),
    'Tourelles':((51.61,32.12,74.57),(-.294,-1,-.204),36,.24),
    'Cordon':((52.53,26.29,70.22),(-.586,-1,.041),32,.20),
    'Cour':((48.64,33.01,54.16),(-.066,-1,.82),22,.55),
    'Terrasse':((49.27,26.84,80.09),(-.193,-1,-.914),31,.28),
    'Sommet':((47.224,27.92,73.52),(.038,-1,-.233),30,.25)}
cam.clip_start=.045;cam.clip_end=160
for nom in (sys.argv[4:] or ['Tourelles','Terrasse','Cour','Seuil']):
    pos,vue,l,expo=vues[nom];sc.camera.location=pos;cam.lens=l
    sc.view_settings.exposure=expo;sc.camera.rotation_euler=Vector(vue).to_track_quat('-Z','Y').to_euler()
    r.filepath=str(D/'Images'/('Matiere-'+nom+'.jpg'));bpy.ops.render.render(write_still=True)
