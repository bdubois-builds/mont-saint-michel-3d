"""V36. Travellings de contrôle avec le ciel et le soleil de la série 360°."""
import sys,os,json,math,time,hashlib
from pathlib import Path
import bpy
from mathutils import Vector
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R))
from prises import *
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
modele=Path('Chevet/Scenes/Mont-V35.blend').resolve()
h=sha(modele)
assert h=='1fb766df3c8e879175fed0bb48ae7c3cc441b162ae475d83f55c0b19c29ca7ab'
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
c.use_light_tree=os.getenv('ARBRE','1')=='1'
s.world.cycles.sampling_method='AUTOMATIC'

# Le tournage V35 reste intact sur disque. Seule la caméra est animée en mémoire.
assert 'Chevet • contrôle V35' in s
for ob in s.objects:
    if ob.animation_data and not ob.library:ob.animation_data_clear()
for m in bpy.data.materials:
    if m.node_tree and m.node_tree.animation_data and not m.library:m.node_tree.animation_data_clear()
for d0 in [s.world,s.world.node_tree,*bpy.data.lights]:
    if d0 and not d0.library and d0.animation_data:d0.animation_data_clear()
# La bibliothèque V19 anime le shader d'eau. Le figer à la même marée évite
# de reconstruire l'accélérateur et l'arbre de lumières à chaque image.
for eau in s.objects:
    if not eau.name.startswith('Pleine mer') or eau.type!='MESH':continue
    eau.data=eau.data.copy()
    for j,m in enumerate(eau.data.materials):
        if m and m.node_tree and m.node_tree.animation_data:
            clone=m.copy()
            clone.node_tree.animation_data_clear()
            eau.data.materials[j]=clone
            print("Eau",j,clone.name)
from accords import appliquer
bilan={} if os.getenv('TEMOIN')=='V35' else appliquer(s)
mode=sys.argv[1]
pilote=mode=='essai'
dossier=Path(os.getenv('DEST',mode)).resolve()
dossier.mkdir(exist_ok=True,parents=True)
ss=int(os.getenv('TAILLE',928 if pilote else 1536))
r.resolution_x=ss
r.resolution_y=ss*9//16
r.fps=fps;r.fps_base=1.
r.image_settings.compression=8
r.filepath=str(dossier/'image_')
c.samples=int(os.getenv('SPP',6 if pilote else 20))
c.adaptive_min_samples=min(c.samples,8)
c.adaptive_threshold=.033
v=s.view_layers[0]
s.use_nodes=False
r.use_compositing=False
if os.getenv('DIFFUS','1')=='1':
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
    al.format.color_depth='16';al.format.color_mode='RGB';al.format.exr_codec='ZIP'
    al.base_path=str(dossier);al.file_slots[0].path='matiere_'
    tree.links.new(rl.outputs['DiffCol'],al.inputs[0])
d=bpy.data.cameras.new('V36 • inspection du chevet')
d.type='PERSP';d.sensor_fit='HORIZONTAL';d.clip_start=.04;d.clip_end=50000.;d.dof.use_dof=False
cam=bpy.data.objects.new(d.name,d)
col=bpy.data.collections.new('V36 • travellings');s.collection.children.link(col)
col.objects.link(cam)
s.camera=cam;cam.rotation_mode='QUATERNION'
pas=3 if pilote else int(os.getenv('LONGUEUR',longueur))
poses=[cadre(j,pas)for j in range(1,pas*4+1)]
prev=None
for q in poses:
    i=q['image']
    cam.location=q['oeil']
    rot=(Vector(q['cible'])-cam.location).to_track_quat('-Z','Y')
    if prev:rot.make_compatible(prev)
    prev=rot.copy()
    cam.rotation_quaternion=rot
    d.angle=radians(q['champ'])
    cam.keyframe_insert(data_path='location',frame=i)
    cam.keyframe_insert(data_path='rotation_quaternion',frame=i)
    d.keyframe_insert(data_path='lens',frame=i)
    if i%pas==1:s.timeline_markers.new(titres[q['plan']-1],frame=i)
for ob in (cam,d):
    for f in ob.animation_data.action.fcurves:
        for pt in f.keyframe_points:pt.interpolation='LINEAR'
s.frame_start=int(os.getenv('PREMIERE',1));s.frame_end=int(os.getenv('DERNIERE',len(poses)));s.frame_step=int(os.getenv('PAS','1'))
s.frame_set(s.frame_start)
bpy.data.libraries.write(str(dossier/'Travellings.blend'),{col},fake_user=True,compress=True)
conf=dict(master=h,moteur=bpy.app.version_string,gpu=gpu,images=len(bpy.data.images),absentes=files,reference=398,profil=s.view_settings.view_transform,look=s.view_settings.look,exposition=s.view_settings.exposure,gamma=s.view_settings.gamma,monde=s.world.name,soleils={o.name:dict(energie=o.data.energy,rotation=list(o.rotation_euler),couleur=list(o.data.color))for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN' and not o.hide_render},resolution=[r.resolution_x,r.resolution_y],echantillons=c.samples,arbre=c.use_light_tree,plage=[s.frame_start,s.frame_end],pas=pas,fps=fps,poses=poses)
save(dossier/'reglages.json',conf)
save(dossier/'reprises.json',bilan)
chronos=[];echantillons={}
def mouvement(scene,dg):
    if dg and dg.mode=='RENDER':
        q=scene.camera.evaluated_get(dg)
        echantillons[scene.frame_current]=[round(q.data.angle*180/pi,5),[round(x,6)for x in q.location]]
bpy.app.handlers.frame_change_post.append(mouvement)
def note(scene,*etc):
    i=scene.frame_current
    p=poses[i-1]
    dur=time.time()-debut
    info=[i,round(dur,3),round(scene.view_settings.exposure,5),*echantillons.get(i,[None,None])]
    chronos.append(info)
    save(dossier/'temps.json',chronos)
    print('ECRIT',*info[:4],flush=True)
bpy.app.handlers.render_write.append(note)
print('DEBUT',r.resolution_x,c.samples,s.frame_start,s.frame_end,'t',time.time()-debut,flush=True)
assert 'FINISHED' in bpy.ops.render.render(animation=True)
print('TERMINE',time.time()-debut,flush=True)

