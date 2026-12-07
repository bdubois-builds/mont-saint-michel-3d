import sys,os,time,bpy as b
from pathlib import Path
sys.path.insert(0,'.')
import sequence, fond
s=b.context.scene
cam=s.objects["Traversée • plan-séquence"]
s.camera=cam
if s.frame_end<1400:
 fond.degager(s)
 sequence.construire(s)
p=b.context.preferences.addons['cycles'].preferences
p.compute_device_type="OPTIX";p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
assert any(d.use for d in p.devices)
s.cycles.device='GPU';s.cycles.denoising_use_gpu=True
s.render.use_persistent_data=True
s.cycles.denoiser="OPTIX"
s.cycles.use_adaptive_sampling=False
for c in list(s.collection.children):
 if not c.name.startswith(('Abbaye','Église','Abbatiale','Pavage • galeries','Baie et','Littoral','Portails','Le Grand Degré','Grand Degré','L’ascension')):
  s.collection.children.unlink(c)
for ob in list(s.objects):
 if ob.name.startswith("Châtelet • pavoisement"):b.data.objects.remove(ob,do_unlink=True)
# Enlever les mouvements de vent, de marée, de matière qui ne sont pas liés à la caméra.
for ob in list(s.objects):
 if ob!=cam:ob.animation_data_clear()
for m in list(b.data.materials):
 if m.node_tree and m.node_tree.animation_data:m.node_tree.animation_data_clear()
s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2
s.cycles.transparent_max_bounces=9
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95
first,last,step,pix,ss,folder=sys.argv[sys.argv.index('--')+1:]
s.frame_start=int(first);s.frame_end=int(last);s.frame_step=int(step)
s.render.resolution_x=int(pix);s.render.resolution_y=round(int(pix)*9/16);s.render.resolution_percentage=100
s.cycles.samples=int(ss)
Path(folder).mkdir(exist_ok=True)
s.render.filepath=str(Path(folder).resolve())+"/"
s.render.use_overwrite=False
if Path("reglage.py").exists():exec(Path("reglage.py").read_text())
b.ops.render.render(animation=True)
