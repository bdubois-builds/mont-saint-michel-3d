"""Visite en prise continue. Altitudes des paliers dans le repère de la salle des Hôtes et du réfectoire."""
from math import degrees,radians
from mathutils import Vector
import numpy as np,bpy
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
FPS=24
AJOUT=92
N=AJOUT*FPS
def fraction(x):return min(1,max(0,x))
def trace(orig,ht):
    from controle import cadre
    suite=cadre(orig)
    cles=[]
    def cle(t,mat,x,y,z,a,e):
        p=mat@Vector((x,y,z))
        cles.append((t,*p,radians(90+e),0,radians(a)+mat.to_euler().z))
    # Repère HT, niveau des dalles des Hôtes à zéro. Chaque volée est
    # interpolée selon sa pente, sans secousse à chaque contremarche.
    for t,x,y,a,e in [
        (0,41.98,3.39,91.5,9.3),(3,38.95,3.47,98.5,15.2),
        (6,35.37,3.92,107.4,18.1),(9,31.45,4.31,96.3,11.2),
        (12,27.53,4.12,87.5,5.4),(15,23.82,3.46,106.3,6.5),
        (17.6,21.01,2.83,132.2,4.8),(19.7,19.48,1.59,167.6,2.7),
        (21.4,19.12,-.13,180,4.3),(23.6,19.11,-2.39,180.,4.1),
        (24.76,19.12,-3.54,191.,2.7),(26.28,19.68,-4.53,235.,-3.9),
        (27.72,21.,-4.66,267.,-8.6),(30.11,23.52,-4.65,270.,-15.9)]:
        cle(t,ht,x,y,10.49,a,e)
    for t,x,e,a in [(31.62,24.86,-18.4,270.),(34.,26.95,-18.2,270.),
                     (36.25,28.92,-11.,269.),(37.42,29.93,-1.4,257.)]:
        cle(t,ht,x,-4.646,7.04+3.45*fraction((29.985-x)/6.2),a,e)
    for t,x,y,a,e in [(38.57,30.691,-4.95,228.,4.9),(39.88,30.899,-5.823,184.,1.1),
                      (41.32,30.842,-6.92,142.,-5.1),(42.78,30.057,-7.41,103.,-12.2)]:
        cle(t,ht,x,y,7.04,a,e)
    for t,x,a,e in [(43.92,29.173,90.1,-17.5),(46.24,27.184,90.,-18.9),
                    (48.66,25.08,90.,-13.6),(49.77,24.137,85.2,-6.7)]:
        cle(t,ht,x,-7.378,3.93+3.11*fraction((x-24.095)/5.58),a,e)
    for t,x,y,a,e in [(51.28,23.18,-6.991,46.12,3.6),(52.37,23.11,-6.025,9.1,2.3),
                      (53.55,23.11,-4.886,.5,-8.8)]:
        cle(t,ht,x,y,3.93,a,e)
    for t,y,e in [(54.99,-3.681,-14.7),(56.92,-2.077,-12.1),(58.72,-.52,-3.7),(59.72,.392,6.53)]:
        cle(t,ht,23.11,y,1.488+2.44*fraction((.444-y)/5.14),0.,e)
    for t,x,y,a,e in [
        (61.17,23.427,1.46,-23.,12.1),(63.3,25.672,1.639,-70.4,12.3),
        (66.2,29.39,1.42,-89.5,12.8),(69.5,33.72,1.463,-85.3,16.4),
        (72.78,37.98,1.775,-77.,13.3),(76,41.707,1.737,-58.,10.35),
        (78.16,43.248,3.504,-43.,14.6),(80.37,44.71,5.62,-65.4,13.4),
        (83.1,47.563,6.047,-61.7,7.4),(85,49.129,6.461,-27.,10.2),
        (87.1,49.966,6.923,34.5,19.1),(89.72,50.036,6.908,105.1,12.6),
        (91.52,49.712,6.594,125.31,8.14)]:
        cle(t,ht,x,y,1.488,a,e)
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
    s.render.filepath='//Rendus/Visite-Refectoire-'
    o=bpy.data.objects.new('RF • Du réfectoire à l’Aumônerie',orig.camera.data.copy())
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
    for t,n in [(0,'Le réfectoire'),(6,'Chêne et grisaille'),(15,'La travée ouest'),(21,'Le portail sud'),
                (27,'Le palier haut'),(30,'Vingt marches'),(39,'Le jour du retour'),(43,'Dix-huit marches'),
                (51,'Le palier du bas-chœur'),(54,'Quatorze marches'),(60,'Le seuil des Hôtes'),
                (67,'Le vaisseau sud'),(78,'Entre deux colonnes'),(85,'Retour vers les cheminées')]:
        s.timeline_markers.new(n,frame=1+round(t*FPS))
