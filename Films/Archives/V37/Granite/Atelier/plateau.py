"""V37. Travellings de contrôle avec le ciel et le soleil de la série 360°."""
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
modele=Path('Travelling/Scenes/Mont-V36.blend').resolve()
h=sha(modele)
assert h=='d46d737ff29713af81c45d334b8dc07daba62d0e3f7380b19e3057e7fd5b5183'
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

# Le tournage V36 reste intact sur disque. Seule la caméra est animée en mémoire.
assert 'Chevet • accords V36' in s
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

scene=s
r.resolution_x=3840
r.resolution_y=2160
r.fps=24
r.fps_base=1.
s.use_nodes=False
r.use_compositing=False
c.adaptive_threshold=.038
c.adaptive_min_samples=8
c.samples=int(os.getenv("SPP",24))
