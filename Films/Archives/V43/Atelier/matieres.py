"""Études Cycles des matériaux du master V43. Chargement sélectif, sans modification du fichier."""
from secteur import *
import bpy,sys,math
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
noms=np.load(D/'apres.npz')['noms']
ids=[0,1,2,3,5,6,7,8,11,19,21,22,30,31,32,33,34,74,75,76,77,78,79,80,81,82,92,93]
liste=[str(noms[i])for i in ids]+[str(n)for n in noms if n.startswith('V43 •')]
with bpy.data.libraries.load(str(Path(sys.argv[1]).resolve()),link=False)as (src,out):
    out.objects=liste
for ob in out.objects:
    if ob:sc.collection.objects.link(ob)
assert len([o for o in sc.objects if o.name.startswith('V43 •')])==10
print('Extrait',len(sc.objects),'objets',len(bpy.data.materials),'matières',len(bpy.data.images),'images')
for im in bpy.data.images:
    if im.source=='FILE' and im.packed_file is None and not Path(bpy.path.abspath(im.filepath,library=im.library)).exists(): print('Image absente',im.name)
r=sc.render;r.engine='CYCLES';r.threads_mode='FIXED';r.threads=4
r.resolution_x=int(sys.argv[2]);r.resolution_y=round(r.resolution_x*.6);r.resolution_percentage=100
r.image_settings.file_format='JPEG';r.image_settings.quality=97
sc.cycles.samples=int(sys.argv[3]);sc.cycles.max_bounces=4;sc.cycles.use_denoising=True
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.world=bpy.data.worlds.new('Ciel de contrôle');sc.world.use_nodes=True
sky=sc.world.node_tree.nodes['Background'];sky.inputs[0].default_value=(.69,.815,1,1)
sky.inputs[1].default_value=1.16
light=bpy.data.lights.new('Matin','SUN');light.energy=5;light.angle=.078;light.color=(1,.851,.674)
ob=bpy.data.objects.new('Matin',light);sc.collection.objects.link(ob)
ob.rotation_euler=Vector((-.9,.41,-.81)).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.cameras.new('Détail');sc.camera=bpy.data.objects.new('Détail',cam);sc.collection.objects.link(sc.camera)
vues={'Cour':((48.33,22.58,53.42),(.063,1,.084),19.7,.76),
      'Degre':((49.79,25.15,53.57),(-.70,1,.19),25.5,.57),
      'Porte':((49.64,40.90,50.20),(-.105,-1,.37),16.7,.87),
      'Rive':((65.71,35.88,59.42),(-1,-.50,-.35),30.1,.24)}
cam.clip_start=.045;cam.clip_end=160
for nom in (sys.argv[4:] or ['Degre','Cour','Porte']):
    pos,vue,l,expo=vues[nom];sc.camera.location=pos;cam.lens=l
    sc.view_settings.exposure=expo;sc.camera.rotation_euler=Vector(vue).to_track_quat('-Z','Y').to_euler()
    r.filepath=str(D/'Images'/('Matiere-'+nom+'.jpg'));bpy.ops.render.render(write_still=True)
