"""Six photogrammes issus des trois mouvements de la scène 17 du master."""
import bpy,sys
from pathlib import Path
p=Path(__file__).resolve().parents[1]
master=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else p.parent/'Mont-Saint-Michel-Notre-Dame.blend'
bpy.ops.wm.open_mainfile(filepath=str(master),load_ui=False,use_scripts=False)
s=bpy.data.scenes['17 • Notre-Dame-sous-Terre • 15 s']
bpy.context.window.scene=s
s.render.resolution_x=800;s.render.resolution_y=335;s.render.resolution_percentage=100
s.render.image_settings.file_format='JPEG';s.render.image_settings.color_depth='8';s.render.image_settings.quality=97
s.cycles.samples=10;s.cycles.adaptive_min_samples=6;s.cycles.max_bounces=8
s.render.use_persistent_data=True;s.render.threads_mode='FIXED';s.render.threads=3
for i,k in [(0,72),(1,150),(1,192),(1,232),(2,300),(2,360)]:
    if len(sys.argv)>2 and str(k) not in sys.argv[2:]:continue
    s.frame_set(k)
    print('Repère',k,s.camera.name,flush=True)
    assert s.camera==sorted(s.timeline_markers,key=lambda j:j.frame)[i].camera
    s.render.filepath=str(p/'Rendus'/('Parcours-%03d.jpg'%k))
    bpy.ops.render.render(write_still=True,scene=s.name)
