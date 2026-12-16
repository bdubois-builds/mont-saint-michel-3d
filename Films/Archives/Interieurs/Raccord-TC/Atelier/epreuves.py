"""Épreuves à poses fixes du raccord autonome."""
import bpy, sys
from pathlib import Path
D=Path(__file__).resolve().parents[1]
obj,w,n,d,*frames=sys.argv[1:]
bpy.ops.wm.open_mainfile(filepath=str(D/(obj+'.blend')),load_ui=False,use_scripts=False)
s=bpy.context.scene;r=s.render;r.engine='CYCLES'
s.cycles.samples=int(n);s.cycles.adaptive_min_samples=min(int(n),12)
r.resolution_x=int(w);r.resolution_y=round(int(w)*.5625);r.resolution_percentage=100
r.image_settings.file_format='JPEG';r.image_settings.color_depth='8';r.image_settings.quality=95
s.cycles.max_bounces=7;s.cycles.diffuse_bounces=4
r.use_motion_blur=False;r.use_persistent_data=True;r.threads_mode='FIXED';r.threads=4
folder=D/d;folder.mkdir(exist_ok=True)
for frame in frames:
    s.frame_set(int(frame))
    r.filepath=str(folder/(obj+'-'+frame+'.jpg'))
    bpy.ops.render.render(write_still=True,scene=s.name)
    print('Image',frame,flush=True)
