"""Épreuves Cycles prises sur les caméras et dans les scènes enregistrées."""
from parametres import *
ouvre(dst)
dest=p/'Rendus';dest.mkdir(exist_ok=True)
ech=os.getenv('MSM_ESSAI')
# Purger seulement en mémoire les scènes hors champ pour une passe sur machine de 16 Go.
passe=os.getenv("MSM_SCENE")
if passe:
    seule=scene(int(passe));bpy.context.window.scene=seule
    for sc in list(bpy.data.scenes):
        if sc!=seule:bpy.data.scenes.remove(sc)
    bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
for j,images in [(28,[299,363,456,552,637]),(24,[598,625,838,1052,1098])]:
    if passe and int(passe)!=j:continue
    s=scene(j);bpy.context.window.scene=s
    r=s.render;r.engine='CYCLES';r.resolution_percentage=100;r.use_motion_blur=False
    r.image_settings.file_format='JPEG';r.image_settings.quality=92;r.image_settings.color_mode='RGB'
    r.threads_mode='FIXED';r.threads=4
    s.cycles.device='CPU';s.cycles.use_denoising=True;s.cycles.max_bounces=5
    s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.035
    s.cycles.samples=4 if ech else (int(os.environ.get("MSM_SAMPLES","8")))
    r.resolution_x=512 if ech else int(os.environ.get("MSM_LARGEUR","928"));r.resolution_y=r.resolution_x*9//16
    r.pixel_aspect_x=1;r.pixel_aspect_y=1
    r.use_border=False;r.use_persistent_data=True
    for i in images:
        if 'MSM_CHOIX' in os.environ and str(i) not in os.environ['MSM_CHOIX'].split(','):continue
        s.frame_set(i)
        r.filepath=str((cache if ech else dest)/('%d-%04d.jpg'%(j,i)))
        print('Plan',j,i,s.camera.name,s.camera.data.lens,s.view_settings.view_transform,s.view_settings.exposure)
        bpy.ops.render.render(write_still=True)
    r.use_persistent_data=False
