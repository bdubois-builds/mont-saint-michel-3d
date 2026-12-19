"""Atelier d'éclairage du Mont. Charger le modèle V58 et la bibliothèque à côté du dossier Atelier."""
import bpy,sys,json,time,hashlib,math,traceback,os
from pathlib import Path as P
from mathutils import Vector
from math import sin, cos, radians
def sha(p):
 with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def sauver(p,obj):
 temp=p.with_suffix('.part')
 temp.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
 temp.replace(p)
def log(*args):print(time.strftime('%H:%M:%S',time.gmtime()),*args,flush=True)
t0=time.time()
if not os.environ.get('MSM_ESSAI'):
 info=json.loads(P('Controle/chantier.json').read_text())
 d=P('Accords/Scenes/Mont-V58.blend').resolve()
 assert sha(d)==info['sha256']
 if os.environ.get('MSM_FINITION')=='1':
  d=d.with_name('Mont-V58-Finition.blend')
  fin=json.loads(P('Controle/finition.json').read_text())
  assert fin['source']==info['sha256'] and sha(d)==fin['sha256']
 assert sha('Tournage/Traverse-Tournage.blend')=='56f5fe6c65264c4000b9693725eda16e9725f662e18ddef27b4bb1b3d4112bf5'
 if os.environ.get('MSM_RIVE')=='1':
  d=d.with_name('Mont-V58-Passage.blend')
  ajout=json.loads(P('Controle/passage.json').read_text())
  assert ajout['source']==fin['sha256'] and sha(d)==ajout['sha256']
  fin=ajout
 bpy.ops.wm.open_mainfile(filepath=str(d),load_ui=False,use_scripts=False)
 assert len(bpy.context.scene.objects)==(fin['objets'] if os.environ.get('MSM_FINITION')=='1' else info['objets'])
if os.environ.get('MSM_FINITION')=='1':
 print('Choix de la scène',[(x.name,str(x.library),str(x.collection.library))for x in bpy.data.scenes],flush=True)
 bpy.context.window.scene=next(x for x in bpy.data.scenes if x.library is None and ('Passage' if os.environ.get('MSM_RIVE')=='1' else 'Finition') in x.name)
s=bpy.context.scene
s.frame_set(398)
s.timeline_markers.clear()
s.animation_data_clear()
bad=[m.name for m in bpy.data.images if m.source=='FILE' and not m.packed_file and not P(bpy.path.abspath(m.filepath,library=m.library)).is_file()]
assert not bad,bad
assert len(s.objects)>=7015
pref=bpy.context.preferences.addons['cycles'].preferences
pref.compute_device_type='OPTIX';pref.refresh_devices()
for a in pref.devices:a.use=a.type=='OPTIX'
gpu=[a.name for a in pref.devices if a.use]
assert gpu
log('Blender',bpy.app.version,'Images',len(bpy.data.images),gpu)
r=s.render;c=s.cycles
r.engine='CYCLES';r.use_persistent_data=True
r.use_simplify=False;r.use_motion_blur=False;r.use_compositing=False;r.use_sequencer=False
r.film_transparent=False;r.use_border=False;r.use_stamp=False
r.resolution_percentage=100;r.pixel_aspect_x=r.pixel_aspect_y=1
r.image_settings.color_mode='RGB';r.image_settings.file_format='JPEG';r.image_settings.quality=100
r.use_file_extension=True
c.device='GPU';c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_use_gpu=True
c.use_adaptive_sampling=True;c.max_bounces=8;c.glossy_bounces=4;c.diffuse_bounces=4
c.transparent_max_bounces=16;c.transmission_bounces=6;c.sample_clamp_indirect=8
c.use_animated_seed=False;c.seed=577;c.use_light_tree=True
c.caustics_reflective=False;c.caustics_refractive=False
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.gamma=1
s.view_settings.use_curve_mapping=False
for ob in s.objects:
 if ob.type=='LIGHT' and ob.data.type=='SUN' and not ob.hide_render:
  ob.hide_render=True
light=bpy.data.lights.new('Lumière directe','SUN')
sun=bpy.data.objects.new('Lumière directe',light);s.collection.objects.link(sun)
cam=bpy.data.cameras.new('Photographie')
cam.clip_start=.025;cam.clip_end=50000.;cam.sensor_width=36;cam.sensor_fit='HORIZONTAL'
obj=bpy.data.objects.new('Photographie',cam)
s.collection.objects.link(obj);s.camera=obj
HDR=json.loads(P('lumieres.json').read_text())
# HDRI, angle polaire depuis l'est, radiance, soleil, teinte, taille angulaire, exposition, fond
ambiances={
 'ambre':('qwantani_late_afternoon',-156,.66,6.1,(1.,.715,.47),.94,.24,.83),
 'levant':('qwantani_morning',-23,.66,5.8,(1.,.805,.61),1.08,.30,.84),
 'matin':('kloofendal_48d_partly_cloudy',-56,.88,5.4,(1.,.926,.803),1.30,.11,.81),
 'ouest':('kloofendal_48d_partly_cloudy',-126,.85,5.3,(1.,.914,.79),1.34,.17,.86),
 'nacre':('kloofendal_28d_misty',-91,1.23,3.75,(1.,.891,.76),2.60,.17,.92),
 'aurore':('qwantani_dawn',14,.69,3.75,(1.,.545,.30),1.25,.46,1.05),
 'soir':('kloppenheim_06',169,.73,4.1,(1.,.59,.32),1.65,.39,.95)}
mondes={}
def monde(nom):
 if nom in mondes:return mondes[nom]
 hd,az,fill,power,rgb,deg,ev,horiz=ambiances[nom]
 hdr=HDR[hd+'_puresky']
 assert sha(hdr['path'])==hdr['sha256']
 w=bpy.data.worlds.new('Baie • '+nom);w.use_nodes=True
 t=w.node_tree; t.nodes.clear()
 def node(kind):return t.nodes.new('ShaderNode'+kind)
 def link(src,dst):t.links.new(src,dst)
 coord=node('TexCoord');rot=node('VectorRotate');rot.rotation_type='Z_AXIS'
 link(coord.outputs['Generated'],rot.inputs['Vector']);rot.inputs['Angle'].default_value=radians(hdr['az']-az)
 env=node('TexEnvironment');env.image=bpy.data.images.load(str(P(hdr['path']).resolve()),check_existing=True)
 link(rot.outputs['Vector'],env.inputs['Vector'])
 # Un seul disque solaire pour les ombres. Écrêtage limité à la lumière diffuse.
 lim=node('VectorMath');lim.operation='MINIMUM';link(env.outputs[0],lim.inputs[0]);lim.inputs[1].default_value=(hdr['limit']*1.3,)*3
 mix=node('MixRGB');mix.inputs[0].default_value=.32
 link(lim.outputs[0],mix.inputs[1]);mix.inputs[2].default_value=tuple(hdr['mean']*k for k in (.835,.927,1.085))+(1.,)
 sky=node('Background');sky.inputs[1].default_value=fill/hdr['mean'];link(mix.outputs[0],sky.inputs[0])
 cap=node('VectorMath');cap.operation='MINIMUM';link(env.outputs[0],cap.inputs[0]);cap.inputs[1].default_value=(hdr['mean']*160.,)*3
 vis=node('Background');vis.inputs[1].default_value=horiz/hdr['mean'];link(cap.outputs[0],vis.inputs[0])
 lp=node('LightPath');test=node('Math');test.operation='MAXIMUM'
 link(lp.outputs['Is Camera Ray'],test.inputs[0]);link(lp.outputs['Is Glossy Ray'],test.inputs[1])
 ox=node('MixShader');link(test.outputs[0],ox.inputs[0]);link(sky.outputs[0],ox.inputs[1]);link(vis.outputs[0],ox.inputs[2])
 out=node('OutputWorld');link(ox.outputs[0],out.inputs[0])
 w.cycles.sampling_method='AUTOMATIC';w.cycles.sample_map_resolution=1024
 mondes[nom]=w
 return w
def regler(q):
 name=q['light'];hd,az,fill,power,rgb,deg,ev,horiz=ambiances[name]
 w=monde(name)
 changer=s.world!=w
 if changer:
  s.world=w;light.energy=power;light.color=rgb;light.angle=radians(deg)
 az=radians(az);alt=radians(HDR[hd+'_puresky']['alt'])
 if changer:sun.rotation_euler=Vector((-cos(az)*cos(alt),-sin(az)*cos(alt),-sin(alt))).to_track_quat('-Z','Y').to_euler()
 s.view_settings.exposure=ev+q.get('ev',0)
 obj.location=q['eye'];v=Vector(q['look'])-obj.location
 obj.rotation_euler=v.to_track_quat('-Z','Y').to_euler()
 cam.lens=q['mm'];cam.shift_y=q.get('shift',0)
 cam.dof.use_dof='aperture' in q
 if cam.dof.use_dof:
  cam.dof.focus_distance=q.get('focus',v.length);cam.dof.aperture_fstop=q['aperture'];cam.dof.aperture_blades=9
def tirer(q):
 dim=q['w'];fin=dim>=3840
 target=P('Photos' if fin else 'Essais')/q['id']
 for p in (target.parent,P('Controle')):p.mkdir(exist_ok=True)
 t=time.time();log('PRISE',target)
 regler(q)
 r.resolution_x=dim;r.resolution_y=round(dim*9/16)
 c.samples=q.get('spp',192 if fin else 6)
 c.adaptive_min_samples=min(c.samples,24 if fin else 3)
 c.adaptive_threshold=q.get('noise',.011 if fin else .10)
 c.denoising_quality='HIGH' if fin else 'FAST';c.denoising_prefilter='ACCURATE' if fin else 'FAST'
 c.max_bounces=9 if fin else 4
 c.diffuse_bounces=4 if fin else 2
 c.glossy_bounces=4 if fin else 2
 c.pixel_filter_type='BLACKMAN_HARRIS';r.filter_size=1.4 if fin else 1.5
 img=target.with_suffix('.jpg')
 r.filepath=str(img.resolve());bpy.ops.render.render(write_still=True)
 info=dict(q,blender=bpy.app.version_string,gpu=gpu,seconds=round(time.time()-t,2),file=str(img),sha256=sha(img),size=img.stat().st_size,resolution=[dim,r.resolution_y],exposure=s.view_settings.exposure,parameters=ambiances[q['light']],spp=c.samples,noise=c.adaptive_threshold)
 sauver(target.with_suffix('.json'),info)
 log('OK',target,info['seconds'],info['size'])
log('PRET',time.time()-t0)
