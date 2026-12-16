"""Visite en prise continue. Du préau au réfectoire dans le repère de la salle des Hôtes et du réfectoire."""
from math import degrees,radians
from mathutils import Vector
import numpy as np,bpy
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
FPS=24
AJOUT=54
N=AJOUT*FPS
def fraction(x):return min(1,max(0,x))
def trace(orig,ht):
    from controle import cadre
    suite=cadre(orig)
    cles=[]
    def cle(t,mat,x,y,z,a,e):
        p=mat@Vector((x,y,z))
        cles.append((t,*p,radians(90+e),0,radians(a)+mat.to_euler().z))
    # Azimuts depuis le nord du repère HT. Le virage se termine juste
    # avant la table centrale, à l’aplomb du point de départ de la visite 26.
    for t,x,y,z,a,e in [
        (0,12.41,-5.61,10.44,48,7),(2.65,12.16,-4.25,10.52,70,6.15),
        (5.15,12.20,-2.84,10.59,41,12.2),(8.2,12.62,-.95,10.51,8.,8.9),
        (10,12.77,.32,10.46,1.,5.),(12.8,12.68,2.075,10.46,-18,6.2),
        (14.6,12.56,2.945,10.43,-54.58,10.7),(16.2,12.81,3.426,10.48,-85,5.4),
        (17.8,13.68,3.495,10.52,-90,1.2),(19.4,14.91,3.499,10.52,-90,1.4),
        (21.9,16.75,3.496,10.51,-90.,4.2),(24.,18.52,3.48,10.54,-89.8,8.5),
        (27.4,21.669,3.41,10.587,-89,15.4),(31.8,26.524,3.61,10.55,-103.9,12.3),
        (34.92,30.132,3.566,10.5,-105,7.26),(38.5,34.24,3.16,10.59,-86,12.8),
        (42.5,38.902,2.37,10.61,-70,14.3),(45.3,41.077,2.10,10.55,-46,11.4),
        (47.49,41.845,2.207,10.48,-16,8.76),(49.65,42.213,2.756,10.49,28.,11.82),
        (51.8,42.303,3.255,10.526,67.,12.23),(53.62,42.106,3.387,10.49,91.1,9.50)]:
        cle(t,ht,x,y,z,a,e)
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
def installer_camera(s,orig,ht):
    s.frame_start=1;s.frame_end=N+orig.frame_end
    s.render.filepath='//Rendus/Visite-Cloitre-'
    o=bpy.data.objects.new('CL • Du cloître à l’Aumônerie',orig.camera.data.copy())
    o.parent=orig.camera.parent;s.collection.objects.link(o);s.camera=o
    xy=trace(orig,ht)
    # Un point linéaire par image. Le flou de mouvement interpole aussi les sous-images.
    o.keyframe_insert(data_path='location',frame=1);o.keyframe_insert(data_path='rotation_euler',frame=1)
    for f in o.animation_data.action.fcurves:
        j=f.array_index+(3 if f.data_path=='rotation_euler' else 0)
        pts=f.keyframe_points;pts.add(len(xy)-1)
        pts.foreach_set('co',np.column_stack((np.arange(1,len(xy)+1),xy[:,j])).astype('f').ravel())
        for pt in pts:pt.interpolation='LINEAR'
        f.update()
    for mark in s.timeline_markers:mark.frame+=N
    for t,n in [(0,'Le préau'),(2.67,'Deux rangs de fûts'),(6,'La frise des écoinçons'),
                (9,'La galerie orientale'),(13,'Les arcatures aveugles'),(16.5,'Face au portail'),
                (18.6,'Entrée de l’arc'),(20.5,'Sous les claveaux'),(22,'Les tables et la croix'),
                (26,'Le chêne du berceau'),(32,'La chaire de lecture'),(39,'Les jours du nord'),
                (46,'Le pignon'),(50,'Les grandes tables')]:
        s.timeline_markers.new(n,frame=1+round(t*FPS))
