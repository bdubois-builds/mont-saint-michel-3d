"""Un seul mouvement du promenoir à la galerie. Échantillonné en temps réel à 24 images/s."""
from escaliers import *
from math import radians
DUREE=32
NB=24*DUREE
NOM_PLAN='18 • Aquilon • Traversée 32 s'
def souple(a,b,q):
    t=min(1.,max(0.,(q-a)/(b-a)))
    return t*t*(3.-2.*t)
def variation(x,pts):
    for (p,v),(q,w) in zip(pts,pts[1:]):
        if x<=q:return v+(w-v)*souple(p,q,x)
    return pts[-1][1]
def cadre(i):
    t=(i-1)/(NB-1)
    # Entrée et arrêt amortis sur les huit premiers et derniers pour cent.
    d=.079
    k=(t*t/(2*d) if t<d else (t-.5*d if t<=1-d else (1-d)-(1-t)**2/(2*d)))/(1-d)
    x=24.597-27.91*k
    y=variation(x,[(-3.32,-1.411),(-1.41,-1.678),(2.713,-1.662),(6.58,-1.374),(10.03,-1.697),(14.,-1.964),(17.62,-2.156),(21.876,-2.167),(24.597,-1.473)])
    # La caméra glisse sur l'enveloppe des nez de marche, sans saut de hauteur.
    z=sum(solmarche(x+.045*j)*(10-abs(j)) for j in range(-9,10))/100
    z+=variation(x,[(-3.2,1.446),(-.1,1.403),(3.87,1.467),(7.7,1.579),(11.322,1.488),(15.14,1.436),(18.1,1.356),(22.2,1.481),(24.6,1.629)])
    az=variation(x,[(-3.31,-82.),(-2.12,-15.),(-1.16,0.),(3.271,1.),(7.15,-14.),(10.986,-18.1),(14.139,-8.7),(16.991,-3.12),(20.,-.9),(22.31,.61),(24.6,-6.8)])
    el=variation(x,[(-3.31,5.),(-1.531,1.1),(.063,-9.4),(2.724,-22.2),(3.837,-13.5),(6.481,6.1),(8.767,10.7),(11.853,2.35),(14.782,-13.2),(17.237,-18.),(18.754,-26.),(21.868,-30.),(24.597,-9.131)])
    return (x,y,z),(radians(90+el),0,radians(90+az))
def creer(s,rep):
    f=s.copy();f.name=NOM_PLAN;f.use_fake_user=True
    f.frame_start=1;f.frame_end=NB;f.render.fps=24;f.render.fps_base=1.
    f.render.resolution_x=2560;f.render.resolution_y=1440;f.render.filepath='//Rendus/Traversee-'
    f.render.use_motion_blur=True;f.render.motion_blur_shutter=.365
    m=bpy.data.cameras.new('AQ • Du promenoir à la porte basse')
    m.lens=18.8;m.sensor_width=36;m.clip_start=.023;m.clip_end=512;m.display_size=.216
    c=bpy.data.objects.new(m.name,m);f.collection.objects.link(c);c.parent=rep;f.camera=c
    for i in range(1,NB+1):
        c.location,c.rotation_euler=cadre(i)
        for prop in ('location','rotation_euler'):c.keyframe_insert(data_path=prop,frame=i)
    for curve in c.animation_data.action.fcurves:
        for pt in curve.keyframe_points:pt.interpolation='LINEAR'
    for x,n in [(24.6,'Promenoir'),(21.82,'Trémie'),(17.96,'Sous le dallage'),(13.84,'Repos'),(10.364,'Les deux nefs'),(3.4,'Porte basse'),(0.,'Seuil occidental'),(-2.082,'Galerie • restitution')]:
        i=next(i for i in range(1,NB+1) if cadre(i)[0][0]<=x)
        f.timeline_markers.new(n,frame=i)
    f.frame_set(1)

