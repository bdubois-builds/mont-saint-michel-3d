import bpy,math,sys,os,json,hashlib
from pathlib import Path
from mathutils import Vector
A=Path(__file__).resolve().parent
D=A.parent
sys.path.insert(0,str(A))
def g(u,v,z):
    return Vector((-6.2+.928*u-.372*v, -78.5+.372*u+.928*v,z))
cameras={
 'Jardin':((6,32,69),(9,5,35.75),30,.30),
 'Allee':((24.4,4,37.62),(4,-.12,36.04),30,.34),
 'Bosquet':((-5.8,10.5,38.25),(5,-.14,35.95),34,.47),
 'Banc':((10,3.71,37.13),(6.4,-.32,35.99),42,.47),
 'Muret':((4,30,54),(6,16.8,39.5),28,.36),
 'Clos':((25.7,15.5,57.7),(32.7,4.35,36.7),38,.36),
 'Retour':((25.8,0.1,44.3),(33.9,5.15,37.22),30,.36),
 'Palier':((-7.4,14,44.0),(.6,19.2,39.25),27,.38),
 'Balcon':((7,-14,53),(8,4,35.62),27,.33)}
def plateau(s,width,spp):
 s.frame_set(398)
 s.animation_data_clear()
 s.timeline_markers.clear()
 r=s.render;r.engine='CYCLES'
 r.use_motion_blur=r.use_sequencer=r.use_compositing=s.use_nodes=False
 r.use_border=False
 r.resolution_percentage=100
 r.resolution_x=width;r.resolution_y=round(width*9/16)
 r.image_settings.file_format='JPEG';r.image_settings.quality=94
 r.image_settings.color_mode='RGB'
 r.film_transparent=False
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
 c=s.cycles
 c.device='CPU';c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_use_gpu=False
 c.samples=spp;c.use_adaptive_sampling=False;c.max_bounces=4
 c.glossy_bounces=2;c.diffuse_bounces=2;c.transparent_max_bounces=12;c.transmission_bounces=3
 c.sample_clamp_indirect=8.;c.use_animated_seed=False;c.seed=13
 r.use_simplify=True;c.texture_limit_render='2048'
 r.use_persistent_data=True;r.threads_mode='FIXED';r.threads=4
def camera(s,nom):
 eye,target,lens,ev=cameras[nom]
 ca=bpy.data.cameras.new(nom)
 o=bpy.data.objects.new('Contrôle • '+nom,ca);s.collection.objects.link(o)
 o.location=g(*eye);o.rotation_mode='QUATERNION'
 o.rotation_quaternion=(g(*target)-o.location).to_track_quat('-Z','Y')
 ca.lens=lens;ca.sensor_width=36;ca.sensor_fit='HORIZONTAL';ca.clip_start=.02;ca.clip_end=5000
 o['EV']=ev;ca.display_size=.2
 return o
def montrer(s,phase,noms,w,spp,dest):
 plateau(s,w,spp)
 for n in noms:
    cam=camera(s,n);s.camera=cam;s.view_settings.exposure=cam['EV']
    bpy.context.view_layer.update()
    out=dest/(n+'-'+phase+'.jpg')
    s.render.filepath=str(out.resolve())
    assert 'FINISHED' in bpy.ops.render.render(write_still=True)
    print('Vue',n,out,flush=True)
    out.with_suffix('.json').write_text(json.dumps(dict(blender=bpy.app.version_string,vue=n,
        position=list(cam.location),rotation=list(cam.rotation_quaternion),focale=cam.data.lens,
        resolution=[s.render.resolution_x,s.render.resolution_y],exposition=cam['EV'],
        ciel=s.world.name,lumieres={o.name:[o.data.energy,list(o.data.color)] for o in s.objects if o.type=='LIGHT' and not o.hide_render},
        echantillons=spp,sha256=hashlib.sha256(out.read_bytes()).hexdigest()),indent=2,ensure_ascii=False)+'\n')
if __name__=='__main__':
 src,phase,w,spp,*noms=sys.argv[1:]
 bpy.ops.wm.open_mainfile(filepath=str(Path(src).resolve()),load_ui=False,use_scripts=False)
 s=bpy.context.scene
 print('OUVERT',len(s.objects),len(bpy.data.images),[im.name for im in bpy.data.images if im.source=='FILE' and not im.packed_file])
 if phase=='Initial':
    # Les vues initiales sont les rendus du premier commit de la PR 38.
    # Fixer JARDIN_INITIAL au répertoire Atelier de cette version avant de les régénérer.
    sys.path.insert(0,str(Path(os.environ['JARDIN_INITIAL']).resolve()))
 if phase!='V39':
    from terrasse_sud import appliquer
    print('AJOUT',appliquer(s))
 montrer(s,phase,noms,int(w),int(spp),D/'Images')
