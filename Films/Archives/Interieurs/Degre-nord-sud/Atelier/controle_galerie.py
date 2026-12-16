"""Vérifie la scène autonome et les dix points de vue après réouverture."""
from pathlib import Path
import bpy,sys
from collections import Counter
d=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(Path(sys.argv[1] if len(sys.argv)>1 else d/'Galerie-nord-sud.blend').resolve()),load_ui=True,use_scripts=False)
s=bpy.context.scene
print('Blender',bpy.app.version_string,s.name)
assert len(bpy.data.scenes)==1 and s.name.startswith('21 •') and s.camera
print('Bibliothèques externes',len(bpy.data.libraries))
assert not bpy.data.libraries and not any(q.is_missing for q in bpy.data.user_map())
objets=Counter(o.type for o in s.objects)
print('Objets',dict(objets))
me=[o for o in s.objects if o.type=='MESH']
assert objets['CAMERA']==10 and objets['LIGHT']>0
for o in me:
    assert o.data.polygons and o.data.materials and all(o.data.materials)
    assert not o.data.validate(verbose=False,clean_customdata=False),o.name
print(sum(len(o.data.polygons) for o in me),'faces avant modificateurs. Maillages valides.')
for o in sorted([o for o in s.objects if o.type=='CAMERA'],key=lambda k:k.name):print(o.name,round(o.data.lens,2),'mm')
print('Cycles',s.cycles.samples,s.view_settings.view_transform,s.render.resolution_x,'×',s.render.resolution_y)

