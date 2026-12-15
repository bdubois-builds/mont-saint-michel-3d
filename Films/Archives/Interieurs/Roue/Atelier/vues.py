"""Blender 4.5 -P vues.py -- largeur echantillons sortie numeros_de_vues"""
import sys,bpy
from pathlib import Path
P=Path(__file__).resolve().parent.parent
args=sys.argv[sys.argv.index('--')+1:]
W,samples=map(int,args[:2])
out=Path(args[2]).resolve()
out.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.open_mainfile(filepath=str(P/'Salle-de-la-Roue.blend'),load_ui=False,use_scripts=False)
s=bpy.data.scenes['La salle de la Roue'];s.render.resolution_x=W;s.render.resolution_y=round(.625*W)
s.cycles.samples=samples;s.cycles.diffuse_bounces=3 if samples>=10 else 2
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=97
s.render.use_persistent_data=True
for k in map(int,args[3:]):
    s.render.resolution_y=round((1.4 if k in (11,12) else .625)*W)
    s.camera=next(o for o in s.objects if o.name.startswith(f'R. {k:02d} '))
    s.render.filepath=str(out/f'Vue-{k:02d}.jpg')
    bpy.ops.render.render(write_still=True)
