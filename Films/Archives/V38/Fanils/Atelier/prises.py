from mathutils import Vector
from math import radians
import bpy, math
from ouvrage import monde
vues={
 'Arrivee':((27.,-26.2,7.1),(1.8,3.3,16.1),21.,False),
 'Arc':((19.55,-9.55,6.9),(10.1,3.5,10.7),29.,False),
 'Couchant':((31.,-22.,7.9),(3.5,3.3,16.35),22.,True),
 'Aile':((-6.,-18.5,10.2),(-.4,3.4,13.4),32.,False),
 'Retour':((45.,-20.,8.6),(10.,7.8,15.2),28.,False),
 'Ardoise':((26.,-10.,18.),(9.9,5.4,20.95),28.,True),
 'Cour':((-4.,16.5,13.1),(6.,14.,15.),22.,False)}
def vise(s,nom,collection):
    A,B,f,couchant=vues[nom]
    cam=bpy.data.cameras.new('Les Fanils • '+nom)
    cam.sensor_fit='HORIZONTAL';cam.lens=f;cam.clip_start=.055;cam.clip_end=50000.
    ob=bpy.data.objects.new(cam.name,cam)
    collection.objects.link(ob);ob.location=monde(A)
    ob.rotation_euler=(Vector(monde(B))-ob.location).to_track_quat('-Z','Y').to_euler()
    return ob
def soleil(s,nom):
    couchant=vues[nom][3]
    soleil=next(o for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN' and o.name.startswith('Soleil • sud-est'))
    vect=Vector((1.,.098,-.257) if couchant else (1.,.43,-.78)).normalized()
    soleil.rotation_euler=vect.to_track_quat('-Z','Y').to_euler()
    soleil.data.energy=7.3 if couchant else 2.5
    soleil.data.color=(1.,.48,.215)if couchant else (1.,.946,.854)
    soleil.data.angle=radians(1.7 if couchant else 5.5)
    s.view_settings.exposure=-.09 if couchant else .23
    return dict(ensoleillement=list(soleil.data.color),energie=soleil.data.energy,angle=soleil.data.angle,rayon=list(vect),exposition=s.view_settings.exposure)
