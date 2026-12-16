"""Restitution de l'église préromane. Python 3.11, bpy 4.5 LTS, Shapely 2."""
import sys,bpy
from pathlib import Path
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p))
import eglise,mobilier,matieres,parcours
from reperes import *
from appareil import Corps,V
nom='Notre-Dame-sous-Terre'
VUES=[
 ('La nef sud',(7.976,-3.207,1.591),(15.182,-1.562,2.373),20.6,.071),
 ('Les deux chœurs',(13.281,2.45,1.417),(16.6,.724,1.73),18.6,.032),
 ('Les arcades',(9.073,-3.166,1.446),(13.606,.55,2.586),19.6,.093),
 ('Vers le rocher',(14.086,-2.08,1.26),(17.192,-2.416,1.483),22.,.012),
 ('Au nord',(8.397,2.618,1.59),(16.822,2.093,2.902),21.4,.081),
 ('Le panneau du chœur',(14.197,1.763,1.251),(17.62,2.337,1.598),22.5,.012),
 ('De la nef vers la sortie',(14.861,-2.099,1.521),(.321,-1.991,2.234),21.1,.137),
 ('Le seuil nord',(12.17,2.17,1.49),(6.713,2.327,2.147),22.3,.111),
 ('La porte occidentale',(3.732,-.83,1.427),(-.11,-1.846,1.647),21.,.069),
 ('La voûte et les briques',(10.07,-2.374,1.841),(13.2,-.343,5.326),16.,.025),
 ('Le petit appareil',(15.321,-3.037,.964),(17.149,-2.384,.737),28.,.003),
 ('La pile entre les autels',(12.244,-2.75,1.646),(16.039,-.635,2.131),20.3,.056)]
def collection(n,r):
    c=bpy.data.collections.new(n);r.children.link(c);return c
def objet(n,m,c,rep):
    o=bpy.data.objects.new(n,m);c.objects.link(o);o.parent=rep;return o
def lumiere(s,c,rep):
    w=bpy.data.worlds.new('ND • Ambiance');s.world=w;w.use_nodes=True
    g=w.node_tree.nodes.get('Background');g.inputs[0].default_value=(.51,.66,.91,1);g.inputs[1].default_value=.06
    def jour(n,a,b,flux,taille,couleur=(1.,.757,.534),hauteur=None,angle=139):
        m=bpy.data.lights.new('ND • '+n,'AREA')
        m.energy=flux;m.color=couleur;m.size=taille;m.shape='RECTANGLE' if hauteur else 'DISK'
        if hauteur:m.size_y=hauteur
        m.spread=math.radians(angle)
        o=objet(m.name,m,c,rep);o.location=a
        o.rotation_euler=(V(b)-V(a)).to_track_quat('-Z','Y').to_euler()
        o.visible_transmission=False;o.visible_glossy=False;o.visible_camera=False
    for f,x,h,r in JOURS:
        y,n=(S,-1) if f=='S' else (4.316 if x<D else N,1)
        jour('Puits de lumière',(x,y+n*.923,h+.422),(x-.436,y-3.8*n,h-1.503),73 if x>D else 31,.46,(.632,.792,1.),.883)
        jour('Réflexion de la fenêtre',(x,y+n*1.296,h+.461),(x,y,h+.26),36,.603,(1.,.94,.769),.73)
    jour('Ancien accès',(D-.681,1.518,3.003),(D+2.,2.036,1.655),56,.427,(1.,.923,.723),.84)
    for i,y in enumerate([-2.191,2.23]):
        sgn=1 if y>0 else -1
        jour('Lumière en corniche',(12.329,sgn*.726,4.663),(12.22,y,6.911),154,6.38,(1.,.768,.641),.114,153)
        jour('Retour du berceau',(11.976,y,6.451),(11.821,y,1.232),64,6.376,(1.,.84,.672),1.11)
        jour('Tribune',(16.46,y,4.261),(17.882,y,6.20),43,1.047,(1.,.793,.586),.194)
        jour('Bord du chœur',(16.293,y,4.229),(15.01,y,6.147),57,1.941,(1.,.819,.662),.247)
        jour('Rasant pieds des piles',(12.7,sgn*3.621,.26),(11.6,sgn*.56,2.88),14,.78,(1.,.773,.541),.173)
        z=CS if i==0 else CN
        for sign in [-1,1]:
            jour('Niche basse',(17.33,z+sign*1.173,.409),(17.69,z+sign*.353,2.688),38,.579,(1.,.786,.545),.234,136)
        jour('Pierre de la table',(15.967,z-.64,.458),(17.118,z,.746),8.2,.26,(1.,.847,.678),.14)
        jour('Reflet le long de la brique',(14.13,sgn*.829,3.909),(14.13,sgn*.498,5.26),32,2.739,(1.,.771,.674),.13)
        jour('Lumière de la table',(17.091,z,3.337),(17.284,z,1.023),12,.62,(1.,.864,.673))
    jour('Avant-nef',(2.076,-1.635,5.345),(1.147,-1.72,.849),63,1.416,(1.,.835,.704))
    jour('À l’ouest',(2.685,-3.846,1.412),(2.841,-1.841,5.51),45,1.461)
    jour('Retour sous l’arc',(6.443,-3.66,.344),(5.465,-1.37,3.62),18,.51)
    jour('Banc du nord',(3.117,3.281,3.74),(2.326,2.535,1.19),24,.55)
    jour('Galerie au nord',(9.117,3.516,.373),(7.113,2.817,2.329),19,.431)
def config(s):
    r=s.render;r.engine='CYCLES';r.resolution_x=2400;r.resolution_y=1500;r.resolution_percentage=100
    r.fps=24;r.fps_base=1;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB'
    r.image_settings.color_depth='16';r.filepath='//Rendus/Notre-Dame-sous-Terre-';r.film_transparent=False
    s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.view_settings.exposure=.267
    c=s.cycles;c.device='CPU';c.samples=192;c.use_denoising=True;c.denoising_use_gpu=False;c.denoiser='OPENIMAGEDENOISE'
    c.use_adaptive_sampling=True;c.adaptive_threshold=.013;c.adaptive_min_samples=12
    c.max_bounces=11;c.diffuse_bounces=6;c.transmission_bounces=8;c.transparent_max_bounces=14;c.glossy_bounces=4
    c.sample_clamp_indirect=6.;c.use_light_tree=True;c.caustics_reflective=False;c.caustics_refractive=False
def ouvrir(s,cam):
    for e in bpy.data.screens:
        for a in e.areas:
            if a.type!='VIEW_3D':continue
            v=a.spaces.active;v.camera=cam;v.clip_start=.019;v.clip_end=16000
            v.region_3d.view_location=REP@V((10.,-2.515,2.25));v.region_3d.view_distance=7.6
            v.region_3d.view_perspective='CAMERA';v.overlay.show_overlays=False
            v.shading.color_type='MATERIAL';v.shading.show_cavity=True;v.shading.cavity_type='WORLD'
def construire(path):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.preferences.filepaths.save_version=0
    s=bpy.context.scene;s.name=nom
    root=collection(nom,s.collection)
    cols={v:collection('ND '+str(i+1).zfill(2)+' • '+v,root) for i,v in enumerate(('Murs','Berceaux','Arcades','Sanctuaires','Autels','Sol','Jours','Bois et ferrures','Cadres'))}
    rep=objet('ND • Repère des deux nefs',None,root,None);rep.matrix_world=REP
    b=Corps()
    eglise.nef(b);eglise.murs(b);eglise.choeurs(b);mobilier.sols(b);mobilier.mobilier(b)
    palette=matieres.fabriquer()
    for lot,gr,bev in b.liste:
        o=lot.finir(cols[gr],palette,rep,bev,2)
        if 'Image peinte' in o.name:mobilier.uv(o)
    config(s)
    lumiere(s,collection('ND • Lumière intérieure',s.collection),rep)
    s['Documentation']='Plan des états CEM, 2025. Gout, fig. 269 et 270. Corroyer, fig. 16. POP AP59P02286 à 96 et photos récentes.'
    s['Statut']='État restauré interprété. Pas de liaison visitable avec les salles voisines. Hauteurs et éclairage estimés.'
    for i,(titre,a,v,l,dy) in enumerate(VUES,1):
        m=bpy.data.cameras.new('ND %02d • '%i+titre);m.lens=l;m.sensor_width=36;m.shift_y=dy;m.clip_start=.026;m.clip_end=400
        o=objet(m.name,m,cols['Cadres'],rep);o.location=a;o.rotation_euler=(V(v)-V(a)).to_track_quat('-Z','Y').to_euler()
        if i==1:s.camera=o
    bpy.context.view_layer.update();parcours.inserer(s,rep);ouvrir(s,s.camera)
    print('Objets',len(s.objects),'éléments',sum(l[0].nb for l in b.liste),'polygones',sum(len(o.data.polygons) for o in s.objects if o.type=='MESH'))
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
if __name__=='__main__':construire(Path(sys.argv[1]).resolve() if len(sys.argv)>1 else p.parent/(nom+'.blend'))
