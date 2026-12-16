"""Trois épreuves Cycles. Seul le mortier est masqué pour la première."""
from repere import *
from mortier import titre,out,ouvrir
from mathutils import Matrix
ouvrir(out);dest=root/'Rendus';dest.mkdir(exist_ok=True)
s=bpy.data.scenes['18 • Aquilon • Vues']
bpy.context.window.scene=s;s.timeline_markers.clear()
cam=bpy.data.objects.new('Vérification des paliers',bpy.data.cameras.new('Optique'));s.collection.objects.link(cam);s.camera=cam
T=fixe(s.objects['AQ • Repère du dallage']);s.render.resolution_percentage=100;s.render.use_motion_blur=False
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96
s.render.threads_mode='FIXED';s.render.threads=3;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.use_denoising=True
s.cycles.max_bounces=5;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.025
cam.data.clip_start=.004;cam.data.sensor_width=36
def vue(n,P,Q,f,size,nn):
    cam.matrix_world=T@Matrix.Translation(P)@(Vector(Q)-Vector(P)).to_track_quat('-Z','Y').to_matrix().to_4x4()
    cam.data.lens=f;s.render.resolution_x=size;s.render.resolution_y=int(size*.625);s.cycles.samples=nn
    s.render.filepath=str(dest/(n+'.jpg'))
    s.objects[titre].hide_render=n=='Avant'
    bpy.ops.render.render(write_still=True,scene=s.name)
for n in ([] if '--large' in sys.argv else ['Avant','Apres']):
    vue(n,(17.7,-2.316,4.006),(17.58,-2.408,3.833),51,768,24)
vue('Aquilon',(16.685,-2.037,4.944),(12.35,-1.48,1.716),18.7,1328,32)

