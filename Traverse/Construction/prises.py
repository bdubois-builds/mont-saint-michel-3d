"""Positions en mètres. Coordonnées église sauf indication. Azimut vers le nord depuis l’est."""
from espace import *
import math
def point(x,y,z,az,el,f,ex,sh=0):
 return nef(x,y,z),ANG+math.radians(az),math.radians(el),f,ex,sh
vues={
 'Baie':point(-60.7,W,1.46,178,0,25,.03),
 'Portail':point(-43.85,W-.16,1.54,2,1,23,.21,.11),
 'Franchir':point(-36.94,W+.155,1.66,2.25,4,22,.54,.037),
 'Nef':point(-29.62,-.023,1.63,.10,9,18.5,.28,.067),
 'Sanctuaire':point(-4.52,.04,2.24,.5,12,16.2,.18,.093),
 'Retour':point(-32.57,-.80,1.63,181,3,24,.63),
 'Descente':point(N-.045,10.76,1.60,88.,-5.7,19,.37),
 'Voute':point(N+.124,17.90,1.62-DZ,-91,13.1,19,.55),
 'Merveille':point(N,18.98,1.62-DZ,84,1,17,.63),
 'Sud':point(S-.258,-5.98,1.62,-85,2,24,.62),
}
def cadrer(s,nom):
 from math import pi
 camera=s.objects['Traversée • plan-séquence']
 from compo_degre import CAMERAS
 from mathutils import Vector
 if nom in CAMERAS:
  loc,focus,lens,vertical=CAMERAS[nom]
  camera.location=loc;camera.rotation_euler=(Vector(focus)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
  camera.data.lens=lens;camera.data.shift_y=0.
  s.camera=camera
  s.view_settings.exposure={'Gardes':1.25,'Maquettes':.80,'Mâchicoulis':1.35,'Passerelle':.96,'Gaultier':.29,'Belle-Chaise':.88}.get(nom,.5)
  if vertical:s.render.resolution_x,s.render.resolution_y=s.render.resolution_y,s.render.resolution_x
  return
 if nom not in vues:
  camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith(nom))
  s.camera=camera
  s.view_settings.exposure=camera.get('exposition',.68)
  return
 s.camera=camera
 loc,angle,incl,f,ex,sh=vues[nom]
 camera.location=loc;camera.rotation_euler=(math.pi/2+incl,0,angle-math.pi/2)
 camera.data.lens=f;camera.data.shift_y=sh;s.view_settings.exposure=ex
