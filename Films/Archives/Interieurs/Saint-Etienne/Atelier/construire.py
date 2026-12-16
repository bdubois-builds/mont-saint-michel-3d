"""Lancer avec Python 3.11, bpy 4.5.17 et Shapely 2.1.2. Utilise uniquement des données internes."""
from pathlib import Path
import bpy,sys
from mathutils import Matrix,Vector
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p))
from chapelle import *
from reperes import REP,ROUE
import matieres
base=p.parent
VUES=[
 ('01 • Les quatre travées',(.693,.658,1.428),(10.013,.012,2.657),17.6,.049),
 ('02 • Croix, degrés et treuil',(5.591,.323,1.409),(11.573,-.145,2.025),21.4,.048),
 ('03 • La porte depuis le chœur',(10.477,1.925,1.512),(3.04,.145,2.519),18.8,.064),
 ('04 • Le jour au midi',(6.27,2.26,1.242),(7.442,-2.33,1.967),19.6,.054),
 ('05 • Au revers du seuil',(13.201,-1.74,2.68),(4.64,.128,1.635),17.7,-.034),
 ('06 • La Pietà',(3.619,.329,1.787),(3.107,2.669,1.701),47,.009),
 ('07 • L’alpha et l’oméga',(8.454,-.901,.946),(11.514,.161,.907),43,.004),
 ('08 • Au pied des ogives',(2.583,.304,1.252),(6.097,.181,5.593),16.94,.0),
 ('09 • Revers et peinture murale',(4.994,.036,1.449),(.47,-.037,2.19),17.2,.032),
 ('10 • Au sommet des marches',(9.444,-1.645,1.661),(13.143,-1.673,2.063),29,.031),
 ('11 • À la retombée des arcs',(6.68,-1.222,1.735),(3.241,2.437,2.172),26,.034),
 ('12 • Le jour et les barlotières',(6.604,-.493,1.366),(7.426,-2.852,2.212),26,.016)]
def collection(n,r):
    c=bpy.data.collections.new(n);r.children.link(c);return c
def objet(n,m,c,rep):
    o=bpy.data.objects.new(n,m);c.objects.link(o);o.parent=rep;return o
def lumiere(s,lot,rep):
    w=bpy.data.worlds.new('SE • Jour de la baie');s.world=w;w.use_nodes=True
    g=w.node_tree.nodes.get('Background');g.inputs[0].default_value=(.49,.708,1.,1);g.inputs[1].default_value=2.45
    def jour(n,x,c,flux,taille,couleur,format=None,ouverture=140):
        m=bpy.data.lights.new('SE • '+n,'AREA')
        m.energy=flux;m.shape='RECTANGLE' if format else 'DISK';m.size=taille;m.color=couleur
        m.spread=math.radians(ouverture)
        if format:m.size_y=format
        o=objet(m.name,m,lot,rep);o.location=x
        o.rotation_euler=(V(c)-V(x)).to_track_quat('-Z','Y').to_euler()
        o.visible_transmission=False;o.visible_glossy=False;o.visible_camera=False
        return o
    froid=(.69,.816,1.);miel=(1.,.729,.461);ambre=(1.,.531,.233)
    for i,x in enumerate(JOURS):
        haut=2.14 if i<3 else 2.716
        jour('Jour du midi '+str(i+1),(x,-R-.446,haut),(x+.224,1.1,1.563),[232,365,356,238][i],.537,froid,2.16 if i<3 else 1.592,158)
        jour('Retour du ciel '+str(i+1),(x,-R-.242,haut+.445),(x+.126,.52,4.713),[36,52,61,47][i],.43,(.882,.912,1.),.82,132)
    jour('Patine du mur de fond',(10.335,-2.224,2.451),(12.468,.55,2.54),53,.56,(1.,.843,.639),1.221,118)
    jour('Voûtains du chœur',(10.656,2.382,3.107),(10.015,.04,5.725),31,.542,miel,.217,128)
    jour('Plâtre ancien',(6.121,2.167,2.771),(5.877,-.139,5.486),26,.566,miel,.169,122)
    jour('Rasant de la peinture',(.946,1.853,2.565),(-.147,1.14,3.658),26,.389,ambre,.328,114)
    jour('Veille du seuil nord',(.893,3.744,2.416),(.874,1.179,.591),28,.624,miel,.621,104)
    jour('Le voile de calcaire',(2.436,2.074,2.686),(3.119,2.717,1.704),6,.301,(1.,.868,.692),None,78)
    jour('Galerie haute',(3.851,3.621,3.141),(3.828,2.319,2.935),6.5,.384,ambre,.56,87)
    jour('Revers du passage',(13.284,-1.133,3.063),(13.951,-2.362,2.196),10,.383,miel,.357,132)
    jour('Haut du passage',(12.671,-1.719,2.949),(11.047,-1.997,.69),5.2,.293,(.86,.884,1.),.329,107)
    jour('Rebond sur la porte occidentale',(1.127,-1.332,2.251),(-.702,-.633,1.733),22,.695,(1.,.852,.694),.829,148)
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
    c=collection('SE • Soleil de prise de vues',s.collection)
    m=bpy.data.lights.new('SE • Éclaircie depuis la baie','SUN');m.energy=13.5
    m.color=(1.,.885,.721);m.angle=.016
    o=objet(m.name,m,c,rep);o.rotation_euler=V((-.185,1.,-.658)).to_track_quat('-Z','Y').to_euler()
    o.visible_transmission=False;o.visible_glossy=False;o.visible_camera=False
def ouvrir_roue(scene,source):
    # Le véritable décor de la Roue sert de contrechamp. Il n'est chargé
    # qu'une fois. Le master réutilise ensuite son propre exemplaire.
    with bpy.data.libraries.load(str(source),link=False) as (src,dst):
        dst.collections=['Salle de la Roue']
    r=dst.collections[0]
    assert r
    scene.collection.children.link(r)
    ancien=r.all_objects['Ouest • vers la chapelle']
    bpy.data.objects.remove(ancien,do_unlink=True)
    r.name='Contrechamp • Roue'
    for enfant in list(r.children):
        if enfant.name.startswith('09 •'):r.children.unlink(enfant)
def config(s):
    r=s.render;r.engine='CYCLES';r.resolution_x=2400;r.resolution_y=1500;r.resolution_percentage=100
    r.fps=24;r.fps_base=1;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB'
    r.image_settings.color_depth='16';r.filepath='//Rendus/Saint-Etienne-';r.film_transparent=False
    s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.view_settings.exposure=-.49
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
    s=bpy.context.scene;s.name='Chapelle Saint-Étienne'
    root=collection('Chapelle Saint-Étienne',s.collection)
    cols={v:collection('SE '+str(i+1).zfill(2)+' • '+v,root) for i,v in enumerate(('Architecture','Sol','Verre','Mobilier','Métal','Éclairage','Cadres','Raccord','Sculpture','Peinture'))}
    rep=objet('SE • Repère de la chapelle',None,root,None);rep.matrix_world=REP;rep.empty_display_size=.183
    b=Ensemble()
    dresser(b)
    import mobilier
    mobilier.poser(b)
    palette=matieres.fabriquer()
    for lot,bev,n,gr in b.liste:
        ob=lot.finir(cols[gr],palette,rep,bev,n)
        if ob and (gr=='Sculpture' or 'voûtains' in lot.nom):
            ob.data.polygons.foreach_set('use_smooth',[True]*len(ob.data.polygons))
            if gr=='Sculpture':
                mod=ob.modifiers.new('Taille du calcaire','SUBSURF');mod.levels=1;mod.render_levels=2
    s['Sources']='Corroyer 1877, fig.16 • Gout 1910, fig.284, 285 et 449 • photographies créditées dans References.csv'
    s['Statut']='Restitution interprétée du volume entre la galerie et la Roue. Seuls les départs des accès secondaires sont inclus.'
    import fresque
    fresque.poser(cols["Peinture"],rep,palette)
    config(s);lumiere(s,cols['Éclairage'],rep)
    cams=[]
    for nom,oeil,cible,focale,decalage in VUES:
        m=bpy.data.cameras.new('SE '+nom);m.lens=focale;m.sensor_width=36;m.shift_y=decalage;m.clip_start=.025;m.clip_end=2200
        m.dof.focus_distance=(V(cible)-V(oeil)).length
        o=objet(m.name,m,cols['Cadres'],rep);o.location=oeil;o.rotation_euler=(V(cible)-V(oeil)).to_track_quat('-Z','Y').to_euler()
        cams.append(o)
    s.camera=cams[0]
    bpy.context.view_layer.update()
    soleil(s,rep)
    ouvrir_roue(s,Path(sys.argv[2]).resolve() if len(sys.argv)>2 else base.parent/'Roue-Film/Roue-15s.blend')
    # Même scène fixe et animée, sans duplication de la géométrie.
    import parcours
    parcours.inserer(s,rep)
    ouvrir(s,s.camera)
    print('Objets',len(s.objects),'pierres et éléments',sum(l[0].nb for l in b.liste),'polygones',sum(len(o.data.polygons) for o in s.objects if o.type=='MESH'))
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
if __name__=='__main__':
    construire(Path(sys.argv[1]).resolve() if len(sys.argv)>1 else base/'Chapelle-Saint-Etienne.blend')

