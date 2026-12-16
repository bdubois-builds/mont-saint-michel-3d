"""python rendus.py fichier.blend dossier largeur échantillons 1 2 3"""
import bpy,sys,os
from pathlib import Path
f,d,w,n,*v=sys.argv[1:];d=Path(d).resolve();d.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.open_mainfile(filepath=str(Path(f).resolve()),load_ui=False,use_scripts=False)
s=bpy.data.scenes['Chapelle Saint-Étienne']
s.render.resolution_x=int(w);s.render.resolution_y=round(int(w)*.625);s.render.resolution_percentage=100
s.render.image_settings.file_format='JPEG';s.render.image_settings.color_depth='8';s.render.image_settings.quality=97
s.cycles.samples=int(n);s.cycles.adaptive_min_samples=min(int(n),12);s.cycles.max_bounces=8
s.render.use_persistent_data=True;s.render.threads_mode='FIXED';s.render.threads=int(os.getenv('THREADS','4'))
for z in v:
    k=int(z)
    s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('SE %02d '%k))
    s.render.filepath=str(d/('Vue-%02d.jpg'%k))
    bpy.ops.render.render(write_still=True,scene=s.name)

