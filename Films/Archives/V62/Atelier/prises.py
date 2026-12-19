"""Cadres du village et visite des intérieurs. Utilise les mêmes ciels que la série V58."""
from commun import *
import math,os
def camera(s,q,coll):
 nom=q['id']+' • '+q.get('titre','Visite')
 c=bpy.data.cameras.new(nom)
 c.lens=q['mm'];c.sensor_width=36;c.sensor_fit='HORIZONTAL'
 c.shift_y=q.get('shift',0);c.clip_start=.015;c.clip_end=45000
 obj=bpy.data.objects.new(nom,c)
 coll.objects.link(obj)
 obj.location=q['eye']
 v=Vector(q['look'])-obj.location
 obj.rotation_euler=v.to_track_quat('-Z','Y').to_euler()
 obj['code']=q['id']
 return obj
def reglage(s,qs):
 actif(s)
 coll=groupe(s,'Points de vue')
 for i,q in enumerate(qs):
  ob=camera(s,q,coll)
  if not i:s.camera=ob
 s.render.engine='CYCLES';s.render.resolution_x=3840;s.render.resolution_y=2160;s.render.resolution_percentage=100
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
 # Le fichier de visite garde un ciel procédural léger, y compris hors connexion.
 az=radians(qs[0].get('az',-52));alt=radians(qs[0].get('alt',35))
 w=bpy.data.worlds.new('Ciel • '+s.name);w.use_nodes=True;s.world=w
 t=w.node_tree;sky=t.nodes.new('ShaderNodeTexSky');sky.sky_type='NISHITA'
 sky.sun_elevation=alt;sky.sun_rotation=az;sky.sun_size=.027;sky.location=(-340,280)
 bg=next(n for n in t.nodes if n.type=='BACKGROUND')
 t.links.new(sky.outputs['Color'],bg.inputs[0]);bg.inputs[1].default_value=.155
 s.view_settings.exposure=qs[0].get('ev',0)
 s['Vues']=json.dumps(qs,ensure_ascii=False)
def photo(s,q,w,spp,sortie):
 if s.timeline_markers: s.timeline_markers.clear()
 # Supprimer la courbe d’exposition héritée du film et reporter la valeur mesurée
 # dans le cadre de visite. Le paramètre ev conserve sa valeur de repérage.
 if q['lieu']=='Village':
  s.animation_data_clear()
 from lumieres import monde,ambiances,HDR
 actif(s)
 for ob in s.objects:
  if ob.type=='CAMERA' and ob.get('code')==q['id']:s.camera=ob;break
 else:raise KeyError(q)
 assert (s.camera.location-Vector(q["eye"])).length<.001,(s.camera.name,q["id"])
 r=s.render;c=s.cycles
 r.engine='CYCLES';r.use_persistent_data=True;r.use_simplify=False
 r.use_motion_blur=False;r.use_compositing=False;r.use_sequencer=False
 r.film_transparent=False;r.use_border=False;r.use_stamp=False
 r.resolution_x=w;r.resolution_y=int(w*9/16);r.resolution_percentage=100;r.pixel_aspect_x=r.pixel_aspect_y=1
 r.image_settings.color_mode='RGB';r.image_settings.file_format='JPEG';r.image_settings.quality=98
 r.use_file_extension=True
 c.device='GPU';c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_use_gpu=True
 c.use_adaptive_sampling=True;c.max_bounces=9;c.glossy_bounces=4;c.diffuse_bounces=4
 c.transparent_max_bounces=16;c.transmission_bounces=6;c.sample_clamp_indirect=8
 c.use_animated_seed=False;c.seed=590;c.use_light_tree=True
 c.caustics_reflective=False;c.caustics_refractive=False
 c.samples=spp;c.adaptive_min_samples=min(spp,12 if w>=1920 else 2)
 c.adaptive_threshold=.016 if w>1920 else .026 if w==1920 else .10
 c.denoising_quality='HIGH' if w>=1920 else 'FAST'
 c.denoising_prefilter='ACCURATE' if w>=1920 else 'FAST'
 c.pixel_filter_type='BLACKMAN_HARRIS';r.filter_size=1.42
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.gamma=1
 s.view_settings.use_curve_mapping=False
 name=q.get('light','matin')
 hd,az,fill,power,rgb,deg,ev,horiz=ambiances[name]
 s.world=monde(name)
 sun=next((o for o in s.objects if o.get('soleil_v59')),None)
 if not sun:
  for ob in s.objects:
   if ob.type=='LIGHT' and ob.data.type=='SUN' and not ob.hide_render:ob.hide_render=True
  light=bpy.data.lights.new('Lumière directe','SUN')
  sun=bpy.data.objects.new('Soleil du Mont',light);s.collection.objects.link(sun);sun['soleil_v59']=True
 light=sun.data;light.energy=q.get('puissance',power);light.color=rgb;light.angle=radians(deg)
 az=radians(q.get('az',az));alt=radians(q.get('alt',HDR[hd+'_puresky']['alt']))
 sun.rotation_euler=Vector((-cos(az)*cos(alt),-sin(az)*cos(alt),-sin(alt))).to_track_quat('-Z','Y').to_euler()
 s.view_settings.exposure=(lire(D/'exposition.json').get(q['id'],1.0856959819793701)
  if q['lieu']=='Village' else ev+q.get('ev',0))
 p=sortie/(q['id']+'.jpg')
 assert not p.exists(),p
 r.filepath=str(p.resolve())
 debut=time.time()
 print('PRISE',p,time.strftime('%H:%M:%S'),flush=True)
 bpy.ops.render.render(write_still=True)
 doc=dict(q,secondes=round(time.time()-debut,2),blender=bpy.app.version_string,spp=spp,taille=[w,r.resolution_y],octets=p.stat().st_size,soleil=[math.degrees(az),math.degrees(alt)],ciel=hd,exposition=s.view_settings.exposure,sha256=sha(p))
 ecrire(p.with_suffix('.json'),doc)
 print('PHOTO',p,doc['secondes'],flush=True)
def tirer(chemin,dossier,w,spp,ids):
 bpy.ops.wm.open_mainfile(filepath=str(P(chemin).resolve()),load_ui=False,use_scripts=False)
 assert not [x.name for x in bpy.data.images if x.source=='FILE' and not x.packed_file and not P(bpy.path.abspath(x.filepath,library=x.library)).is_file()]
 pref=bpy.context.preferences.addons['cycles'].preferences
 pref.compute_device_type='OPTIX';pref.refresh_devices()
 for a in pref.devices:a.use=a.type=='OPTIX'
 gpu=[a.name for a in pref.devices if a.use]
 assert gpu
 print('GPU',gpu,flush=True)
 table={q['id']:(s,q) for s in bpy.data.scenes if s.get('Vues') and not s.library for q in json.loads(s['Vues'])}
 print('Choix',list(table),flush=True)
 for cid in ids or list(table):photo(*table[cid],int(w),int(spp),P(dossier))
 print('FIN',flush=True)
if __name__=='__main__':tirer(*sys.argv[1:5],sys.argv[5:])
