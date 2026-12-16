"""Trajectoire de visite en coordonnées des Chevaliers, z relatif au dallage haut."""
import bpy
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from reperes import *
FPS=24
DUREE=212
def echantillons(s):
    fs=sorted([f for f in s.camera.animation_data.action.fcurves if f.data_path in ('location','rotation_euler')],key=lambda f:(f.data_path,f.array_index))
    assert len(fs)==6
    def origine(i):
        x,y,z,a,_,u=[f.evaluate(i+1) for f in fs]
        return (*pm(x,y),z,degrees(u+ANGLE),degrees(a)-90.)
    cles=[]
    def cle(t,x,y,z,a,b):cles.append([t,x,y,z,a,b])
    for i in (59,60,61,62):cle(i,*origine(i*24))
    for t,x,y,az,el in [(64,8.78,-1.5,-82,9),(66.,11.49,-1.281,-76.,5.7),(68.29,14.387,.19,-73.,4.4),(70.32,17.11,1.465,-85.,4.3),
            (73.38,21.367,1.634,-92.,1.32),(76.12,24.891,1.505,-90,.84),(78.,26.87,1.617,-90.,1.11),(79.8,28.97,1.69,-81.,2.1)]:
        cle(t,*pm(x,y),1.497,az+degrees(ANGLE),el)
    cle(81.19,-23.211,-26.482,1.498,-48,3.2)
    cle(82.33,-22.321,-26.262,1.482,-19,7.1)
    cle(83.6,-22.097,-25.19,1.487,-2,8.7)
    for tt,y,az,el in [(84.38,-24.62,.83,7.2),(85.62,-23.714,-.05,7.9),(86.22,-23.292,-2.,9.2),
                    (88.35,-21.68,4.,7.7),(89.21,-21.013,9.,2.1),(90.44,-20.086,4.,-.42)]:
        cle(tt,AX,y,sol(y)+1.478,az,el)
    cle(91.7,-22.595,-19.104,SEUIL+1.469,-18.,-.19)
    cle(92.93,-22.664,-18.603,SEUIL+1.462,-57.,-10.)
    for t,x,a,e in [(94.,-22.347,-88.,-35.),(95.64,-21.243,-94.,-33.),(97.33,-19.979,-86.,-14.6),(98.4,-19.073,-69.,-5.)]:
        cle(t,x,-18.556,1.459+SEUIL*fraction((-19.54+.145-x)/2.9),a,e)
    for t,x,y,az,el in [(99.4,-18.737,-18.307,-39.,5.),(100.8,-18.734,-17.144,-13.,11.6),(102.82,-18.387,-14.873,-17.,14.),
       (104.3,-18.399,-13.075,1.,10.),(106.4,-18.15,-10.36,33.,5.),(109.07,-20.036,-8.168,58.,9.4),(111.77,-23.536,-7.735,55.,11.2),
       (114.,-25.083,-5.743,22.,4.7),(115.22,-25.292,-4.535,40.,2.),(116.68,-26.36,-4.039,77.,.6),(117.72,-27.216,-4.012,87.,-1.1),
       (119.26,-28.536,-4.003,74.,-4.),(120.54,-29.306,-3.391,57.,-6.2),(121.46,-29.90,-2.852,76.,-8.)]:
        cle(t,x,y,1.497,az,el)
    # Demi-tours d'entrée et de sortie inclus dans l'interpolation. Les angles
    # restent continus au franchissement des tours complets, sans tour parasite.
    def hel(t,q,a,e,r=.819):
        cle(t,*pol(q,r),hauteur(q)+1.437,a,e)
    hel(122.751,6*pi-.128,102.,-24.6,.924)
    for i in range(121):
        a=FIN-(FIN-DELTA)*i/120
        k=min(fraction(i/10),fraction((120-i)/9))
        hel(124.133+i/120*34.2,a,degrees(a)-960.-22.*k,-36.-14.4*k+4.7*sin(a-.611),.817+.022*cos(a))
    hel(159.46,.098,-899.,-27.5,.906)
    for t,x,y,z,a,e in [(160.42,-29.817,-2.903,BAS,-863,-9.8),(161.59,-29.109,-3.414,BAS,-838.,-11.6),(162.61,-28.462,-3.655,BAS,-817.,-17.)]:
        cle(t,x,y,z+1.427,a,e)
    for t,x,a,e in [(163.06,-28.185,-812.,-16.),(164.04,-27.432,-810.,-9.),(165.29,-26.279,-817.,3.)]:
        cle(t,x,-3.652,CELL+1.414+.745*fraction((-27.134+.133-x)/1.325),a,e)
    suite=[(166.87,-24.69,-4.142,-851,8.3),(168.56,-24.779,-6.086,-875,10.),(170.32,-24.505,-7.928,-855,10.),
        (172.5,-22.198,-8.211,-814,14.),(176.7,-16.233,-7.491,-806,15.1),(181.8,-8.809,-7.169,-811,7.4),
        (185.7,-3.37,-6.789,-810.,5.3),(188.,-1.053,-6.708,-811.12,3.5),(190.68,1.738,-6.717,-814.,4.4)]
    for t,x,y,a,e in suite:cle(t,x,y,CELL+1.493,a,e)
    for t,x,y,a,e in [(193.,4.132,1.911,-803.,7.),(196.45,8.676,2.028,-812.,10.),(201.,15.272,1.996,-823.,10.),(205.7,20.695,2.14,-820.,11.5),
           (209.85,22.936,2.256,-818.,14.3),(211.89,23.161,2.272,-818.5,14.6),(212.6,23.161,2.272,-818.5,14.6)]:
        cle(t,*au(x,y),CELL+1.514,a,e)
    tab=np.array(cles)
    f=PchipInterpolator(tab[:,0],tab[:,1:],axis=0)
    n=FPS*DUREE
    p=np.array([origine(i) for i in range(62*FPS)]+[f(i/FPS) for i in range(62*FPS,n)])
    for q,d in [(slice(0,3),3.3),(slice(3,5),6.8)]:
        l=gaussian_filter1d(p[:,q],d,axis=0,mode='nearest')
        p[60*FPS:,q]=l[60*FPS:]
    return np.column_stack([p[:,:3],np.radians(90+p[:,4]),np.zeros(n),np.radians(p[:,3])])
def installer_camera(s,v22,rep):
    s.render.engine='CYCLES';s.cycles.samples=192;s.cycles.use_adaptive_sampling=True;s.cycles.use_denoising=True
    s.cycles.adaptive_threshold=.016;s.cycles.diffuse_bounces=5;s.cycles.max_bounces=10;s.cycles.transparent_max_bounces=14
    s.cycles.transmission_bounces=7;s.cycles.caustics_refractive=False;s.cycles.caustics_reflective=False
    s.render.resolution_x=2560;s.render.resolution_y=1440;s.render.resolution_percentage=100
    s.render.fps=FPS;s.frame_start=1;s.frame_end=FPS*DUREE
    s.render.filepath='//Rendus/Visite-Merveille-';s.render.image_settings.file_format='PNG';s.render.image_settings.color_depth='16'
    s.render.use_motion_blur=True;s.render.motion_blur_shutter=.29
    nom='MV • De la Roue à l’Aumônerie'
    m=bpy.data.cameras.new(nom);m.lens=18.8;m.clip_start=.017;m.clip_end=1300;m.display_size=.139
    o=bpy.data.objects.new(nom,m);o.parent=rep;s.collection.objects.link(o);s.camera=o
    xy=echantillons(v22)
    for i,ligne in enumerate(xy,1):
        o.location=ligne[:3];o.rotation_euler=ligne[3:]
        o.keyframe_insert(data_path='location',frame=i);o.keyframe_insert(data_path='rotation_euler',frame=i)
    for f in o.animation_data.action.fcurves:
        for pt in f.keyframe_points:pt.interpolation='LINEAR'
    for t,n in [(0,'Roue'),(5.2,'Saint-Étienne'),(19.,'La galerie'),(31.,'Grand degré'),(55.56,'Promenoir'),(67.7,'Vers la nef nord'),
            (78.,'Passage oriental'),(83.65,'Montée'),(89.3,'Galerie sud'),(94.,'Dix marches'),(101.,'Les Chevaliers'),
            (117.65,'Porte ouest'),(122.8,'Entrée de la vis'),(159.3,'Palier bas'),(162.6,'Les cinq marches'),(165.2,'Cellier'),(190.,'Aumônerie')]:
        s.timeline_markers.new(n,frame=1+round(t*FPS))

