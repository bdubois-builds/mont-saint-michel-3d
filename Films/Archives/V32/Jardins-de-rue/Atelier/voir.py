"""Vues fixes Cycles, mêmes conditions pour les deux versions."""
from base import *
dossier=sys.argv[1]
s=ouvrir(Path(os.getenv('SORTIE',B))/'Jardins.blend' if dossier in ('Apres','Tirages') else src)
if dossier=='Essai':
    from assembler import lier
    lier(s)
if dossier=='Avant':
    with open(C/'terrain.csv','w')as f:
        for o in s.objects:
            if o.hide_render or o.type!='MESH':continue
            v=np.array([o.matrix_world@V(i) for i in o.bound_box]);a=v.min(0);b=v.max(0)
            if max(a-[105,71,47])>0 or min(b-[50,16,21])<0:continue
            print(o.name,len(o.data.polygons),','.join(map(str,np.round(a,2))),','.join(map(str,np.round(b,2))),sep=';',file=f)
s.frame_set(39);s.animation_data_clear()
for o in s.objects:
    if o.type!='CAMERA' and o.animation_data:o.animation_data_clear()
for m in bpy.data.materials:
    if m.node_tree and m.node_tree.animation_data:m.node_tree.animation_data_clear()
    if not m.library:m.cycles.emission_sampling='NONE'
s.world.node_tree.animation_data_clear();s.world.cycles.sampling_method='AUTOMATIC'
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
out=(C if os.getenv('PROBE')else D/'Rendus')/dossier;out.mkdir(exist_ok=True,parents=True)
for i in list(map(int,sys.argv[2:]))or range(1,len(cadrages())+1):
    p=cadrages()[i-1];s.camera=nouvelle(s,s.collection,'Étude',p)
    s.view_settings.exposure=p[3];s.render.filepath=str(out/('Vue-%02d.png'%i))
    bpy.ops.render.render(write_still=True)
    print('CADRE',i,flush=True)
