"""Lancer avec Python 3.11, bpy 4.5.17 et Shapely 2.1.2. Utilise uniquement des données internes."""
from pathlib import Path
import bpy,sys
from mathutils import Matrix,Vector
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p))
from crypte import *
import matieres
base=p.parent
# Implantation sous le bras sud à la verticale de la dalle du transept.
ANGLE=math.atan(.104)+.162
REP=Matrix.Translation((.29,.46,0))@Matrix.Rotation(ANGLE,4,'Z')@Matrix.Translation((0,-12.39,71.05))
VUES=[
 ('01 • Vers le sanctuaire',(-3.72,1.83,1.62),(3.92,.28,2.478),18.9,0.042),
 ('02 • L’hémicycle',(-.634,-.73,1.50),(5.78,-.366,2.312),21.,-.018),
 ('03 • L’arc et le départ des marches',(-1.77,-3.715,1.57),(2.93,1.51,2.055),17.8,.046),
 ('04 • Revers occidental',(2.92,1.285,1.581),(-4.09,-.07,2.49),21,.068),
 ('05 • Le doubleau',(-2.88,-2.581,1.143),(1.65,1.05,4.756),20,.0),
 ('06 • Plombs et verre soufflé',(3.016,.626,2.16),(6.82,-.308,3.093),60,0.),
 ('07 • La croix et la pierre',(2.21,-1.61,1.071),(5.29,-.26,1.205),42,.01),
 ('08 • L’entrée du passage',(-.296,1.82,1.31),(3.625,2.921,1.853),27,0.),
 ('09 • Depuis le seuil',(-4.674,-2.157,2.031),(3.95,.445,2.242),20,.07),
 ('10 • Le jour méridional',(1.934,3.704,1.558),(-.68,-4.1,1.702),25,.062),
 ('11 • En levant les yeux',(1.377,-1.35,1.24),(4.16,-.25,5.037),20,0.),
 ('12 • Le banc du fond',(1.86,-3.413,1.43),(-2.45,3.045,1.765),24,.057)]
def collection(n,r):
    c=bpy.data.collections.new(n);r.children.link(c);return c
def objet(n,m,c,rep):
    o=bpy.data.objects.new(n,m);c.objects.link(o);o.parent=rep;return o
def lumiere(s,lot,rep):
    w=bpy.data.worlds.new('SM • Jour de la baie');s.world=w;w.use_nodes=True
    g=w.node_tree.nodes.get('Background');g.inputs[0].default_value=(.49,.708,1.,1);g.inputs[1].default_value=.875
    def jour(n,x,c,flux,taille,couleur,format=None,ouverture=140):
        m=bpy.data.lights.new('SM • '+n,'AREA')
        m.energy=flux;m.shape='RECTANGLE' if format else 'DISK';m.size=taille;m.color=couleur
        m.spread=math.radians(ouverture)
        if format:m.size_y=format
        o=objet(m.name,m,lot,rep);o.location=x
        o.rotation_euler=(V(c)-V(x)).to_track_quat('-Z','Y').to_euler()
        o.visible_transmission=False;o.visible_glossy=False;o.visible_camera=False
        return o
    froid=(.636,.762,1.);miel=(1.,.682,.379);ambre=(1.,.543,.23)
    jour('Baie axiale',(7.985,C,3.211),(3.65,.094,1.04),368,.78,froid,1.451)
    for i,x in enumerate([-2.614,1.619]):
        jour('Fenêtre sud '+str(i+1),(x,-5.473,2.418),(x-1.1,1.04,1.1),279,.559,froid,1.05)
    jour('Hauteur du pignon',(-5.669,0,4.86),(.32,0,2.88),435,.694,(.999,.819,.596),2.88)
    jour('Cour et porte',(-6.595,-2.277,2.06),(-1.352,-1.911,1.502),519,1.87,froid,2.597)
    jour('Marche du passage',(6.297,3.155,2.322),(3.35,3.204,1.42),72,.554,miel,.623)
    jour('Contremarche',(3.965,3.559,.867),(3.705,3.015,.699),4.81,.211,(1.,.762,.409),.114,87)
    for i,y in enumerate([C-.93,C+.93]):
        jour('Bain de chaux '+str(i+1),(5.856,y,.137),(6.802,C+(y-C)*.564,3.14),95,.544,(1.,.858,.655),.228,115)
    jour('Extrados de la niche',(-3.68,.002,3.421),(-2.90,.33,7.85),94,.41,ambre,.29,109)
    jour('Rasant du mur nord',(1.411,4.003,3.535),(1.645,.557,7.581),83,.512,miel,.172,119)
    jour('Rasant du mur sud',(-.782,-3.971,3.535),(-.564,-.671,7.34),58,.441,miel,.172,115)
    jour('Retour de l’arc triomphal',(3.992,-1.988,1.884),(5.412,.661,5.444),42,.401,(1.,.814,.61),.401,132)
    jour('Pierre de la cour',(-7.11,-2.255,4.04),(-8.6,-2.35,2.1),344,1.11,froid,1.71,135)
    jour('Jour au-dessus de la marche',(5.815,3.508,3.571),(3.478,3.16,.91),37,.48,ambre,.45,108)
    jour('Jour indirect sur le palier',(6.962,CG+.041,2.414),(4.134,CG,.98),57,.49,(1.,.699,.436),.706,122)
    # Le mince jour sur les pavés vient de l'ouverture au sud.
    jour('Tache de jour',(-2.648,-5.621,2.418),(-1.14,.65,0),194,.177,(.92,.922,1.),None,41)
    return w
def config(s):
    r=s.render;r.engine='CYCLES';r.resolution_x=2400;r.resolution_y=1500;r.resolution_percentage=100
    r.fps=24;r.fps_base=1;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB'
    r.image_settings.color_depth='16';r.filepath='//Rendus/Saint-Martin-';r.film_transparent=False
    s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.view_settings.exposure=-.113
    c=s.cycles;c.device='CPU';c.samples=192;c.use_denoising=True;c.denoising_use_gpu=False;c.denoiser='OPENIMAGEDENOISE'
    c.use_adaptive_sampling=True;c.adaptive_threshold=.013;c.adaptive_min_samples=12
    c.max_bounces=11;c.diffuse_bounces=6;c.transmission_bounces=8;c.transparent_max_bounces=14;c.glossy_bounces=4
    c.sample_clamp_indirect=6.;c.use_light_tree=True;c.caustics_reflective=False;c.caustics_refractive=False
def ouvrir(s,cam):
    for e in bpy.data.screens:
        for a in e.areas:
            if a.type!='VIEW_3D':continue
            v=a.spaces.active;v.camera=cam;v.clip_start=.019;v.clip_end=16000
            v.region_3d.view_location=REP@V((1.,.0,2.25));v.region_3d.view_distance=7.6
            v.region_3d.view_perspective='CAMERA';v.overlay.show_overlays=False
            v.shading.color_type='MATERIAL';v.shading.show_cavity=True;v.shading.cavity_type='WORLD'
def construire(path):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.preferences.filepaths.save_version=0
    s=bpy.context.scene;s.name='Crypte Saint-Martin'
    root=collection('Crypte Saint-Martin',s.collection)
    cols={v:collection('SM '+str(i+1).zfill(2)+' • '+v,root) for i,v in enumerate(('Architecture','Sol','Verre','Mobilier','Métal','Éclairage','Cadres'))}
    rep=objet('SM • Repère du transept sud',None,root,None);rep.matrix_world=REP;rep.empty_display_size=.183
    b=Ensemble()
    dresser(b);pavement(b)
    if (p/'mobilier.py').is_file():
        import mobilier
        mobilier.poser(b)
    palette=matieres.fabriquer()
    for lot,bev,n,gr in b.liste:lot.finir(cols[gr],palette,rep,bev,n)
    s['Sources']='Corroyer 1877, fig.16 • Gout 1910, fig.54 et 244 • photographies créditées dans References.csv'
    s['Statut']='Restitution interprétée du volume sous le bras sud. Les passages adjacents se limitent aux départs.'
    config(s);lumiere(s,cols['Éclairage'],rep)
    cams=[]
    for nom,oeil,cible,focale,decalage in VUES:
        m=bpy.data.cameras.new('SM '+nom);m.lens=focale;m.sensor_width=36;m.shift_y=decalage;m.clip_start=.025;m.clip_end=2200
        m.dof.focus_distance=(V(cible)-V(oeil)).length
        o=objet(m.name,m,cols['Cadres'],rep);o.location=oeil;o.rotation_euler=(V(cible)-V(oeil)).to_track_quat('-Z','Y').to_euler()
        cams.append(o)
    s.camera=cams[0]
    bpy.context.view_layer.update()
    for num,(mot,xx,zz,t) in enumerate([('Crypte',-1.452,2.222,.036),('Saint-Martin',-1.452,2.172,.04)]):
        typ=bpy.data.curves.new('SM • Cartel '+str(num+1),'FONT');typ.body=mot
        typ.align_x='CENTER';typ.align_y='CENTER';typ.size=t;typ.extrude=.00035
        typ.materials.append(palette['lettre'])
        ob=objet(typ.name,typ,cols['Mobilier'],rep);ob.location=(xx,4.228,zz);ob.rotation_euler.x=pi/2
    # Même scène fixe et animée, sans duplication de la géométrie.
    import parcours
    parcours.inserer(s,rep)
    ouvrir(s,s.camera)
    print('Objets',len(s.objects),'pierres et éléments',sum(l[0].nb for l in b.liste),'polygones',sum(len(o.data.polygons) for o in s.objects if o.type=='MESH'))
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
if __name__=='__main__':
    construire(Path(sys.argv[1]).resolve() if len(sys.argv)>1 else base/'Crypte-Saint-Martin.blend')

