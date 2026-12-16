"""Épreuves de visite. Blender 4.5 et Cycles, au numéro d'image exact."""
from pathlib import Path
import bpy,sys
f,d,w,n,*v=sys.argv[1:];d=Path(d).resolve();d.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.open_mainfile(filepath=str(Path(f).resolve()),load_ui=False,use_scripts=False)
s=next(k for k in bpy.data.scenes if k.name.startswith('27 •'))
bpy.context.window.scene=s
s.render.resolution_x=int(w);s.render.resolution_y=round(int(w)*.5625);s.render.resolution_percentage=100
s.render.image_settings.file_format='JPEG';s.render.image_settings.color_depth='8';s.render.image_settings.quality=93
s.cycles.samples=int(n);s.cycles.adaptive_min_samples=min(12,int(n));s.cycles.max_bounces=7;s.cycles.diffuse_bounces=4
s.render.use_motion_blur=False;s.render.use_persistent_data=True;s.render.threads_mode='FIXED';s.render.threads=4
for num in v:
    haute=num.startswith("+")
    num=num.lstrip("+")
    largeur=1024 if haute else int(w)
    s.render.resolution_x=largeur;s.render.resolution_y=round(largeur*.5625)
    s.cycles.samples=15 if haute else int(n);s.cycles.adaptive_min_samples=min(12,s.cycles.samples)
    s.frame_set(int(num))
    s.render.filepath=str(d/('Film-27-'+num+'.jpg'))
    bpy.ops.render.render(write_still=True,scene=s.name)
    print('Vue',num,flush=True)
