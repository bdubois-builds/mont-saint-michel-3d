"""Vues de contrôle dans le décor principal. Les paramètres du fichier restent intacts."""
from pathlib import Path
import bpy
from mathutils import Vector as V
P=Path(__file__).resolve().parent
if not globals().get('master_ouvert',False):
    bpy.ops.wm.open_mainfile(filepath=str(P/'Mont-Saint-Michel-Master.blend'),use_scripts=False,load_ui=True)
s=bpy.context.scene
assert s.name.startswith('00 ')
bpy.context.view_layer.update()
T=s.objects['SM • Repère du transept sud'].matrix_world.inverted()
# Ne pas charger en mémoire de rendu la baie entière, le bourg et les bosquets.
# Conserver les objets dont la boîte croise la crypte ou son voisinage immédiat.
lo=(-12,-8,-3);hi=(12,8,11)
nb=0
for o in s.objects:
    if o.type in ('MESH','CURVE','CURVES','FONT') and not o.hide_render:
        mat=T@o.matrix_world
        coords=[mat@V(p) for p in o.bound_box]
        if any(max(c[i] for c in coords)<lo[i] or min(c[i] for c in coords)>hi[i] for i in range(3)):
            o.hide_render=True
        else:nb+=1
print('Volume local avec décor, éléments conservés',nb,flush=True)
s.render.resolution_x=672;s.render.resolution_y=420;s.render.resolution_percentage=100
s.render.use_motion_blur=False;s.render.use_border=False;s.render.use_persistent_data=True
s.render.use_compositing=False;s.render.use_sequencer=False
s.render.image_settings.file_format='JPEG';s.render.image_settings.color_depth='8';s.render.image_settings.quality=96
s.cycles.samples=8;s.cycles.adaptive_min_samples=6;s.cycles.use_denoising=True
s.cycles.denoiser='OPENIMAGEDENOISE'
for k in (4,1,6,10):
    s.camera=next(o for o in s.objects if o.name.startswith('SM %02d •'%k))
    s.render.filepath=str(P/('Raccord-%02d.jpg'%k))
    bpy.ops.render.render(write_still=True,scene=s.name)
    print('Illustration du raccord',s.camera.name,flush=True)

