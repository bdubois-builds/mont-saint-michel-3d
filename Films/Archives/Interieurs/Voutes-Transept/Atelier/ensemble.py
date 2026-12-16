"""Deux cadrages de contrôle à partir des scènes enregistrées, sans modification du projet."""
from parametres import *
ouvre(dst)
A=ref().inverted()
dest=p/'Rendus';dest.mkdir(exist_ok=True)
ech=os.getenv('MSM_ESSAI')
# Purger seulement en mémoire les scènes hors champ pour une passe sur machine de 16 Go.
passe=os.getenv("MSM_SCENE")
if passe:
    seule=scene(int(passe));bpy.context.window.scene=seule
    for sc in list(bpy.data.scenes):
        if sc!=seule:bpy.data.scenes.remove(sc)
    bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
for j,images in [(28,[456]),(24,[838])]:
    if passe and int(passe)!=j:continue
    s=scene(j);bpy.context.window.scene=s
    r=s.render;r.engine='CYCLES';r.resolution_percentage=100;r.use_motion_blur=False
    r.image_settings.file_format='JPEG';r.image_settings.quality=92;r.image_settings.color_mode='RGB'
    r.threads_mode='FIXED';r.threads=4
    s.cycles.device='CPU';s.cycles.use_denoising=True;s.cycles.max_bounces=5
    s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.035
    s.cycles.samples=4 if ech else (int(os.environ.get("MSM_SAMPLES","14")))
    r.resolution_x=512 if ech else int(os.environ.get("MSM_LARGEUR","1104"));r.resolution_y=r.resolution_x*2//3
    r.pixel_aspect_x=1;r.pixel_aspect_y=1
    r.use_border=False;r.use_persistent_data=True
    for i in images:
        if 'MSM_CHOIX' in os.environ and str(i) not in os.environ['MSM_CHOIX'].split(','):continue
        s.frame_set(i)
        cam=s.camera.copy();cam.animation_data_clear();cam.data=cam.data.copy();cam.parent=None
        s.collection.objects.link(cam);s.camera=cam
        if j==28:eye=(-3.77,15.13,SOL_N+1.425);vise=(3.76,14.04,SOL_N+4.67)
        else:eye=(-3.83,-15.39,SOL_S+1.475);vise=(3.76,-14.23,SOL_S+4.84)
        p0=A@Vector(eye);p1=A@Vector(vise)
        cam.matrix_world=Matrix.Translation(p0)@(p1-p0).to_track_quat('-Z','Y').to_matrix().to_4x4()
        cam.data.sensor_fit='HORIZONTAL';cam.data.sensor_width=36;cam.data.lens=16.3
        cam.data.shift_x=0;cam.data.shift_y=0;cam.data.dof.use_dof=False
        r.filepath=str(dest/('Ensemble-%d.jpg'%j))
        print('Plan',j,i,s.camera.name,s.camera.data.lens,s.view_settings.view_transform,s.view_settings.exposure)
        bpy.ops.render.render(write_still=True)
    r.use_persistent_data=False
