"""Six extraits Cycles aux deux bouts des plans de caméra."""
from pathlib import Path
import bpy
d=Path(__file__).resolve().parent.parent
bpy.ops.wm.open_mainfile(filepath=str(d/'Promenoir-des-moines.blend'),load_ui=True,use_scripts=False)
s=bpy.data.scenes['Promenoir • Parcours 15 s']
bpy.context.window.scene=s;bpy.context.view_layer.update()
s.render.resolution_percentage=25;s.cycles.samples=6
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96
s.cycles.diffuse_bounces=2;s.cycles.adaptive_min_samples=3
for i in [1,144,145,240,241,360]:
    s.frame_set(i);s.render.filepath=str(d/'Cadrages'/f'Image-{i:03d}.jpg')
    bpy.ops.render.render(write_still=True,scene=s.name)
