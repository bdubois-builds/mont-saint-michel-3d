"""Études Cycles des matériaux du master V45. Chargement sélectif, sans modification du fichier."""
from secteur import *
import bpy,sys,math
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
noms=np.load(D/'apres.npz')['noms']
liste=[str(n)for i,n in enumerate(noms)if i<=13 or 14<=i<=27 or i>=44]
with bpy.data.libraries.load(str(Path(sys.argv[1]).resolve()),link=False)as (src,out):
    out.objects=liste
for ob in out.objects:
    if ob:sc.collection.objects.link(ob)
assert len([o for o in sc.objects if o.name.startswith('V45 •')])==13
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
    'Parvis':((50.53,26.77,55.11),(-1,-.507,1.44),19,.39),
    'Facade':((59.71,28.76,64.94),(-1,-.344,-.111),26,.14),
    'Assises':((50.89,25.51,68.44),(-1,-.223,-.272),27,.21),
    'Ronde':((49.51,26.85,77.37),(-.854,-.43,-.68),30,.16),
    'Degre':((40.63,20.507,73.64),(-.228,.412,-1),20,1.67),
    'Liaison':((54.11,31.12,82.38),(-.874,-.615,-.782),29,.21)}
cam.clip_start=.045;cam.clip_end=160
for nom in (sys.argv[4:] or list(vues)):
    pos,vue,l,expo=vues[nom];sc.camera.location=pos;cam.lens=l
    sc.view_settings.exposure=expo;sc.camera.rotation_euler=Vector(vue).to_track_quat('-Z','Y').to_euler()
    r.filepath=str(D/'Images'/('Matiere-'+nom+'.jpg'));bpy.ops.render.render(write_still=True)
