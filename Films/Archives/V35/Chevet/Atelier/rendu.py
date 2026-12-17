"""Production des sphères de contrôle. Exécuter depuis le dossier parent de Terrasses et de Tournage."""
import sys,os,json,math,time,hashlib
from pathlib import Path
import bpy
from mathutils import Vector
R=Path(__file__).resolve().parent
P=json.loads((R/'postes.json').read_text())
def sha(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,val):
    p.write_text(json.dumps(val,ensure_ascii=False,indent=2)+'\n')
def parametres():
    pref=bpy.context.preferences.addons['cycles'].preferences
    for nom in ('OPTIX','CUDA'):
        try:
            pref.compute_device_type=nom
            pref.refresh_devices()
        except Exception:
            continue
        for gpu in pref.devices:gpu.use=gpu.type==nom
        if any(x.use for x in pref.devices):return [nom]+[x.name for x in pref.devices if x.use]
    raise RuntimeError('Aucun GPU disponible')
debut=time.time()
gpu=parametres()
print('GPU',gpu,flush=True)
modele=Path('Terrasses/Scenes/Mont-V33.blend').resolve()
h=sha(modele)
assert h=='0e12faf3af208292320dab32fac4931af06eca8d32498d9baee73b17f9bf2f91'
assert sha('Tournage/Traverse-Tournage.blend')=='56f5fe6c65264c4000b9693725eda16e9725f662e18ddef27b4bb1b3d4112bf5'
bpy.ops.wm.open_mainfile(filepath=str(modele),load_ui=False,use_scripts=False)
s=bpy.context.scene
s.frame_set(398)
s.animation_data_clear()
s.timeline_markers.clear()
files=[im.name for im in bpy.data.images if im.source=='FILE' and not im.packed_file and not Path(bpy.path.abspath(im.filepath,library=im.library)).is_file()]
print('Images',len(bpy.data.images),'absentes',files)
assert not files
s.view_settings.exposure=0.20
s.view_settings.gamma=1.
r=s.render
c=s.cycles
r.engine='CYCLES'
r.use_motion_blur=False
r.film_transparent=False
r.use_sequencer=False
r.use_border=False
r.resolution_percentage=100
r.pixel_aspect_x=r.pixel_aspect_y=1
r.use_persistent_data=True
r.use_simplify=False
r.image_settings.file_format='PNG'
r.image_settings.color_mode='RGB'
r.image_settings.color_depth='8'
r.image_settings.compression=15
r.use_file_extension=True
r.use_stamp=False
c.device='GPU'
c.use_denoising=True
c.denoiser='OPTIX' if gpu[0]=='OPTIX' else 'OPENIMAGEDENOISE'
c.denoising_use_gpu=True
c.use_adaptive_sampling=True
c.adaptive_threshold=0.032
c.max_bounces=8
c.glossy_bounces=4
c.diffuse_bounces=4
c.transparent_max_bounces=16
c.transmission_bounces=8
c.sample_clamp_indirect=8.
c.use_animated_seed=False
c.seed=34
c.use_light_tree=True
s.world.cycles.sampling_method='AUTOMATIC'
v=s.view_layers[0]
v.use_pass_diffuse_color=True
s.use_nodes=True
r.use_compositing=True
tree=s.node_tree
tree.nodes.clear()
rl=tree.nodes.new('CompositorNodeRLayers')
out=tree.nodes.new('CompositorNodeComposite')
tree.links.new(rl.outputs['Image'],out.inputs[0])
al=tree.nodes.new('CompositorNodeOutputFile')
al.format.file_format='OPEN_EXR'
al.format.color_depth='16'
al.format.color_mode='RGB'
al.format.exr_codec='ZIP'
tree.links.new(rl.outputs['DiffCol'],al.inputs[0])
col=bpy.data.collections.new('V35 • Contrôle du chevet à 360°')
s.collection.children.link(col)
def camera(p):
    d=bpy.data.cameras.new(p['id'])
    d.type='PANO'
    d.panorama_type='EQUIRECTANGULAR'
    d.clip_start=.025
    d.clip_end=50000.
    d.dof.use_dof=False
    pos=Vector(p['eye'])
    dx,dy,dz=Vector(p['look'])-pos
    o=bpy.data.objects.new(p['id'],d)
    col.objects.link(o)
    o.location=pos
    o.rotation_euler=(math.pi/2,0,math.atan2(-dx,dy))
    p['pitch']=round(math.degrees(math.atan2(dz,math.hypot(dx,dy))),3)
    p['rotation']=list(o.rotation_euler)
    o['Inclinaison visite']=p['pitch']
    o['Cible']=p['look']
    return o
cams=[camera(p)for p in P]
s.camera=cams[0]
base=Path(os.getenv('SORTIE','out')).resolve()
base.mkdir(exist_ok=True,parents=True)
cfg=dict(blender=bpy.app.version_string,gpu=gpu,scene=s.name,source=h,frame=s.frame_current,images=len(bpy.data.images),absentes=files,projection='EQUIRECTANGULAR',profil=s.view_settings.view_transform,look=s.view_settings.look,exposition=s.view_settings.exposure,monde=s.world.name,soleils={o.name:dict(energie=o.data.energy,rotation=list(o.rotation_euler),couleur=list(o.data.color))for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN' and not o.hide_render},postes=P)
print('PRET',cfg['profil'],cfg['exposition'],time.time()-debut,flush=True)
save(base/'reglages.json',cfg)
bpy.data.libraries.write(str(base/'Cameras.blend'),{col},fake_user=True,compress=True)
def faire(width,spp,folder,ids,light):
    f=base/folder
    f.mkdir(exist_ok=True)
    al.base_path=str(f)
    al.mute=not light
    r.resolution_x=width
    r.resolution_y=width//2
    c.samples=spp
    c.adaptive_min_samples=min(8,spp)
    for i in ids:
        p=P[i-1]
        dest=f/p['id']
        if dest.with_suffix('.json').is_file():continue
        s.camera=cams[i-1]
        r.filepath=str(dest)+'.png'
        al.file_slots[0].path=p['id']+'-'
        t=time.time()
        print('VUE',i,width,spp,s.view_settings.exposure,flush=True)
        bpy.ops.render.render(write_still=True)
        assert s.camera==cams[i-1] and abs(s.view_settings.exposure-.2)<.0001
        stat=dict(id=p['id'],largeur=width,hauteur=width//2,echantillons_max=spp,secondes=round(time.time()-t,2),png=sha(r.filepath))
        if light:stat['exr']=sha(str(dest)+'-0398.exr')
        save(dest.with_suffix('.json'),stat)
        print('FAIT',stat,flush=True)
mode=sys.argv[1]
import sys
sys.path.insert(0,str(R))
from ameliorer import appliquer
from PIL import Image,ImageCms
def rect(nom,pos,but,angle,width,spp,archive=False):
    img=base/'test'
    img.mkdir(exist_ok=True)
    cc=bpy.data.cameras.new(nom)
    cc.type='PERSP';cc.sensor_fit='HORIZONTAL';cc.angle=math.radians(angle)
    cc.clip_start=.025;cc.clip_end=50000.
    cam=bpy.data.objects.new(nom,cc)
    col.objects.link(cam)
    cam.location=pos;cam.rotation_euler=(Vector(but)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    s.camera=cam
    al.mute=True
    r.resolution_x=width;r.resolution_y=width*9//16;c.samples=spp;c.adaptive_min_samples=min(spp,8)
    r.filepath=str(img/(nom+'.png'))
    print('ESSAI',nom,flush=True)
    dep=time.time()
    bpy.ops.render.render(write_still=True)
    assert s.camera==cam and abs(s.view_settings.exposure-.2)<.0001
    info=dict(nom=nom,position=list(pos),cible=list(but),champ=angle,spp=spp,secondes=round(time.time()-dep,2),png=sha(r.filepath))
    save(img/(nom+'.json'),info)
    if archive:
        nomf=Path('Photos')/(nom+'.jpg')
        nomj=Path('Mesures')/(nom+'.json')
        rep=Path('export')
        for d0 in ('Photos','Mesures'):(rep/d0).mkdir(exist_ok=True,parents=True)
        with Image.open(r.filepath) as im:
            im.convert('RGB').save(rep/nomf,quality=96,subsampling=0,optimize=True,icc_profile=ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes())
        save(rep/nomj,info)
        (rep/(nom+'.liste')).write_text(''.join(f'{sha(rep/x)} {(rep/x).stat().st_size} {x}\n'for x in (nomf,nomj)))
    print('FIN ESSAI',nom,info['secondes'],flush=True)
def jour(nom):
    rect(nom,(13.78,3.86,93.93),(20.16,5.81,98.48),73,1920,36,True)
def epreuve(i,angle,pitch):
    p=P[i-1];pos=Vector(p['eye'])
    d=Vector(p['look'])-pos;d.z=0.;d.normalize()
    d.z=math.tan(math.radians(pitch))
    rect(p['id'],pos,pos+d,angle,1376,10)
if mode in ('controle','vitraux'):jour('11-Avant')
bilan=appliquer(s)
save(base/'v35.json',bilan)
if mode=='seuil':
    epreuve(10,98,26)
    jour('12-Apres')
    mode='final'
if mode in ('test','controle','reprise'):
    epreuve(10,98,26)
    epreuve(3,48,0)
    epreuve(6,66,0)
if mode in ('controle','vitraux','apres'):jour('12-Apres')
if mode in ('reprise','controle') and os.getenv('ATTENDRE'):
    for _ in range(240):
        if Path('valide').exists():mode='final';break
        if Path('refaire').exists():break
        time.sleep(1)
if mode=='final':
    faire(int(os.getenv('TAILLE',6144)),int(os.getenv('SPP',48)),'photos',[int(i)for i in sys.argv[2:]] or [10,3,6],True)
print('TERMINE',time.time()-debut,flush=True)
