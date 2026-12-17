"""Contrôles depuis la caméra animée enregistrée dans le secteur V33 rouvert."""
from site33 import *
s=ouvrir(Path(os.getenv('SORTIE',B))/'Terrasses.blend')
assert s.camera.name.startswith('V29') and s.frame_end==216
d=D/'Rendus'/'Montee';d.mkdir(exist_ok=True,parents=True)
s.world.cycles.sampling_method='AUTOMATIC'
s.world.cycles.sample_map_resolution=256;s.cycles.use_light_tree=False
s.render.engine='CYCLES';s.render.resolution_percentage=100
s.render.use_motion_blur=False;s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8'
s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_use_gpu=False
s.cycles.use_animated_seed=False;s.cycles.seed=4
largeur=int(os.getenv('TAILLE',896))
s.render.resolution_x=largeur;s.render.resolution_y=round(largeur*9/32)*2
s.cycles.samples=int(os.getenv('SPP',7));s.cycles.use_adaptive_sampling=False;s.cycles.max_bounces=5
s.cycles.diffuse_bounces=3;s.cycles.glossy_bounces=2;s.cycles.transparent_max_bounces=12
s.render.threads_mode='FIXED';s.render.threads=4;s.render.use_persistent_data=True;s.render.use_simplify=True
s.cycles.texture_limit_render='1024' if largeur<1280 else '2048'
s.render.image_settings.file_format='PNG';s.render.image_settings.compression=70
for i in list(map(int,sys.argv[1:])) or [70,105,132,140]:
    s.frame_set(i)
    p,q,l,e,dy=vol29(i)
    assert (s.camera.location-V(p)).length<.0001 and abs(s.camera.data.lens-l)<.0001
    assert abs(s.camera.rotation_quaternion.dot(Quaternion(q)))>.99999
    print('CAM',i,s.camera.name,l,s.view_settings.exposure,flush=True)
    s.render.filepath=str(d/('Image-%03d.png'%i))
    bpy.ops.render.render(write_still=True)
    print('IMAGE',i,flush=True)
