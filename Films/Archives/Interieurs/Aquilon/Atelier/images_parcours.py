"""Photogrammes du parcours continu et des deux autres liaisons éclairées."""
import sys,bpy
from pathlib import Path
base=Path(__file__).resolve().parents[1]
f=Path(sys.argv[1]).resolve()
bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)
ids=sys.argv[2:] or ['18','19','20']
for no,frames in [('18',[25,95,164,224,289,361,466,562,651,744]),('19',[5,97,205]),('20',[5,121,234])]:
    if no not in ids:continue
    s=next(s for s in bpy.data.scenes if s.name.startswith(no+' ') and not s.name.endswith('Vues'))
    bpy.context.window.scene=s
    s.render.resolution_x=512;s.render.resolution_y=288;s.render.resolution_percentage=100
    s.render.image_settings.file_format='JPEG';s.render.image_settings.color_depth='8';s.render.image_settings.quality=94
    s.cycles.samples=4;s.cycles.adaptive_min_samples=4;s.cycles.max_bounces=7;s.render.use_motion_blur=False
    s.render.use_persistent_data=True;s.render.threads_mode='FIXED';s.render.threads=4
    for i in frames:
        if len(ids)>1 and ids[1].startswith('+') and i not in [int(k) for k in ids[1:]]:continue
        s.frame_set(i)
        print('Pose',no,i,s.camera.name,flush=True)
        s.render.filepath=str(base/'Rendus'/('Passage-%s-%03d.jpg'%(no,i)))
        bpy.ops.render.render(write_still=True,scene=s.name)
    s.render.use_persistent_data=False
