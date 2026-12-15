"""Inventaire du fichier Blender autonome et des réglages de visibilité."""
import bpy
from pathlib import Path
p=Path(__file__).resolve().parent/'Chevaliers-15s.blend'
bpy.ops.wm.open_mainfile(filepath=str(p),use_scripts=False,load_ui=False)
s=bpy.context.scene
externes=[n for n in bpy.utils.blend_paths(absolute=True,packed=False) if n]
assert not externes and not bpy.data.libraries,externes
print(f'{p.name} • Blender {bpy.app.version_string} • aucune dépendance externe')
print('Moteur',s.render.engine,'•',s.render.resolution_x,'×',s.render.resolution_y,'•',s.render.fps,'images/s')
lampes=[l for l in s.objects if l.type=='LIGHT' and l.data.type=='AREA']
assert not any(o.visible_transmission or o.visible_glossy for o in lampes)
print(len(lampes),'lampes de surface invisibles à travers le verre et dans ses reflets')
for m in bpy.data.materials:
    if 'Verre soufflé' not in m.name:continue
    b=m.node_tree.nodes.get('Principled BSDF')
    print(m.name,'•',', '.join(k+' '+str(round(b.inputs[k].default_value,3)) for k in ('Transmission Weight','IOR','Roughness','Emission Strength')))
for i in (1,144,145,264,265,360):
    s.frame_set(i); print('Image',i,'•',s.camera.name, round(s.camera.data.lens,2),'mm')
print('Durée',(s.frame_end-s.frame_start+1)*s.render.fps_base/s.render.fps,'s')
