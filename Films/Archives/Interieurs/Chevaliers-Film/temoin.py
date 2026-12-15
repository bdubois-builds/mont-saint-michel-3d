"""Témoin de transmission sur l'image 80, avant traitement du film."""
from pathlib import Path
dossier=Path(__file__).resolve().parent
import bpy,sys
bpy.ops.wm.open_mainfile(filepath=str(dossier/'Chevaliers-15s.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene
s.frame_set(80)
s.render.resolution_percentage=70;s.cycles.samples=14;s.cycles.adaptive_min_samples=4
s.render.image_settings.color_depth='8';s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=97
s.render.use_border=True;s.render.use_crop_to_border=True
s.render.border_min_x=.3125;s.render.border_max_x=.58;s.render.border_min_y=.19;s.render.border_max_y=.90
l=next(o for o in s.objects if o.type=='LIGHT' and o.name.startswith('Ouest • Grand jour') and o.data.size>2.)
print(l.name, l.location, flush=True)
assert not l.visible_transmission
for i,n in [(False,'apres'),(True,'avant')]:
 l.visible_transmission=i
 s.render.filepath=str(dossier/'Controles'/(n+'.jpg'))
 bpy.ops.render.render(write_still=True)
