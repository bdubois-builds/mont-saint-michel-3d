"""Vérifier la collection de caméras dans une scène Blender vierge, en mémoire."""
import bpy,json
from math import radians,tan
from mathutils import Vector
from pathlib import Path
d=Path(__file__).resolve().parents[1]
with bpy.data.libraries.load(str(d/'Scenes/Travellings.blend'),link=False)as(a,b):
    b.collections=a.collections
scene=bpy.context.scene
scene.collection.children.link(b.collections[0])
cam=next(c for c in b.collections[0].objects if c.type=='CAMERA')
erreurs=[]
for q in json.loads((d/'Mesures/poses.json').read_text()):
    scene.frame_set(q['image'])
    assert (cam.location-Vector(q['oeil'])).length<.0001
    assert abs(cam.data.angle-radians(q['champ']))<.00001
    axe=cam.rotation_quaternion@Vector((0,0,-1))
    visee=Vector(q['base'][2])
    # Mesure au centre de l'image, avec un capteur horizontal.
    erreurs.append((axe-visee).length*768/tan(cam.data.angle/2))
assert len(erreurs)==240 and max(erreurs)<.05
print('240 visées vérifiées. Écart maximal de direction au centre (px)',max(erreurs))
