"""Render a continuous, keyed Blender camera shot in Cycles, preserving the project."""
from pathlib import Path
import argparse,importlib,sys,math,time
import bpy as b
from mathutils import Quaternion
ROOT=Path.cwd()
sys.path[:0]=[str(ROOT/'production'),str(ROOT/'scripts'),str(ROOT/'Construction')]
p=argparse.ArgumentParser()
p.add_argument('film',choices=('lent','drone'))
p.add_argument('shot',type=int)
p.add_argument('first',type=int)
p.add_argument('last',type=int)
p.add_argument('width',type=int)
p.add_argument('samples',type=int)
p.add_argument('folder',type=Path)
p.add_argument('--reperage',action='store_true')
p.add_argument('--linear',action='store_true')
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
mod=importlib.import_module(a.film)
durations=(10,13,13,14,15,19) if a.film=='lent' else (14,6,9,8,7,9,7)
s=b.context.scene
s.render.engine='CYCLES'
pref=b.context.preferences.addons['cycles'].preferences
pref.compute_device_type='OPTIX';pref.refresh_devices()
for d in pref.devices:d.use=d.type=='OPTIX'
assert any(d.use for d in pref.devices)
print('GPU cinéma',[(d.name,d.type) for d in pref.devices if d.use],flush=True)
# Lock the original scene at its reference tide, independently of the time chosen for each cut.
s.frame_set(398)
for ob in s.objects:
    if ob.animation_data and ob!=s.camera:ob.animation_data_clear()
wave_materials={m for ob in s.objects if ob.name.startswith("Pleine mer") for m in getattr(ob.data,"materials",[]) if m}
for mat in b.data.materials:
    if mat not in wave_materials and mat.node_tree and mat.node_tree.animation_data:mat.node_tree.animation_data_clear()
s.animation_data_clear()
cam=s.camera;cam.animation_data_clear();cam.data.animation_data_clear()
# Geometry behind masonry makes no contribution to these views. Keep the exterior
# shell, the atmosphere and the light sources for secondary illumination.
if not a.reperage:
    is_church=(a.film=='lent' and a.shot in (4,5)) or (a.film=='drone' and a.shot in (6,7))
    is_crypt=a.film=='lent' and a.shot==6
    is_stair=a.film=='lent' and a.shot==3
    is_town=(a.film=='lent' and a.shot==2) or (a.film=='drone' and a.shot in (3,4,5))
    if cam.name not in s.collection.objects:s.collection.objects.link(cam)
    for c in list(s.collection.children):
        if is_church or is_crypt or is_stair:
            keep=('Abbaye','Église','Abbatiale','Pavage • galeries','Baie et','Littoral','Portails','Le Grand Degré','Grand Degré','L’ascension','Salles basses' if is_crypt else 'Regards')
            if not c.name.startswith(keep):s.collection.children.unlink(c)
        elif is_town and c.name.startswith(('Salles basses','Cloître et réfectoire','Église haute')):
            s.collection.children.unlink(c)
        elif not is_town and c.name.startswith('Salles basses'):
            s.collection.children.unlink(c)
    for ob in s.objects:
        if ob.type=='MESH':
            if hasattr(ob.cycles,"use_deform_motion"):ob.cycles.use_deform_motion=False
            if hasattr(ob.cycles,"use_motion_blur"):ob.cycles.use_motion_blur=False

s.render.use_persistent_data=True
s.render.film_transparent=False
s.cycles.device='GPU';s.cycles.use_denoising=True
s.cycles.denoiser='OPTIX';s.cycles.denoising_use_gpu=True
s.cycles.samples=a.samples
s.cycles.use_adaptive_sampling=True
s.cycles.adaptive_min_samples=min(8,a.samples)
s.cycles.adaptive_threshold=.04
s.cycles.max_bounces=6;s.cycles.diffuse_bounces=3;s.cycles.glossy_bounces=3
s.cycles.transparent_max_bounces=10;s.cycles.transmission_bounces=6
s.cycles.sample_clamp_indirect=7
s.cycles.use_animated_seed=False
s.render.resolution_x=a.width;s.render.resolution_y=round(a.width*9/16)
s.render.resolution_percentage=100
s.render.fps=24;s.render.fps_base=1
s.render.use_motion_blur=not a.reperage
s.render.motion_blur_shutter=.34 if a.film=='drone' else .42
s.render.use_stamp=False
s.render.image_settings.file_format='JPEG' if a.reperage else 'PNG'
s.render.image_settings.color_mode='RGB'
if a.reperage:s.render.image_settings.quality=92
else:s.render.image_settings.color_depth='16';s.render.image_settings.compression=12
a.folder.mkdir(exist_ok=True,parents=True)
if a.linear:
    s.use_nodes=True
    tree=s.node_tree;result=next(n for n in tree.nodes if n.type=='COMPOSITE')
    assert result.inputs['Image'].is_linked
    frames=tree.nodes.new('CompositorNodeOutputFile');frames.base_path=str(a.folder.resolve()/'linear')
    frames.format.file_format='OPEN_EXR';frames.format.color_mode='RGB';frames.format.color_depth='16'
    frames.format.exr_codec='DWAA';frames.file_slots[0].path='image_'
    tree.links.new(result.inputs['Image'].links[0].from_socket,frames.inputs[0])
if a.reperage:
    for shot in range(1,len(durations)+1) if a.shot==0 else [a.shot]:
        mod.prepare(s,shot)
        for k,t in enumerate((.015,.5,.985)):
            mod.configure(s,shot,t)
            s.render.filepath=str(a.folder.resolve()/f'{a.film}-{shot}-{k}.jpg')
            b.ops.render.render(write_still=True)
            print('PRET',s.render.filepath,flush=True)
else:
    mod.prepare(s,a.shot)
    cam=s.camera
    count=durations[a.shot-1]*24
    assert 1<=a.first<=a.last<=count
    previous=None
    for frame in range(max(0,a.first-1),min(count+1,a.last+1)+1):
        cam.rotation_mode="XYZ"
        mod.configure(s,a.shot,max(0.,min(1.,(frame-1)/(count-1))))
        if cam.rotation_mode=='QUATERNION':quat=cam.rotation_quaternion.copy()
        else:quat=cam.rotation_euler.to_quaternion()
        if previous:quat.make_compatible(previous)
        previous=quat.copy()
        cam.rotation_mode='QUATERNION';cam.rotation_quaternion=quat
        for prop in ('location','rotation_quaternion'):cam.keyframe_insert(data_path=prop,frame=frame)
        for prop in ('lens','shift_x','shift_y'):cam.data.keyframe_insert(data_path=prop,frame=frame)
        s.keyframe_insert(data_path='view_settings.exposure',frame=frame)
    s.frame_start=a.first;s.frame_end=a.last;s.frame_step=1
    s.render.filepath=str(a.folder.resolve()/'image_')
    s.frame_set(a.first)
    b.ops.render.render(animation=True)
    print('PLAN CALCULÉ',a.film,a.shot,a.first,a.last,flush=True)
