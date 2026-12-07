"""Vues pour la projection sphérique. Axe horizontal. Angles d'affichage en degrés."""
import sys,math,time,json,bpy as b
from pathlib import Path
sys.path.insert(0,'.')
import prises
s=b.context.scene
if s.animation_data:s.animation_data_clear()
cam=s.objects['Traversée • plan-séquence'];cam.animation_data_clear();cam.data.animation_data_clear()
s.render.engine='CYCLES'
p=b.context.preferences.addons['cycles'].preferences
p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
assert any(d.use for d in p.devices)
s.cycles.device='GPU';s.cycles.denoising_use_gpu=True
s.cycles.samples=44;s.cycles.adaptive_threshold=.015;s.cycles.adaptive_min_samples=14
s.render.use_persistent_data=True;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95
s.render.resolution_percentage=100
import os
test=os.getenv("PREVIEW")
if not s.get('Accords'):
 import accords
 accords.joindre(s)
if test:s.cycles.samples=4
folder=Path('astres' if test else 'Panoramas')
folder.mkdir(exist_ok=True)
for ix in sys.argv[sys.argv.index('--')+1:]:
 name=['Gardes','Passerelle','Maquettes','Franchir','Descente','F01','F05','F08'][int(ix)-1]
 prises.cadrer(s,name)
 src=s.camera
 b.context.view_layer.update()
 mat=src.matrix_world
 a=mat.to_euler()
 c=b.data.cameras.new("Panorama • "+name)
 o=b.data.objects.new("Regard • "+name,c)
 s.collection.objects.link(o);o.location=mat.translation
 o.rotation_euler=(math.pi/2,0,a.z)
 c.clip_start=.025;c.clip_end=70000
 c.type='PANO';c.panorama_type='EQUIRECTANGULAR'
 s.camera=o
 s.render.resolution_x=1200 if test else 6000;s.render.resolution_y=s.render.resolution_x//2
 key="%02d"%int(ix)
 meta=dict(azimut=(-math.degrees(a.z))%360,inclinaison=math.degrees(a.x)-90,nom=name,lieu=tuple(o.location))
 (folder/(key+'.json')).write_text(json.dumps(meta))
 s.render.filepath=str(folder.absolute()/(key+'.jpg'))
 b.ops.render.render(write_still=True)
 print('LIVRE',key,name,flush=True)
