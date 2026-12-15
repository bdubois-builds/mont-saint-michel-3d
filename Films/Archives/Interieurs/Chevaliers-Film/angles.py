"""Contre-épreuves du nouvel éclairage sur les angles de la salle d'origine."""
from pathlib import Path
import bpy
racine=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(racine/'Chevaliers-15s.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene;s.timeline_markers.clear()
r=s.render;r.resolution_x=1200;r.resolution_y=750
s.cycles.samples=14;s.cycles.adaptive_min_samples=6;s.cycles.device='CPU'
r.image_settings.color_depth='8';r.image_settings.file_format='JPEG';r.image_settings.quality=96
r.use_motion_blur=False
D=racine/'Controles'
D.mkdir(exist_ok=True)
for i in (1,13,9):
    s.camera=next(o for o in s.objects if o.name.startswith(f'Ch. {i:02d} •'))
    r.filepath=str(D/f'Verrieres-{i:02d}.jpg')
    bpy.ops.render.render(write_still=True)
