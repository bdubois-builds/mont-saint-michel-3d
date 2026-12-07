import bpy as b,pathlib,sys,time,os
sys.path.insert(0,'.')
import prises
s=b.context.scene
s.render.engine='CYCLES'
p=b.context.preferences.addons['cycles'].preferences
p.compute_device_type='OPTIX';p.refresh_devices()
for d in p.devices:d.use=d.type=='OPTIX'
assert any(d.use for d in p.devices)
s.cycles.device='GPU';s.cycles.denoising_use_gpu=True
s.render.use_persistent_data=True
out,pix,ss,*noms=sys.argv[sys.argv.index('--')+1:]
pathlib.Path(out).mkdir(exist_ok=True)
s.cycles.samples=int(ss)
s.cycles.adaptive_threshold=.011
s.cycles.adaptive_min_samples=min(20,int(ss))
s.render.resolution_x=int(pix);s.render.resolution_y=round(int(pix)*(9/16 if out=='Anim' else 2/3));s.render.resolution_percentage=100
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96
if os.getenv('OU') or out=='Anim':
 for c in s.collection.children:
  if not c.name.startswith(('Abbaye','Église','Abbatiale','Pavage • galeries','Baie et','Littoral','Portails','Le Grand Degré','Grand Degré')):c.hide_render=True
if out=='Anim':
 s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2;s.cycles.denoiser="OPTIX"
 start,end,step=map(int,noms[:3])
 import sequence
 noms=[str(i).zfill(4) for i in range(start,end+1,step)]
 s.camera=s.objects['Traversée • plan-séquence']
if s.animation_data:s.animation_data_clear()
cam=s.objects['Traversée • plan-séquence'];cam.animation_data_clear();cam.data.animation_data_clear()
if pathlib.Path('reglage.py').is_file():exec(pathlib.Path("reglage.py").read_text())
t=time.time()
for name in noms or list(prises.vues):
 path=pathlib.Path(out)/(name+'.jpg')
 if out=='Anim':
  if path.exists():continue
  sequence.placer(s,int(name))
 else:
  s.render.resolution_x=int(pix);s.render.resolution_y=round(int(pix)*2/3)
  prises.cadrer(s,name)
 s.render.filepath=str(path.resolve())
 b.ops.render.render(write_still=True)
 print('LIVRE',str(path),round(time.time()-t,1),flush=True)
