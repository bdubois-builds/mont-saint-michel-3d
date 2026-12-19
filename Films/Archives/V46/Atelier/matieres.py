"""Études Cycles des matériaux du master V46. Chargement sélectif, sans modification du fichier."""
from secteur import *
import bpy,sys,math
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
noms=np.load(D/'apres.npz')['noms']
liste=[str(n)for i,n in enumerate(noms)if i<=15 or n.startswith(('V42 •','V43 •','V44 •','V45 •','V46 •'))]
with bpy.data.libraries.load(str(Path(sys.argv[1]).resolve()),link=False)as (src,out):
    out.objects=liste
for ob in out.objects:
    if ob:sc.collection.objects.link(ob)
assert len([o for o in sc.objects if o.name.startswith('V45 •')])==13
assert len([o for o in sc.objects if o.name.startswith('V46 •')])==22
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
    'Jardin':((36.833,16.872,83.58),(-.97,-.19,-2.82),28,.52),
    'Margelle':((27.995,17.487,74.841),(1.096,-.332,-.009),22,.95),
    'Palier':((40.79,22.51,72.1),(-.869,.347,-1.058),19,1.57),
    'Degre':((40.63,20.507,73.64),(-.228,.412,-1),20,1.67),
    'Liaison':((54.11,31.12,82.38),(-.874,-.615,-.782),29,.21)}
# Pour la vue du puits, dégradé du ciel de fond réservé aux rayons
# caméra. Les deux vues de comparaison gardent le monde neutre V45.
if sys.argv[4:]==['Margelle']:
    g=sc.world.node_tree
    def node(t):return g.nodes.new('ShaderNode'+t)
    env=node('TexCoord');z=node('SeparateXYZ');g.links.new(env.outputs['Normal'],z.inputs[0])
    f=node('Math');f.operation='MULTIPLY';f.inputs[1].default_value=-2.231
    g.links.new(z.outputs['Z'],f.inputs[0])
    tone=node('ValToRGB');tone.color_ramp.elements[0].color=(.689,.823,.924,1)
    tone.color_ramp.elements[1].color=(.079,.299,.79,1)
    g.links.new(f.outputs[0],tone.inputs[0])
    ciel=node('Background');ciel.inputs[1].default_value=1.232;g.links.new(tone.outputs[0],ciel.inputs[0])
    ray=node('LightPath');mix=node('MixShader');g.links.new(ray.outputs[0],mix.inputs[0]);g.links.new(sky.outputs[0],mix.inputs[1]);g.links.new(ciel.outputs[0],mix.inputs[2])
    g.links.new(mix.outputs[0],g.nodes.get('World Output').inputs['Surface'])
cam.clip_start=.045;cam.clip_end=160
for nom in (sys.argv[4:] or list(vues)):
    r.resolution_y=round(r.resolution_x*(1.245 if nom=='Margelle' else .6))
    sky.inputs[0].default_value=(.415,.669,1.0,1) if nom=='Margelle' else (.76,.858,1,1)
    light.angle=.137 if nom=='Margelle' else .078
    pos,vue,l,expo=vues[nom];sc.camera.location=pos;cam.lens=l
    sc.view_settings.exposure=expo;sc.camera.rotation_euler=Vector(vue).to_track_quat('-Z','Y').to_euler()
    r.filepath=str(D/'Images'/('Matiere-'+nom+'.jpg'));bpy.ops.render.render(write_still=True)
