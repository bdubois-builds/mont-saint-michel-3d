"""Comparer les surfaces rendues en Cycles. La dimension donnée est celle du grand côté."""
import bpy,sys
from vues import *
from ciel import installer
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
with bpy.data.libraries.load(str(sys.argv[1]),link=False) as (a,b):
    b.objects=[n for n in a.objects if n in cadres or n.startswith('V56 •')]
for o in b.objects:
    sc.collection.objects.link(o)
sc.frame_set(398);bpy.context.view_layer.update()
print('Contexte',len(sc.objects),'objets',len(bpy.data.materials),'matières',len(bpy.data.images),'images')
for im in bpy.data.images:
    if im.source=='FILE' and not im.packed_file:assert (D/im.filepath).exists(),im.name
if sys.argv[4].startswith("Essai"):
    from ensemble import construire
    from secteur import zone
    construire(sc);bpy.context.view_layer.update();zone(sc,"prototype")
r=sc.render;r.engine='CYCLES';r.threads_mode='FIXED';r.threads=4;r.resolution_percentage=100
r.image_settings.file_format='JPEG';r.image_settings.quality=97
r.use_persistent_data=True;sc.cycles.debug_use_spatial_splits=False;sc.cycles.samples=int(sys.argv[3]);sc.cycles.max_bounces=3;sc.cycles.use_denoising=True
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
eclairer=installer(sc)
sc.cycles.use_light_tree=False;sc.world.cycles.sampling_method="AUTOMATIC";sc.world.cycles.sample_map_resolution=256;sc.cycles.diffuse_bounces=1;sc.cycles.use_adaptive_sampling=False;sc.cycles.denoising_prefilter="FAST";sc.cycles.denoising_quality="FAST";r.use_simplify=True;sc.cycles.texture_limit_render="2048"
for m in bpy.data.materials:
    if not m.library:m.cycles.emission_sampling="NONE"
cam=bpy.data.cameras.new('Détail');sc.camera=bpy.data.objects.new('Détail',cam);sc.collection.objects.link(sc.camera)
cam.clip_start=.02;cam.clip_end=25000
if sys.argv[4]=='Accord':
    from accord import appliquer
    assert appliquer(0)==appliquer(1)
    print('Neuf matériaux de l’essai, aucune écriture dans le modèle')
for nom in sys.argv[5:]or list(vues):
    cadre=nom
    if sys.argv[4]=='Analyse':
        from diagnostic import configurer
        configurer(sc,nom)
        cadre='Logis'
    eclairer(cadre)
    rapport=reglage(sc.camera,cadre)
    r.resolution_y=round(int(sys.argv[2])/max(1.,rapport));r.resolution_x=round(int(sys.argv[2])*min(1.,rapport))
    r.filepath=str(D/'Images'/(sys.argv[4]+'-'+nom+'.jpg'));bpy.ops.render.render(write_still=True)
    print('CADRE',nom,flush=True)

