"""Vue indépendante de la caméra de visite. Comparaison avec H031."""
import bpy,sys
from pathlib import Path
import math
sys.path.insert(0,str(Path(__file__).resolve().parent))
from calage import ajuster
f,d=map(Path,sys.argv[1:3])
bpy.ops.wm.open_mainfile(filepath=str(f.resolve()),load_ui=False,use_scripts=False)
sc=bpy.context.scene
sc.frame_set(639)
rep=sc.objects['HT • Repère des Hôtes']
cam=bpy.data.objects.new('Relecture • les trois portes',bpy.data.cameras.new('Relecture'))
cam.parent=rep;sc.collection.objects.link(cam);sc.camera=cam
p,points,ecart=ajuster()
cam.location=p[:3]
cam.rotation_euler=tuple(math.radians(a) for a in p[3:6])
cam.data.lens=float(p[6])
cam.data.sensor_width=36
print("Calage H031",p,flush=True)
sc.render.resolution_x=800;sc.render.resolution_y=534;sc.render.resolution_percentage=100
sc.render.use_motion_blur=False;sc.render.image_settings.file_format='JPEG'
sc.render.image_settings.color_depth='8';sc.render.image_settings.quality=95
sc.cycles.samples=12;sc.cycles.adaptive_min_samples=8;sc.cycles.max_bounces=7;sc.cycles.diffuse_bounces=4
sc.render.threads_mode='FIXED';sc.render.threads=4
sc.render.filepath=str(d.resolve())
bpy.ops.render.render(write_still=True,scene=sc.name)
