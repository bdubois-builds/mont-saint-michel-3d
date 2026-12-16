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
 ('01 • Les trois nefs',(-24.613,-8.937,1.491),(-5.9,-8.249,2.921),21.6,.089),
 ('02 • La porte des jardins',(-2.493,-7.59,1.664),(-24.76,-8.846,2.72),23.7,.092),
 ('03 • Le collatéral nord',(-26.28,-3.732,1.412),(-7.66,-4.03,2.974),19.3,.087),
 ('04 • À travers les files',(-19.042,-13.03,1.497),(-12.883,-3.199,3.381),20.6,.047),
 ('05 • Le débouché oriental',(-8.049,-8.88,1.601),(-.96,-7.88,2.306),23.4,.062),
 ('06 • Deux salles de plain-pied',(-4.421,-7.37,1.543),(2.297,-6.53,1.762),31.5,.038),
 ('07 • L’imposte',(-11.974,-9.346,2.951),(-15.638,-5.696,4.718),47.5,.011),
 ('08 • Les trois voûtes',(-14.063,-8.04,1.348),(-12.503,-7.14,7.937),14.6,0.),
 ('09 • Le jour ébrasé',(-12.783,-5.532,1.621),(-13.612,-.321,3.966),19.6,.02),
 ('10 • Le réseau de plomb',(-10.349,-2.173,3.59),(-9.766,.08,4.293),43.5,.01),
 ('11 • Les deux vantaux',(-20.55,-8.493,1.327),(-27.21,-7.442,2.161),20.2,.072),
 ('12 • Le bas-côté sud',(-2.266,-12.828,1.299),(-19.334,-11.931,2.868),18.34,.079)]
def collection(n,r):
    c=bpy.data.collections.new(n);r.children.link(c);return c
def objet(n,m,c,rep):
    o=bpy.data.objects.new(n,m);c.objects.link(o);o.parent=rep;return o
def lumiere(s,lot,rep):
    w=bpy.data.worlds.new('CL • Jour de la baie');s.world=w;w.use_nodes=True
    g=w.node_tree.nodes.get('Background');g.inputs[0].default_value=(.49,.708,1.,1);g.inputs[1].default_value=2.94
    def jour(n,x,c,flux,taille,couleur,format=None,ouverture=140,dossier=None):
        m=bpy.data.lights.new('CL • '+n,'AREA')
        m.energy=flux;m.shape='RECTANGLE' if format else 'DISK';m.size=taille;m.color=couleur
        m.spread=math.radians(ouverture)
        if format:m.size_y=format
        o=objet(m.name,m,dossier or lot,rep);o.location=x
        o.rotation_euler=(V(c)-V(x)).to_track_quat('-Z','Y').to_euler()
        o.visible_transmission=False;o.visible_glossy=False;o.visible_camera=False
        return o
    froid=(.751,.849,1.)
    for i,x in enumerate(JOURS):
        jour('Ciel '+str(i+1),(x,-.446,4.519),(x+.05,-7.81,1.395),439,.564,froid,3.888,159)
        jour('Retour de la baie '+str(i+1),(x,-1.822,5.197),(x-.869,-5.323,6.972),91,.926,(.783,.879,1.),.735,148)
    c=collection('CL • Lumière des suspensions',lot)
    for j,x in enumerate(FOYERS):
        jour('Retour sur la clef '+str(j+1),(x,-8.515,7.236),(x,-8.514,8.06),44,.658,(1.,.86,.699),.59,144,c)
        jour('Diffusion '+str(j+1),(x,-8.515,7.02),(x,-8.519,1.),282,.824,(1.,.787,.583),.789,164,c)
    for j,x in enumerate([AXES[1],AXES[3],AXES[5]]):
        jour('Rasant du midi '+str(j+1),(x,-13.535,3.437),(x+.865,-11.51,6.101),46,.767,(1.,.797,.535),.648,143,c)
    jour('Palier du degré',(-28.344,-3.386,2.397),(-26.995,-3.753,1.354),19,.392,(1.,.784,.56))
    jour('Porte des jardins',(-25.095,-7.016,3.415),(-27.725,-8.432,1.408),78,.879,(1.,.884,.698),.483)
    jour('Jour de l’Aumônerie',(.856,-6.769,2.256),(-5.958,-7.007,.611),156,1.348,(1.,.952,.839),1.655,146)
    jour('Fond de l’Aumônerie',(2.913,-5.911,4.91),(6.412,-4.797,2.308),288,1.613,(1.,.907,.781))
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
    c=collection('CL • Soleil de prise de vues',s.collection)
    m=bpy.data.lights.new('CL • Éclaircie depuis la baie','SUN');m.energy=16.5
    m.color=(1.,.885,.721);m.angle=.023
    o=objet(m.name,m,c,rep);o.rotation_euler=V((-.319,-1.,-.721)).to_track_quat('-Z','Y').to_euler()
    o.visible_transmission=False;o.visible_glossy=False;o.visible_camera=False
def config(s):
    r=s.render;r.engine='CYCLES';r.resolution_x=2400;r.resolution_y=1500;r.resolution_percentage=100
    r.fps=24;r.fps_base=1;r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB'
    r.image_settings.color_depth='16';r.filepath='//Rendus/Cellier-';r.film_transparent=False
    s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.view_settings.exposure=-.14
    c=s.cycles;c.device='CPU';c.samples=192;c.use_denoising=True;c.denoising_use_gpu=False;c.denoiser='OPENIMAGEDENOISE'
    c.use_adaptive_sampling=True;c.adaptive_threshold=.013;c.adaptive_min_samples=12
    c.max_bounces=11;c.diffuse_bounces=6;c.transmission_bounces=8;c.transparent_max_bounces=14;c.glossy_bounces=4
    c.sample_clamp_indirect=6.;c.use_light_tree=True;c.caustics_reflective=False;c.caustics_refractive=False
def ouvrir(s,cam):
    for e in bpy.data.screens:
        for a in e.areas:
            if a.type!='VIEW_3D':continue
            v=a.spaces.active;v.camera=cam;v.clip_start=.019;v.clip_end=16000
            v.region_3d.view_location=REP@V((-13.,-8.515,2.25));v.region_3d.view_distance=7.6
            v.region_3d.view_perspective='CAMERA';v.overlay.show_overlays=False
            v.shading.color_type='MATERIAL';v.shading.show_cavity=True;v.shading.cavity_type='WORLD'
def construire(path):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.preferences.filepaths.save_version=0
    s=bpy.context.scene;s.name='Cellier'
    root=collection('Cellier',s.collection)
    cols={v:collection('CL '+str(i+1).zfill(2)+' • '+v,root) for i,v in enumerate(('Architecture','Voûtes','Supports','Fenêtres','Verre','Sol','Menuiserie','Passages','Éclairage','Cadres'))}
    rep=objet('CL • Repère du Cellier',None,root,None);rep.matrix_world=REP;rep.empty_display_size=.183
    ferme=bpy.data.collections.new('CL • Revers fermé')
    ferme.use_fake_user=True
    cols['Porte fermée']=ferme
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
    s['Sources']='Corroyer, p. 155 et fig. 15, 59. Gout, fig. 303 et 304. Onze vues POP Mémoire du Cellier.'
    s['Statut']='Restitution interprétée. Sans boutique. Le départ du degré nord-ouest est limité à cinq marches.'
    config(s);lumiere(s,cols['Éclairage'],rep)
    cams=[]
    for nom,oeil,cible,focale,decalage in VUES:
        m=bpy.data.cameras.new('CL '+nom);m.lens=focale;m.sensor_width=36;m.shift_y=decalage;m.clip_start=.025;m.clip_end=2200
        m.dof.focus_distance=(V(cible)-V(oeil)).length
        o=objet(m.name,m,cols['Cadres'],rep);o.location=oeil;o.rotation_euler=(V(cible)-V(oeil)).to_track_quat('-Z','Y').to_euler()
        cams.append(o)
    s.camera=cams[0]
    bpy.context.view_layer.update()
    soleil(s,rep)
    # Le contrechamp est la géométrie de l'Aumônerie, avec le passage libre.
    ajout=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else base.parent/'Aumonerie/Aumonerie.blend'
    with bpy.data.libraries.load(str(ajout),link=False) as (src,dst):
        dst.collections=['Aumônerie']
    source=dst.collections[0]
    regard=collection('CL • Contrechamp ouvert',s.collection)
    for obj in list(source.all_objects):
        if obj.type not in ('MESH','EMPTY') or obj.name in ('AU • Cellier • ferrures','AU • Cellier • vantaux'):continue
        if obj.name=='AU • Cellier • arc et tableaux':
            import bmesh
            bm=bmesh.new();bm.from_mesh(obj.data)
            noir=next(i for i,m in enumerate(obj.data.materials) if 'Ombre des retraits' in m.name or 'Retraits de menuiserie' in m.name)
            bmesh.ops.delete(bm,geom=[v for v in bm.verts if all(f.material_index==noir for f in v.link_faces)],context='VERTS')
            bm.to_mesh(obj.data);bm.free()
            obj.name='CL • Revers ouvert'
        obj["Source AU"]=obj.name
        regard.objects.link(obj)
    bpy.data.orphans_purge(do_recursive=True)
    # Même scène fixe et animée, sans duplication de la géométrie.
    import parcours
    parcours.inserer(s,rep)
    ouvrir(s,s.camera)
    print('Objets',len(s.objects),'pierres et éléments',sum(l[0].nb for l in b.liste),'polygones',sum(len(o.data.polygons) for o in s.objects if o.type=='MESH'))
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
if __name__=='__main__':
    construire(Path(sys.argv[1]).resolve() if len(sys.argv)>1 else base/'Cellier.blend')

