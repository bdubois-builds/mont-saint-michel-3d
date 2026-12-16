"""Lancer avec Python 3.11, bpy 4.5.17 et Shapely 2.1.2. Utilise uniquement des données internes."""
from pathlib import Path
import bpy,sys
from mathutils import Matrix,Vector
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p))
from salle import *
from reperes import *
import matieres
base=p.parent
VUES=[
 ('01 • Lumière sur les deux nefs',(1.04,-2.83,1.502),(13.39,.57,2.485),19.96,.069),
 ('02 • Vers le Cellier',(33.54,2.533,1.429),(10.61,.692,2.462),23.5,.073),
 ('03 • La file des piles',(32.27,-2.735,1.563),(15.,-.33,2.392),23.,.069),
 ('04 • Le mur de jour',(19.92,-4.234,1.539),(15.82,4.73,2.626),23.2,.041),
 ('05 • Le passage occidental',(8.008,3.35,1.654),(-.28,1.273,2.363),24.7,.055),
 ('06 • Les deux vantaux',(3.937,.767,1.477),(-.49,1.691,1.68),25.8,.025),
 ('07 • Retombée sur le tailloir',(7.755,-2.11,2.23),(5.05,.035,3.73),47.3,.001),
 ('08 • Les arêtes',(17.369,-1.64,1.73),(16.76,.071,6.887),15.5,.014),
 ('09 • Banc dans l’embrasure',(16.318,.21,1.483),(17.759,6.274,2.583),19.1,.046),
 ('10 • Linteau et plombs',(17.112,5.216,2.85),(17.848,7.04,3.573),40.,.0),
 ('11 • Pignon oriental',(24.909,-2.565,1.598),(34.916,-.128,2.654),23.7,.051),
 ('12 • Le porche au midi',(31.72,.84,1.425),(33.049,-4.899,2.014),24.5,.045)]
def collection(n,r):
    c=bpy.data.collections.new(n);r.children.link(c);return c
def objet(n,m,c,rep):
    o=bpy.data.objects.new(n,m);c.objects.link(o);o.parent=rep;return o
def lumiere(s,lot,rep):
    w=bpy.data.worlds.new('AU • Jour de la baie');s.world=w;w.use_nodes=True
    g=w.node_tree.nodes.get('Background');g.inputs[0].default_value=(.49,.708,1.,1);g.inputs[1].default_value=2.94
    def jour(n,x,c,flux,taille,couleur,format=None,ouverture=140,dossier=None):
        m=bpy.data.lights.new('AU • '+n,'AREA')
        m.energy=flux;m.shape='RECTANGLE' if format else 'DISK';m.size=taille;m.color=couleur
        m.spread=math.radians(ouverture)
        if format:m.size_y=format
        o=objet(m.name,m,dossier or lot,rep);o.location=x
        o.rotation_euler=(V(c)-V(x)).to_track_quat('-Z','Y').to_euler()
        o.visible_transmission=False;o.visible_glossy=False;o.visible_camera=False
        return o
    froid=(.751,.849,1.)
    for i,f in enumerate(FENETRES):
        face,c,b,d,r=f
        pos=axe(f,d-.486,0,3.145)
        dst=axe(f,-.025,0,2.772)
        jour('Baie '+str(i+1),pos,dst,264 if i<6 else 342,1.84*r,froid,3.678,152)
        jour('Retour du ciel '+str(i+1),axe(f,.312,0,4.63),axe(f,-3.8,0,5.762),33 if i<6 else 39,.70,(.809,.87,1.),.577,148)
    # Éclairage indirect contemporain. Groupe indépendant du soleil de studio.
    c=collection('AU • Éclairage des tailloirs',lot)
    for i,x in enumerate(AXES[1:-1]):
        for j in range(4):
            a=math.pi*j*.5
            k=(cos(a),sin(a))
            src=(x+k[0]*.489,k[1]*.489,H+.02)
            dst=(x+k[0]*.35,k[1]*.35,H+.854)
            jour('Rebond de la pile '+str(i+1),src,dst,2.42,.801,(1.,.848,.702),.056,147,c)
        for y,sens in [(R-.232,-1),(-R+.232,1)]:
            jour('Rebond mural '+str(i+1),(x,y,H+.032),(x+.001,y+sens*.29,H+.871),3.4,.78,(1.,.869,.736),.05,142,c)
    jour('Rasant de la porte',(.094,2.55,2.613),(-1.513,1.277,1.471),32,.678,(1.,.856,.701),.5,119)
    jour('Lumière du degré',(-1.31,3.802,3.192),(.19,3.789,1.922),17,.459,(1.,.765,.507),.615,135)
    jour('Porte de la cour',(32.18,-4.08,2.883),(32.998,-6.22,.884),14,.622,(1.,.829,.612),.33,129)
    # Le verre réfracte l'environnement. Aucune surface lumineuse dans les baies.
    t=w.node_tree;tex=t.nodes.new('ShaderNodeTexCoord');tex.location=(-1361,200)
    sep=t.nodes.new('ShaderNodeSeparateXYZ');sep.location=(-1151,100)
    cloud=t.nodes.new('ShaderNodeTexNoise');cloud.location=(-1160,458)
    cloud.inputs['Scale'].default_value=5.4;cloud.inputs['Detail'].default_value=5.3
    for node in [sep,cloud]:t.links.new(tex.outputs['Normal'],node.inputs[0])
    add=t.nodes.new('ShaderNodeMath');add.operation='MULTIPLY_ADD';add.location=(-908,270)
    add.inputs[1].default_value=1.43
    t.links.new(sep.outputs['Z'],add.inputs[0]);t.links.new(cloud.outputs[0],add.inputs[2])
    ramp=t.nodes.new('ShaderNodeValToRGB');ramp.location=(-697,250)
    el=ramp.color_ramp.elements
    el[0].position=.061;el[0].color=(.213,.423,.694,1)
    el[1].position=.95;el[1].color=(.451,.457,.458,1)
    el.new(.395).color=(.625,.813,.978,1)
    el.new(.528).color=(1.,.992,.981,1)
    el.new(.702).color=(.438,.572,.652,1)
    t.links.new(add.outputs[0],ramp.inputs[0]);t.links.new(ramp.outputs[0],g.inputs[0])
    return w
def soleil(s,rep):
    c=collection('AU • Soleil de prise de vues',s.collection)
    m=bpy.data.lights.new('AU • Éclaircie depuis la baie','SUN');m.energy=19.4
    m.color=(1.,.885,.721);m.angle=.023
    o=objet(m.name,m,c,rep);o.rotation_euler=V((-.228,-1.,-.513)).to_track_quat('-Z','Y').to_euler()
    o.visible_transmission=False;o.visible_glossy=False;o.visible_camera=False
def config(s):
    r=s.render;r.engine='CYCLES';r.resolution_x=2400;r.resolution_y=1500;r.resolution_percentage=100
    r.fps=24;r.fps_base=1;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB'
    r.image_settings.color_depth='16';r.filepath='//Rendus/Aumonerie-';r.film_transparent=False
    s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.view_settings.exposure=-.48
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
    s=bpy.context.scene;s.name='Aumônerie'
    root=collection('Aumônerie',s.collection)
    cols={v:collection('AU '+str(i+1).zfill(2)+' • '+v,root) for i,v in enumerate(('Architecture','Voûtes','Supports','Fenêtres','Verre','Sol','Menuiserie','Passages','Éclairage','Cadres'))}
    rep=objet('AU • Repère de l’Aumônerie',None,root,None);rep.matrix_world=REP;rep.empty_display_size=.183
    b=Ensemble()
    dresser(b)
    palette=matieres.fabriquer()
    for lot,bev,n,gr in b.liste:
        ob=lot.finir(cols[gr],palette,rep,bev,n)
        if gr=='Voûtes':
            # Les normales ne se fondent ni avec le dos de la coque, ni au sommet de l'ogive.
            import bmesh
            bm=bmesh.new();bm.from_mesh(ob.data)
            for f in bm.faces:f.smooth=True
            for e in bm.edges:e.smooth=e.calc_face_angle(3.14)<.125
            bm.to_mesh(ob.data);bm.free()
    s['Sources']='Corroyer 1877, pages 153 et 154 et fig. 15, 56 et 58. Clichés ND 138, 2017 et série Aumônerie.'
    s['Statut']='Restitution interprétée. Sans billetterie et sans exposition. Le degré NO est limité à son départ.'
    config(s);lumiere(s,cols['Éclairage'],rep)
    cams=[]
    for nom,oeil,cible,focale,decalage in VUES:
        m=bpy.data.cameras.new('AU '+nom);m.lens=focale;m.sensor_width=36;m.shift_y=decalage;m.clip_start=.025;m.clip_end=2200
        m.dof.focus_distance=(V(cible)-V(oeil)).length
        o=objet(m.name,m,cols['Cadres'],rep);o.location=oeil;o.rotation_euler=(V(cible)-V(oeil)).to_track_quat('-Z','Y').to_euler()
        cams.append(o)
    s.camera=cams[0]
    bpy.context.view_layer.update()
    soleil(s,rep)
    # Même scène fixe et animée, sans duplication de la géométrie.
    import parcours
    parcours.inserer(s,rep)
    ouvrir(s,s.camera)
    print('Objets',len(s.objects),'pierres et éléments',sum(l[0].nb for l in b.liste),'polygones',sum(len(o.data.polygons) for o in s.objects if o.type=='MESH'))
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
if __name__=='__main__':
    construire(Path(sys.argv[1]).resolve() if len(sys.argv)>1 else base/'Aumonerie.blend')

