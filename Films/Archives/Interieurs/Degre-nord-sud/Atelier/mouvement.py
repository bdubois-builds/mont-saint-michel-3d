"""Trajectoire continue Roue → chapelle → galerie → promenoir → Aquilon, à 24 i/s."""
import bpy,math
from mathutils import Vector as V
from niveaux import *
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
F=24
FIN=112*F
def trajet(v,s18):
    rac=v.objects['Promenoir • repère de la Merveille']
    def place(o):
        return place(o.parent)@o.matrix_parent_inverse@o.matrix_basis if o.parent else o.matrix_basis.copy()
    se=place(rac).inverted()@place(v.objects['SE • Repère de la chapelle'])
    print('Origine de la chapelle dans le promenoir',tuple(se.translation))
    assert abs(se.translation.y+28.0952)<.004
    def cl(x,y):return se@V((x,y,0))
    ls=[]
    def cle(t,x,y,z,az,el):
        ls.append((t,x,y,z,az,el))
    def sud(t,x,y,az,el,haut=1.451):
        A=cl(x,y)
        z=SE+1.167*vol(x,11.151,12.978)+.302*vol(y,2.04,2.684)
        cle(t,A.x,A.y,z+haut,az,el)
    sud(0,15.31,-1.685,91.,-1.,1.344)
    sud(2.9,13.284,-1.685,90.,-17.,1.384)
    sud(5.2,11.333,-1.685,94.,-9.2)
    sud(8.28,8.449,-1.259,88.,8.)
    sud(11.1,5.443,-.825,81.,8.)
    sud(13.7,2.652,-.399,57.,3.)
    sud(15.5,1.073,.179,14.,2.)
    sud(16.46,.887,1.201,1.,-3.7)
    sud(17.56,.875,2.263,7.,-12.)
    sud(18.39,.875,3.066,30.,-20.)
    sud(19.37,.897,3.776,59.,-23.)
    cle(20.82,3.983,J+.031,SEUIL+1.417,82.,-15.)
    cle(22.3,2.836,J+.043,SEUIL+1.432,88.,-20.4)
    for t,x,az,el in [(22.77,2.56,90.,-20.4),(25.35,.54,89.,-15.),(26.97,-.73,85.,-5.),(27.6,-1.26,79.,1.),(28.23,-1.86,66.,6.)]:
        cle(t,x,J,plan(x,J)+1.436,az,el)
    def g(t,x,y,az,el,h=1.484):
        cle(t,x,y,plan(C,y)+h,az,el)
    g(29.5,-2.875,-23.965,32.,6.)
    g(31.,-3.185,-22.966,1.5,5.2)
    g(33.7,-3.229,-19.943,-.18,8.)
    g(34.93,-3.237,-18.879,-6.,9.)
    g(37.65,-3.314,-16.486,-8.,11.)
    g(39.49,-3.397,-14.99,-2.,14.)
    g(40.1,-3.41,-14.639,1.,12.)
    g(44.73,-3.321,-10.432,.2,3.)
    g(45.84,-3.281,-9.79,.4,4.1)
    g(48.3,-3.248,-7.53,1.,5.)
    g(51.73,-3.183,-4.013,-13.,4.5)
    g(53.41,-2.847,-2.543,-50.,2.1)
    g(54.79,-1.96,-2.268,-82.,.3)
    g(56.19,-.909,-2.263,-89.,.7)
    g(57.9,.618,-2.174,-87.,3.2)
    for t,x,y,az,el in [(60.2,3.532,-1.648,-80,8.5),(63.36,7.881,-1.527,-82.,11.2),(67.,12.939,-1.243,-86.,5.6),(70.2,17.342,-.908,-87.,-7.5),(73.14,21.295,-.79,-71.,1.2),(74.87,23.32,-.513,-35.,3.4),(76.33,24.524,-.715,9.,2.7),(77.93,24.791,-1.32,55.,-.3)]:
        cle(t,x,y,1.507 if t<75 else 1.574,az,el)
    originaux=sorted([c for c in s18.camera.animation_data.action.fcurves if c.data_path in ['location','rotation_euler']],key=lambda q:(q.data_path,q.array_index))
    assert len(originaux)==6
    def aq(i):
        x,y,z,a,b,c=[q.evaluate(i) for q in originaux]
        return [x,y,z-6.36,math.degrees(c),math.degrees(a)-90]
    cle(80.,*aq(1))
    cle(80.25,*aq(1))
    ta=np.array(ls)
    interp=PchipInterpolator(ta[:,0],ta[:,1:],axis=0)
    for i in range(FIN):
        if i>=80*F:p=aq(i-80*F+1)
        else:p=interp(i/F)
        x,y,z,az,el=p
        if i>=80*F+684:
            # Amortissement du panoramique devant la galerie basse. Le tracé des dalles est inchangé.
            k=plie((i-80*F-684)/80)
            az=aq(685)[3]-66*(k*k*(3-2*k))
        yield (x,y,z),(math.radians(90+el),0.,math.radians(az))
def installer_camera(v,s18):
    v.world=s18.world.copy()
    v.world.name='NS • Ciel de la baie et adaptation'
    g=v.world.node_tree.nodes.get('Background')
    for t,ev,j in [(0,-.53,2.44),(16,-.53,2.44),(23,.24,.39),(30,.324,.31),(50,.324,.31),(54,-.28,1.94),(60,-.956,4.84),(112,-.956,4.84)]:
        v.view_settings.exposure=ev
        v.view_settings.keyframe_insert(data_path='exposure',frame=round(t*24)+1)
        g.inputs[1].default_value=j
        g.inputs[1].keyframe_insert(data_path='default_value',frame=round(t*24)+1)
    v.frame_start=1;v.frame_end=FIN;v.render.fps=24;v.render.fps_base=1.
    v.render.resolution_x=2560;v.render.resolution_y=1440;v.render.resolution_percentage=100
    v.render.filepath='//Rendus/Traverse-';v.render.use_motion_blur=True;v.render.motion_blur_shutter=.329
    v.timeline_markers.clear()
    nom='NS • De la Roue à l’Aquilon'
    m=bpy.data.cameras.new(nom);m.clip_start=.021;m.clip_end=1400;m.lens=18.8;m.display_size=.156
    c=bpy.data.objects.new(nom,m);v.collection.objects.link(c)
    c.parent=v.objects['Promenoir • repère de la Merveille'];v.camera=c
    echantillons=np.array([(*p,*r) for p,r in trajet(v,s18)])
    for tr,sigma in [(slice(0,3),3),(slice(3,6),6)]:
        echantillons[:,tr]=gaussian_filter1d(echantillons[:,tr],sigma,axis=0,mode='nearest')
    for i,ligne in enumerate(echantillons,1):
        p,r=ligne[:3],ligne[3:]
        c.location=p;c.rotation_euler=r
        for k in ('location','rotation_euler'):c.keyframe_insert(data_path=k,frame=i)
    for f in c.animation_data.action.fcurves:
        for pt in f.keyframe_points:pt.interpolation='LINEAR'
    for t,n in [(0,'Roue'),(5.2,'Saint-Étienne'),(18.6,'Porte nord'),(22.3,'Galerie latérale'),(31,'Grand degré'),(34.93,'Palier'),(48.3,'Arrivée au nord'),(57.9,'Promenoir'),(76.33,'Demi-tour'),(80.,'Plan de l’Aquilon'),(84.,'Trémie'),(93.,'Les chapiteaux'),(107.,'Porte basse')]:
        v.timeline_markers.new(n,frame=round(t*24)+1)
    v.frame_set(1)

