"""Visite en prise continue. Altitudes des paliers dans le repère de Saint-Martin."""
from math import degrees,radians
from mathutils import Vector
import numpy as np,bpy
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
FPS=24
AJOUT=76
N=AJOUT*FPS
def fraction(x):return min(1,max(0,x))
def trace(orig,sm,roue):
    from controle import cadre
    suite=cadre(orig)
    cles=[]
    def cle(t,mat,x,y,z,a,e):
        p=mat@Vector((x,y,z))
        cles.append((t,*p,radians(90+e),0,radians(a)+mat.to_euler().z))
    def cp(t,x,y,a,e,z=2.244):cle(t,sm,x,y,z,a,e)
    # Les piles jumelles se séparent par la parallaxe du mouvement oblique.
    for c in [(0,23.258,9.253,87,11),(.61,23.17,9.346,86,11.6),(2.9,21.805,11.812,65,13.2),
        (4.185,20.535,12.31,53,14.7),(5.5,19.113,12.291,52,17.),(7.1,17.293,11.761,76,12.8),(9.4,14.861,10.688,126,6.1),
        (11.7,12.413,10.064,159,11.1),(13.21,12.019,8.537,168,13.4),(15.36,11.896,6.079,137,4.6),
        (16.6,11.338,5.412,98,1.6),(18,10.03,5.342,88,1.1),(20,7.811,5.341,94,1.4),
        (21.6,6.188,5.33,141,1.),(22.7,5.615,4.917,179,1.),(23.95,5.566,3.726,145,-2.),
        (25.26,5.004,3.083,101,-6.)]:cp(*c)
    for t,x,a,e in [(26.43,4.086,90,-12.),(28.11,2.482,96,-13.),(29.53,1.016,128,3.4)]:
        cp(t,x,3.054,a,e,1.458+.76*fraction((x-2.435)/1.3))
    # Retour sur l’abside depuis la nef, puis la porte méridionale du mur ouest.
    for t,x,y,a,e in [(31.1,-.43,2.521,183,10.),(33.21,-1.395,1.22,251,10.1),(35.35,-1.905,.017,269,9.1),
        (37.,-2.224,-.718,272,11.),(38.8,-2.556,-1.341,234,15.),(41.56,-3.132,-2.099,126,5.9),
        (42.49,-3.677,-2.219,96,3.1)]:
        cp(t,x,y,a,e,1.492)
    for t,x,el in [(43.8,-4.873,3.2),(45.05,-5.99,5.),(46.03,-6.855,6.1),(47.42,-8.051,6.4),(49.03,-9.728,6.6)]:
        z=.417*fraction((-x-3.803)/.948)+.145*fraction((-x-5.937)/.282)+.663*fraction((-x-6.505)/1.4)
        cp(t,x,-2.231,90 if t<49 else 64,el,1.446+z)
    for t,x,y,a,e in [(50.43,-10.755,-1.987,18.7,3.5),(51.74,-10.904,-.75,14,1.5),
        (53.34,-10.931,.786,51,-5.),(54.53,-11.373,1.391,77,-9.)]:
        cp(t,x,y,a,e,2.674)
    for t,x,a,e in [(55.32,-11.985,90,-22.),(57.62,-14.,91,-24.4),(60.26,-16.47,93,-19.4),(61.67,-17.617,131,-8.)]:
        cp(t,x,1.467,a,e,1.443+1.225-2.365*fraction((-x-11.84)/4.5))
    for t,x,y,a,e,h in [(62.93,4.817,15.569,175,-1.,1.403),(64.4,4.826,14.093,181,3.,1.414),
        (65.7,4.831,12.735,165,5.6,1.418),(67.08,4.39,11.647,128,9.4,1.46),
        (68.4,3.174,11.575,110,7.,1.45),(69.83,1.617,11.56,117,3.,1.439),
        (70.904,.329,11.575,151,4.8,1.432),(71.43,-.319,11.46,170,5.,1.425),(72.32,-1.365,11.096,204,4.1,1.43),
        (73.18,-2.074,10.865,191,4.8,1.43),(73.99,-2.931,10.799,163,3.9,1.41),(74.94,-3.761,9.789,126,1.7,1.373),
        (75.64,-4.123,9.177,105.8,-.8,1.349)]:
        cle(t,roue,x,y,h,a,e)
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
def installer_camera(s,orig,sm,roue):
    s.frame_start=1;s.frame_end=N+orig.frame_end
    s.render.filepath='//Rendus/Visite-Cryptes-'
    o=bpy.data.objects.new('CR • Des Gros Piliers à l’Aumônerie',orig.camera.data.copy())
    o.parent=orig.camera.parent;s.collection.objects.link(o);s.camera=o
    xy=trace(orig,sm,roue)
    # Un point linéaire par image. Le flou de mouvement interpole aussi les sous-images.
    o.keyframe_insert(data_path='location',frame=1);o.keyframe_insert(data_path='rotation_euler',frame=1)
    for f in o.animation_data.action.fcurves:
        j=f.array_index+(3 if f.data_path=='rotation_euler' else 0)
        pts=f.keyframe_points;pts.add(len(xy)-1)
        pts.foreach_set('co',np.column_stack((np.arange(1,len(xy)+1),xy[:,j])).astype('f').ravel())
        for pt in pts:pt.interpolation='LINEAR'
        f.update()
    for mark in s.timeline_markers:mark.frame+=N
    for t,n in [(0,'Gros Piliers'),(8,'Les deux colonnes'),(16,'Vers le coude sud'),(26,'Cinq marches'),
                (29,'Saint-Martin'),(35,'Le chevet'),(42,'Sortie ouest'),(48,'Palier haut'),(55,'Descente restituée'),(65,'Salle de la Roue'),(70,'Le treuil')]:
        s.timeline_markers.new(n,frame=1+round(t*FPS))

