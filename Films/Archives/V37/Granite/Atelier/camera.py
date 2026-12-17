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
    erreurs.append((axe-visee).length*1920/tan(cam.data.angle/2))
assert len(erreurs)==240 and max(erreurs)<.05
print('240 visées vérifiées. Écart maximal de direction au centre (px)',max(erreurs))
plan=json.loads((d/'Mesures/apres.json').read_text())['camera']
with bpy.data.libraries.load(str(d/'Scenes/E03.blend'),link=False)as(a,b):
    b.objects=a.objects
vue=next(o for o in b.objects if o.type=='CAMERA')
assert (vue.location-Vector(plan['position'])).length<.00001
direction=(Vector(plan['cible'])-vue.location).normalized()
angle=vue.rotation_quaternion@Vector((0,0,-1))
assert vue.data.sensor_fit=='VERTICAL' and abs(vue.data.angle_y-plan['vertical'])<1e-6
err=(angle-direction).length*1920/tan(vue.data.angle_y/2)
assert err<.05
print('Erreur de pointage de la vue E03 (px)',err)
