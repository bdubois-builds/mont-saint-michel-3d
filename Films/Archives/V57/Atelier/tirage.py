"""Comparer les surfaces rendues en Cycles. La dimension donnée est celle du grand côté."""
import bpy,sys
from vues import *
from ciel import installer
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
from profil import visibles
import time
sequence=sys.argv[4]=='Vol'
if sequence:
    k,images=map(int,sys.argv[5:7])
    cles=['Vol%d%d'%(k,i) for i in range(5)]
else:cles=sys.argv[5:]
etat='avant' if sys.argv[4]=='Avant' else 'apres'
if cles==['Ile']:
    # Même façade que le plan d'ouverture, avec du champ pour la flèche et la grève.
    import csv
    vues['Ile']=(1.835,43.7,(-96.,-461.,94.),(0.,-9.,68.))
    cadres=visibles(['Arrivee','Vol00','Vol01','Vol02','Vol03','Vol04'],etat)
    with open(D/'Mesures'/('objets-'+etat+'.csv')) as table:
        cadres.update(d['nom'] for d in csv.DictReader(table) if float(d['zmax'])>115.)
else:
    cadres=visibles(cles,etat)
with bpy.data.libraries.load(str(sys.argv[1]),link=False) as (a,b):
    b.objects=[n for n in a.objects if n in cadres]
for o in b.objects:
    sc.collection.objects.link(o)
sc.frame_set(398);bpy.context.view_layer.update()
print('Contexte',len(sc.objects),'objets',len(bpy.data.materials),'matières',len(bpy.data.images),'images')
for im in bpy.data.images:
    if im.source=='FILE' and not im.packed_file:assert (D/im.filepath).exists(),im.name
r=sc.render;r.engine='CYCLES';r.threads_mode='FIXED';r.threads=4;r.resolution_percentage=100
r.image_settings.file_format='JPEG';r.image_settings.quality=97
r.use_persistent_data=True;sc.cycles.debug_use_spatial_splits=False;sc.cycles.samples=int(sys.argv[3]);sc.cycles.max_bounces=3;sc.cycles.use_denoising=True
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
eclairer=installer(sc)
sc.cycles.use_light_tree=False;sc.world.cycles.sampling_method="AUTOMATIC";sc.world.cycles.sample_map_resolution=256;sc.cycles.diffuse_bounces=1;sc.cycles.use_adaptive_sampling=False;sc.cycles.denoising_prefilter="FAST";sc.cycles.denoising_quality="FAST";r.use_simplify=True;sc.cycles.texture_limit_render="1024" if cles[0] in ('Arrivee','Panorama','Survol','Ile') else '2048'
for m in bpy.data.materials:
    if not m.library:m.cycles.emission_sampling="NONE"
cam=bpy.data.cameras.new('Détail');sc.camera=bpy.data.objects.new('Détail',cam);sc.collection.objects.link(sc.camera)
cam.clip_start=.02;cam.clip_end=25000
if sequence:
    (D/'Rushes').mkdir(exist_ok=True)
    sc.cycles.max_bounces=2
    sc.cycles.texture_limit_render='1024' if k==0 else '2048'
    eclairer(['Arrivee','Couesnon','Orient'][k])
    r.resolution_x=int(sys.argv[2]);r.resolution_y=round(int(sys.argv[2])*9/16)
    if not k and not (D/'Images/Grand-Arrivee.jpg').exists():
        vues['Grand']=voyage(0,.52);reglage(sc.camera,'Grand')
        r.filepath=str(D/'Images/Grand-Arrivee.jpg')
        sc.cycles.samples=5;r.resolution_x=1440;r.resolution_y=810
        bpy.ops.render.render(write_still=True)
        print('Grand format',flush=True)
        sc.cycles.samples=int(sys.argv[3])
        r.resolution_x=int(sys.argv[2]);r.resolution_y=round(int(sys.argv[2])*9/16)
    for j in range(*map(int,sys.argv[7:9])) if len(sys.argv)>7 else range(images):
        fichier=D/'Rushes'/('%d-%03d.jpg'%(k,j))
        if fichier.exists():continue
        vues['Vol']=voyage(k,j/(images-1))
        reglage(sc.camera,'Vol')
        r.filepath=str(fichier);t=time.monotonic()
        bpy.ops.render.render(write_still=True)
        print('PLAN',k,j,round(time.monotonic()-t,2),flush=True)
    sys.exit(0)
for nom in cles:
    cadre=nom
    eclairer(cadre)
    rapport=reglage(sc.camera,cadre)
    r.resolution_y=round(int(sys.argv[2])/max(1.,rapport));r.resolution_x=round(int(sys.argv[2])*min(1.,rapport))
    r.filepath=str(D/'Images'/(sys.argv[4]+'-'+nom+'.jpg'));bpy.ops.render.render(write_still=True)
    print('CADRE',nom,flush=True)

