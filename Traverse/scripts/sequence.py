"""Un seul mouvement sans coupe, de la baie au chœur et retour."""
from espace import *
from math import pi,sin,cos,radians,exp
FPS=20
TOTAL=86
FRAMES=FPS*TOTAL+1
def smooth(t):
 t=max(0,min(1,t))
 return t*t*(3-2*t)
def marche(t,a=36):
 if t<=0:return 0.
 if t>=a:return 1.
 k=2
 if t<k:return t*t/(2*k*(a-k))
 if t>a-k:return 1-marche(a-t,a)
 return (t-k/2)/(a-k)
def pose(t):
 prog=marche(t-5)-marche(t-49)
 x=-61.64+59.98*prog
 u=(x+35.09)/4.8
 y=W*(1.-smooth(u))
 z=-.107+.106*smooth((x+54)/21)
 z+= -.843*(1-smooth((x+58.94)/3.54))+.066*exp(-((x+36.14)/.515)**2)+.53*smooth((x+13.37)/1.92)
 turn=smooth((t-43.3)/5.95)
 az=180*(1.-smooth((t-.8)/4.70))-180*turn+2.25*exp(-((x+33.9)/3.56)**2)
 pitch=0.42+11.1*exp(-((x+52)/8.4)**2)*(1.-turn)+8.84*smooth((x+35.5)/6.2)+17.59*exp(-((x+2.96)/6.2)**2)*(1-turn)
 pitch+=12*smooth((t-40)/3.32)*(1-turn)
 # Acclimatation en continu, même profil dans les deux sens.
 ex=.025+.288*smooth((x+38.21)/5.97)-.125*smooth((x+12.31)/9)+.067*turn
 f=21.65-4.28*smooth((x+26)/22)
 return nef(x,y,z+1.63),radians(az)+ANG,radians(pitch),f,ex
def placer(s,i):
 cam=s.camera
 p,a,t,f,ex=pose((i-1)/FPS)
 cam.location=p
 cam.rotation_euler=(pi/2+t,0,a-pi/2)
 cam.data.lens=f
 cam.data.shift_y=.035
 s.view_settings.exposure=ex
def construire(s):
 s.frame_start=1;s.frame_end=FRAMES;s.render.fps=FPS
 cam=s.camera
 for i in range(1,FRAMES+1,2):
  placer(s,i)
  cam.keyframe_insert('location',frame=i)
  cam.keyframe_insert('rotation_euler',frame=i)
  cam.data.keyframe_insert('lens',frame=i)
  s.view_settings.keyframe_insert('exposure',frame=i)
 for i,k in [(1,"La baie"),(111,"Parvis"),(410,"Le seuil"),(605,"Nef"),(840,"Croisée"),(1000,"Retour"),(1410,"Vers le large")]:
  s.timeline_markers.new(k,frame=i)
 s.frame_set(403)
