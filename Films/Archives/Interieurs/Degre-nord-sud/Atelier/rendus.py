"""Épreuves de la salle et photogrammes des parcours. Blender 4.5."""
from pathlib import Path
import bpy,sys
f,d,w,n,*v=sys.argv[1:];d=Path(d).resolve();d.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.open_mainfile(filepath=str(Path(f).resolve()),load_ui=False,use_scripts=False)
for nm in v:
    seq='-' in nm
    s=next(k for k in bpy.data.scenes if k.name.startswith((nm.split('-')[0] if seq else '21')+' •'))
    bpy.context.window.scene=s
    if seq:s.frame_set(int(nm.split('-')[1]))
    else:s.camera=next(o for o in s.objects if o.name.startswith('NS %02d '%int(nm)))
    s.render.resolution_x=int(w);s.render.resolution_y=round(int(w)*(.5625 if seq else .625));s.render.resolution_percentage=100
    s.render.image_settings.file_format='JPEG';s.render.image_settings.color_depth='8';s.render.image_settings.quality=94
    s.cycles.samples=int(n);s.cycles.adaptive_min_samples=min(12,int(n));s.cycles.max_bounces=7;s.cycles.diffuse_bounces=4
    s.render.use_motion_blur=False;s.render.use_persistent_data=True;s.render.threads_mode='FIXED';s.render.threads=4
    fname=('Film-'+nm if seq else 'Vue-%02d'%int(nm))+'.jpg'
    s.render.filepath=str(d/fname)
    bpy.ops.render.render(write_still=True,scene=s.name)

