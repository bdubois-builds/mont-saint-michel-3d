"""Contrechamp photographique. Position ajustée sur des repères à hauteur d’œil."""
import bpy,json
from repere import D,T
from mathutils import Vector,Matrix

def poser(sc):
    v=json.loads((D/'Mesures/repere.json').read_text())
    sc.render.resolution_y=round(sc.render.resolution_x*.75)
    cam=sc.camera
    cam.location=v['position']
    cam.rotation_euler=Matrix(v['rotation']).to_euler()
    cam.data.lens=v['focale']
    cam.data.sensor_width=36
    sc.view_settings.exposure=.55
    ob=next(o for o in sc.objects if o.type=='LIGHT' and o.data.type=='SUN')
    ob.rotation_euler=Vector(T@[-.49,1.,-1.19]).to_track_quat('-Z','Y').to_euler()
    ob.data.energy=6.38
    ob.data.angle=.031
    ob.data.color=(1.,.952,.883)
    return v

