"""Comparer les deux couvertures sur un extrait identique du master V39."""
import sys, math, json, hashlib
from pathlib import Path
import bpy
from mathutils import Vector
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'Atelier'))
argv = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
master = Path(argv[0]).resolve()
width, spp = map(int,argv[1:3])
sorties = argv[3:] or ['Terrasse','Galerie','Modele']
with master.open('rb') as f:
    sha = hashlib.file_digest(f,'sha256').hexdigest()
assert sha == '8790991f39f391c8f132d29b0c880e7d8e1a3e20fc8444438c8b7f90b2507144', sha
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
prefixes=('Chevet • ','Élévation ','Arcs-boutants • ','Clair-étage • ','Pinacle • ','Zinc • ',
          'Escalier de dentelle','Rond-point • meneaux','Couverture • chœur et abside','Chœur • appareil',
          'Voûtains de l’abside','Soleil • sud-est de la terrasse','Réverbération • nord')
with bpy.data.libraries.load(str(master),link=False) as (lib,data):
    data.objects=[n for n in lib.objects if n.startswith(prefixes) or ' • chapelles du déambulatoire' in n]
    data.worlds=['Éclaircie • 48° || ciel Poly Haven']
s.world=data.worlds[0]
for o in data.objects:
    s.collection.objects.link(o)
s.frame_set(398)
bpy.context.view_layer.update()
missing=[im.name for im in bpy.data.images if im.source=='FILE' and not im.packed_file and not Path(bpy.path.abspath(im.filepath,library=im.library)).is_file()]
print('Fichiers manquants',missing,'Objets',len(data.objects),'Faces',sum(len(o.data.polygons) for o in data.objects if o.type=='MESH'),flush=True)
assert not missing
suns={o.name:round(o.data.energy,4) for o in data.objects if o.type=='LIGHT' and not o.hide_render}
assert suns=={'Réverbération • nord':.46,'Soleil • sud-est de la terrasse':3.35},suns
r=s.render
r.engine='CYCLES'
r.use_motion_blur=r.use_sequencer=r.use_compositing=s.use_nodes=False
r.resolution_percentage=100
r.resolution_x=width
r.resolution_y=round(width*9/16)
r.image_settings.file_format='JPEG'
r.image_settings.quality=95
r.image_settings.color_mode='RGB'
r.film_transparent=False
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=.2
c=s.cycles
c.device='CPU'
c.samples=spp
c.use_denoising=True
c.denoiser='OPENIMAGEDENOISE'
c.denoising_use_gpu=False
c.use_adaptive_sampling=False
c.max_bounces=4
c.glossy_bounces=2
c.diffuse_bounces=2
c.transparent_max_bounces=16
c.transmission_bounces=4
c.sample_clamp_indirect=8.
c.use_animated_seed=False
c.seed=34
opt=bpy.data.cameras.new('Terrasse du chevet')
opt.clip_start=.04
opt.clip_end=50000.
opt.dof.use_dof=False
cam=bpy.data.objects.new(opt.name,opt)
s.collection.objects.link(cam)
s.camera=cam
cam.rotation_mode='QUATERNION'
cam.location=(33.130001068115234,-22.260000228881836,105.55000305175781)
target=(22.96,-2.42,92.38)
cam.rotation_quaternion=(Vector(target)-cam.location).to_track_quat('-Z','Y')
opt.sensor_fit='HORIZONTAL'
opt.angle_x=math.radians(21.4)
from terrasse import appliquer,basculer,NOM
etude=appliquer(s)
print('Contrôles',etude,flush=True)
gal=cam.copy()
gal.data=opt.copy()
gal.name=gal.data.name='Galerie • R05 à R08'
s.collection.objects.link(gal)
u=Vector((math.cos(math.radians(15.94)),math.sin(math.radians(15.94)),0))
gal.location=Vector((14.954,4.337,92.05))+u*8.48+Vector((-.11,.4,0))
gal.rotation_quaternion=(u+Vector((0,0,.093))).to_track_quat('-Z','Y')
gal.data.angle_x=math.radians(58.6)
ratio={'Terrasse':(cam,9/16),'Galerie':(gal,.8)}
for key,(app,aspect) in ratio.items():
    if key not in sorties:continue
    s.camera=app
    r.resolution_y=round(width*aspect)
    for v in ('V39','Etude'):
        basculer(s,v=='Etude')
        bpy.context.view_layer.update()
        rep=ROOT/'Images'
        rep.mkdir(exist_ok=True)
        out=rep/f'{key}-{v}.jpg'
        r.filepath=str(out)
        assert 'FINISHED' in bpy.ops.render.render(write_still=True)
        mesures=dict(master=sha,blender=bpy.app.version_string,extrait=len(data.objects),
                     vue=key,soleils=suns,monde=s.world.name,profil=s.view_settings.look,exposition=.2,
                     position=list(app.location),rotation=list(app.rotation_quaternion),
                     angle=math.degrees(app.data.angle_x),echantillons=spp,
                     taille=[r.resolution_x,r.resolution_y],variante=etude if v=='Etude' else None,
                     photo=hashlib.sha256(out.read_bytes()).hexdigest())
        out.with_suffix('.json').write_text(json.dumps(mesures,ensure_ascii=False,indent=2)+'\n')
        print('Terminé',out,flush=True)
if 'Modele' in sorties:
    basculer(s,True)
    bpy.context.view_layer.update()
    bpy.ops.object.make_local(type='ALL')
    col=s.collection.children[NOM]
    # Les deux états ne partagent que ce qui ne change pas.
    sources=[s.objects[n] for n in col['sources']]
    for o in sources:
        o.hide_render=o.hide_viewport=False
    temoin=s.copy()
    temoin.collection.children.unlink(temoin.collection.children[NOM])
    for o in sources:s.collection.objects.unlink(o)
    for i,scene in enumerate((s,temoin,s.copy(),temoin.copy())):
        vue='Galerie' if i<2 else 'Terrasse'
        etat='V39' if i%2 else 'Étude'
        scene.use_fake_user=True
        scene.name=f'{i+1}   {vue}   /   {etat}'
        scene.camera=ratio[vue][0]
        scene.render.resolution_y=round(width*ratio[vue][1])
        scene.render.filepath=f'//Sortie/{vue}-{etat}-'
        scene.cycles.samples=max(24,spp)
        scene['Source']='Mont-Saint-Michel 3D • Extrait V39 / étude de la couverture et de trois pans du garde-corps'
        scene['Master SHA256']=sha
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            a=area.spaces.active
            a.overlay.show_overlays=False
            a.region_3d.view_perspective='CAMERA'
            a.region_3d.view_camera_zoom=10
            a.clip_end=2000
    for nom in ['DROITS.md','Droits/Credits-V19.md','Droits/Credits-modele.md','Droits/Licences-modele.md']:
        bpy.data.texts.new(Path(nom).name).write((ROOT/nom).read_text())
    bpy.data.texts.new('À lire').write(
        "Mont-Saint-Michel — La Traversée · Étude du chevet, sur extrait V39.\n"
        "Choisir une scène en haut à droite. 1 et 2 montrent les pinacles. 3 et 4 regardent la couverture.\n"
        "Les scènes impaires montrent l’essai, les paires la V39. F12 pour recalculer la vue.\n"
        "Couverture et tracé des ajours interprétés. Aucun changement de hauteur des pinacles.\n"
        "Sources et conditions de réutilisation dans le carnet et les textes joints.\n")
    bpy.data.orphans_purge(do_recursive=True)
    print('Liens',[(x.name,x.users)for x in bpy.data.libraries],flush=True)
    assert all(im.packed_file for im in bpy.data.images if im.source=='FILE')
    dest=ROOT/'Modele'/'Terrasse-Chevet.blend'
    dest.parent.mkdir(exist_ok=True)
    assert not dest.exists()
    assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,check_existing=True)
