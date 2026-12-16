"""Visite en prise continue. Altitudes des paliers dans le repère de la salle des Hôtes et de Saint-Martin."""
from math import degrees,radians
from mathutils import Vector
import numpy as np,bpy
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
FPS=24
AJOUT=66
N=AJOUT*FPS
def fraction(x):return min(1,max(0,x))
def trace(orig,sm,ht):
    from controle import cadre
    suite=cadre(orig)
    cles=[]
    def cle(t,mat,x,y,z,a,e):
        p=mat@Vector((x,y,z))
        cles.append((t,*p,radians(90+e),0,radians(a)+mat.to_euler().z))
    # Aller du revers oriental à la première des deux volées jumelles.
    for t,x,y,a,e in [(0,49.59,6.49,125.4,8.15),(2.23,48.23,5.596,135.4,6.4),
        (4.65,45.71,4.44,130,9.4),(6.94,43.34,3.251,118,13.35),(9.03,41.43,1.724,93.45,11.2),
        (11.42,38.722,1.243,76.46,10.63),(13.84,36.03,1.371,63.89,14.1),
        (16.03,33.71,2.761,54.6,18.27),(17.86,32.79,4.711,69.3,16.64),
        (20.16,30.37,5.693,97.62,10.08),(22.9,27.224,6.065,116.12,10.86),
        (25.17,24.678,6.432,157.6,11.5),(26.72,23.33,6.004,189.1,10.6),
        (28.42,21.573,5.064,189,9.6),(30.187,20.477,2.793,176.2,6.3),
        (31.56,20.412,1.174,179.95,6.4)]:
        cle(t,ht,x,y,1.488,a,e)
    for t,y,a,e in [(32.58,.304,180,9.84),(33.95,-.864,180,11.2),(35.65,-2.277,179.77,14.2),
        (37.75,-4.136,179.63,11.4),(38.78,-4.992,182,5.6),(40.3,-6.496,199,5.4),
        (41.5,-7.632,191,6.36),(42.8,-8.834,188.4,7.9)]:
        cle(t,ht,20.40,y,1.508+2.439*fraction((.438-y)/5.14),a,e)
    for t,x,y,a,e in [(44.32,11.786,28.113,176.1,6.88),(46.17,11.997,26.11,181.69,6.25),
        (47.36,12.076,24.715,196.6,8.12),(49.23,12.077,22.441,205.98,12.69),
        (50.92,12.312,20.419,229.76,14.12),(52.4,13.65,19.759,247.66,14.57),
        (54.34,15.976,19.667,257.3,13.51),(56.54,18.756,19.257,228.1,11.85),
        (58.23,20.613,18.112,210.,12.),(59.73,21.99,16.592,186.,11.45),
        (61.27,22.457,14.416,144.,10.55),(62.52,22.563,12.706,116.5,9.8),
        (63.75,22.673,11.179,101.93,9.3),(65,22.962,9.847,91.77,10.1),(65.69,23.211,9.327,87.24,10.9)]:
        cle(t,sm,x,y,2.244,a,e)
    pts=np.array(cles+[(AJOUT+i/FPS,*suite[i]) for i in (0,4,12,24,36)])
    f=PchipInterpolator(pts[:,0],pts[:,1:],axis=0)
    p=f(np.arange(N+32)/FPS)
    p[N:]=suite[:32]
    for sl,d in [(slice(0,3),3.55),(slice(3,6),7.3)]:
        q=gaussian_filter1d(p[:,sl],d,axis=0,mode='nearest')
        # Le fondu de dérivée se termine avant le début de la scène existante.
        alpha=np.clip(np.arange(N,0,-1)/17.,0,1)[:,None]
        p[:N,sl]=alpha*q[:N]+(1-alpha)*p[:N,sl]
    return np.concatenate([p[:N],suite])
def installer_camera(s,orig,sm,ht):
    s.frame_start=1;s.frame_end=N+orig.frame_end
    s.render.filepath='//Rendus/Visite-Hotes-'
    o=bpy.data.objects.new('HT • Des Hôtes à l’Aumônerie',orig.camera.data.copy())
    o.parent=orig.camera.parent;s.collection.objects.link(o);s.camera=o
    xy=trace(orig,sm,ht)
    # Un point linéaire par image. Le flou de mouvement interpole aussi les sous-images.
    o.keyframe_insert(data_path='location',frame=1);o.keyframe_insert(data_path='rotation_euler',frame=1)
    for f in o.animation_data.action.fcurves:
        j=f.array_index+(3 if f.data_path=='rotation_euler' else 0)
        pts=f.keyframe_points;pts.add(len(xy)-1)
        pts.foreach_set('co',np.column_stack((np.arange(1,len(xy)+1),xy[:,j])).astype('f').ravel())
        for pt in pts:pt.interpolation='LINEAR'
        f.update()
    for mark in s.timeline_markers:mark.frame+=N
    for t,n in [(0,'Salle des Hôtes'),(6,'Les lancettes du midi'),(15,'Croisée des vaisseaux'),(23,'Les foyers'),
                (29,'Les volées jumelles'),(32.58,'Première marche'),(39,'Le palier'),(43,'Deux doubleaux'),
                (47.4,'La porte nord du bas-chœur'),(52,'Entre les colonnes'),(58,'Au bord du déambulatoire')]:
        s.timeline_markers.new(n,frame=1+round(t*FPS))
