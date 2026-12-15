"""Reconstruction de la salle de la Roue dans le repère du film."""
import sys,os,math
from pathlib import Path
BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE))
from taille import *
import patine,facades,sol,chariot,treuil
FICHIER=BASE.parent/'Salle-de-la-Roue.blend'
CADRES=[
 ('Le treuil du Saut-Gaultier',(-.616,2.697,1.322),(1.139,6.217,2.055),14.293),
 ('À travers le cintre',(5.806,7.942,1.361),(1.274,7.973,2.357),16.471),
 ('Le câble et la jante',(-1.055,4.099,1.777),(.045,7.939,2.123),38.4),
 ('La porte basse',(5.329,2.436,1.381),(4.179,10.586,1.94),16.41),
 ('Le traîneau à galets',(1.332,2.418,1.261),(2.548,4.712,1.321),21.12),
 ('Le pas des planches',(-1.577,2.997,1.26),(.497,7.194,2.143),18.817),
 ('La corde et le palier',(-.875,5.055,2.621),(-.236,7.946,2.107),48.71),
 ('Sous le berceau',(-.424,3.963,1.344),(.893,7.53,3.29),19.44),
 ('La galerie ouest',(-4.43,3.346,1.58),(-.268,6.715,1.866),19.3),
 ('Au nord de la fosse',(-.751,12.349,1.129),(.852,8.969,2.155),14.9),
 ('Au seuil du poulain',(-.671,2.541,1.384),(1.391,6.422,2.093),15.46),
 ('Le bâti dans son arche',(5.206,7.847,1.521),(1.217,8.024,2.026),14.887),
]
def lampe(c,nom,p,q,watts,couleur,r,h=0,ouverture=178,mode='AREA'):
    l=bpy.data.lights.new(nom,mode);l.color=couleur;l.energy=watts
    if mode=='AREA':
        l.shape='RECTANGLE' if h else 'DISK'
        l.size=r
        if h:l.size_y=h
        l.spread=math.radians(ouverture)
    else:
        l.shadow_soft_size=r;l.spot_size=math.radians(ouverture);l.spot_blend=.88
    o=bpy.data.objects.new(nom,l);c.objects.link(o)
    o.location=p;o.rotation_euler=(V(q)-V(p)).to_track_quat('-Z','Y').to_euler()
    # Aucun panneau technique ne peut apparaître dans une réflexion,
    # dans le jour des baies ou dans l'axe de la caméra.
    o.visible_glossy=False;o.visible_transmission=False;o.visible_camera=False
    return o

def eclairer(sc,l,a):
    sc.world=bpy.data.worlds.new('Ciel du sud • La Manche')
    w=sc.world;w.use_nodes=True
    tree=w.node_tree;ns=tree.nodes
    bg=ns.get('Background');bg.inputs[0].default_value=(.648,.806,.98,1)
    bg.inputs[1].default_value=2.46
    # Le fond visible par les ouvertures est un ciel couvert variable.
    # Aucun panneau émissif ne ferme l'embrasure.
    tc=ns.new('ShaderNodeTexCoord');tc.location=(-1080,250)
    gr=ns.new('ShaderNodeSeparateXYZ');gr.location=(-810,100)
    tree.links.new(tc.outputs['Normal'],gr.inputs[0])
    nz=ns.new('ShaderNodeTexNoise');nz.location=(-795,460)
    nz.inputs['Scale'].default_value=4.3;nz.inputs['Detail'].default_value=5.1;nz.inputs['Roughness'].default_value=.62
    tree.links.new(tc.outputs['Normal'],nz.inputs[0])
    sk=ns.new('ShaderNodeMath');sk.operation='MULTIPLY_ADD';sk.location=(-537,134)
    tree.links.new(gr.outputs['Z'],sk.inputs[0]);sk.inputs[1].default_value=.48
    tree.links.new(nz.outputs[0],sk.inputs[2])
    teinte=ns.new('ShaderNodeValToRGB');teinte.location=(-332,257)
    ramp=teinte.color_ramp
    ramp.elements[0].position=.055;ramp.elements[0].color=(.256,.456,.647,1)
    ramp.elements[1].position=.667;ramp.elements[1].color=(1,.956,.842,1)
    ramp.elements.new(.44).color=(.742,.842,.937,1)
    tree.links.new(sk.outputs[0],teinte.inputs[0])
    tree.links.new(teinte.outputs[0],bg.inputs[0])
    jour=(.68,.815,1.)
    or1=(1.,.524,.236)
    lampe(l,'Le Poulain • ciel diffus',(0,1.923,1.84),(.959,7.833,1.16),222,jour,1.396,2.7,136)
    lampe(l,'Lumière sur le tambour',(-.682,2.064,2.944),(1.34,5.616,1.454),34,(1,.839,.611),.256,1.381,13)
    for x in [-3.895,4.896]:
        lampe(l,'Baie latérale',(x,1.9,1.746),(x+.089,7.266,.131),157,jour,.837,1.464)
    lampe(l,'Éclaircie du matin',(-4.33,3.931,2.648),(1.31,7.19,1.107),167,(.732,.846,1.),1.738,2.1)
    lampe(a,'Le jour sur les dalles du passage',(5.863,7.167,3.338),(4.209,9.642,-.064),49,(.668,.793,.968),1.342,0,53)
    lampe(a,'Liseré sur le revers du câble',(-.819,10.31,3.216),(-.356,7.966,1.432),59,(1,.668,.393),.87)
    lampe(a,'Portillon nord • lumière rasante',(-.312,12.141,.446),(.416,10.944,1.863),37,(.766,.86,1.),1.13)
    lampe(a,'Le revers dans la travée',(4.84,8.779,2.018),(2.44,7.684,2.244),37,(1,.715,.482),1.273)
    lampe(a,'En retrait des rayons',(-.74,5.025,.69),(.07,7.442,3.021),62,(.73,.862,1.),.476)
    lampe(a,'Rebond sur le seuil',(.549,3.068,.18),(.772,5.391,4.107),33,(.845,.911,1),1.873)
    lampe(a,'Rayons du revers',(1.838,7.84,3.891),(.485,7.718,4.625),72,or1,.971)
    lampe(a,'Au revers de la roue',(2.875,6.741,.387),(.416,7.284,3.061),41,(1,.736,.473),.86)
    lampe(a,'Le palier vu de la galerie',(2.996,7.931,-.471),(2.475,8.066,2.91),162,or1,.181,ouverture=67,mode='SPOT')
    lampe(a,'Enfilade • lanterne',(4.817,13.753,2.078),(5.169,15.33,1.324),61,or1,.419)
    lampe(a,'Enfilade • passage',(4.819,13.65,1.814),(4.70,9.914,.421),21,or1,.974)
    lampe(a,'Voûte • retour est',(5.626,8.067,2.943),(4.116,7.011,1.611),44,(.871,.914,1),1.774)
    lampe(a,'Lunette',(1.173,10.822,2.114),(.481,12.65,4.395),98,or1,.084,ouverture=91,mode='SPOT')
    lampe(a,'Fond de la fosse',(.56,11.887,2.94),(.607,9.34,.263),72,(.674,.758,.851),1.446)
    lampe(a,'Seuil ouest',(-3.826,13.87,1.973),(-3.3,10.897,1.18),36,(1,.693,.38),.891)
    lampe(a,'Galerie ouest',(-4.401,9.096,2.213),(-3.728,10.867,2.904),21,(.74,.871,1),1.284)
    lampe(a,'Reflet des dalles',(4.744,5.343,.29),(4.892,4.384,3.571),34,(.818,.898,1.),1.781)

def installer():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    sc=bpy.context.scene
    sc.name='La salle de la Roue'
    sc.unit_settings.system='METRIC';sc.unit_settings.length_unit='METERS'
    groupe=bpy.data.collections.new('Salle de la Roue');sc.collection.children.link(groupe)
    def lot(nom):
        c=bpy.data.collections.new(nom);groupe.children.link(c);return c
    root=bpy.data.objects.new('Roue • axe du poulain',None)
    groupe.objects.link(root);repere(root)
    root['Source']='Édouard Corroyer, figure 16, C double prime. Vues du projet 040 à 047.'
    root['Sol du projet']=SOL
    root['Usage']='Restitution pour le film. Cotes indicatives en mètres.'
    mats=patine.palette()
    sols,murs,roue,corde,traineau,grilles,lumi,reb,cam=[lot(n) for n in (
        '01 • Dallage et fosse','02 • Voûtes et arcades','03 • Treuil et bâti',
        '04 • Câble et renvoi','05 • Traîneau suspendu','06 • Portillons et grilles',
        '07 • Jour du poulain','08 • Éclairage de visite','09 • Prises de vue')]
    sol.sol(sols,mats);facades.construire(murs,mats)
    treuil.jante(roue,mats);treuil.cable(corde,mats)
    chariot.chariot(traineau,mats);chariot.portillon(grilles,mats)
    chariot.grille(grilles,mats,3.656,6.418,9.482)
    for y0,y1 in [(4.617,6.031),(9.082,11.317)]:chariot.grille(grilles,mats,-2.707,y0,y1)
    eclairer(sc,lumi,reb)
    for i,(titre,p,q,f) in enumerate(CADRES,1):
        nom=f'R. {i:02d} • '+titre
        opt=bpy.data.cameras.new(nom);opt.clip_start=.02;opt.lens=f;opt.display_size=.146
        ob=bpy.data.objects.new(nom,opt);cam.objects.link(ob)
        ob.location=p;ob.rotation_euler=(V(q)-V(p)).to_track_quat('-Z','Y').to_euler()
        if i in [3,7]:
            opt.dof.use_dof=True;opt.dof.focus_distance=(V(q)-V(p)).length-.115;opt.dof.aperture_fstop=7.1
        if i==1:sc.camera=ob
    for o in list(groupe.all_objects):
        if o!=root:o.parent=root
    sc.render.engine='CYCLES'
    cy=sc.cycles;cy.samples=256;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE'
    cy.adaptive_threshold=.011;cy.max_bounces=10;cy.diffuse_bounces=4;cy.glossy_bounces=3
    cy.transparent_max_bounces=12;cy.transmission_bounces=8;cy.sample_clamp_indirect=5
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=-.667
    sc.render.resolution_x=2400;sc.render.resolution_y=1500;sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_depth='16';sc.render.filepath='//Images/roue-'
    sc.cursor.location=root.location
    for e in bpy.data.screens:
        for area in e.areas:
            if area.type!='VIEW_3D':continue
            v=area.spaces.active
            v.clip_start=.022;v.clip_end=4000
            v.overlay.show_overlays=False
            v.shading.color_type='MATERIAL';v.shading.show_cavity=True;v.shading.cavity_type='WORLD'
            v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=9
            v.region_3d.view_location=root.location+V((.88,7.95,2.03))
    bpy.context.view_layer.update()
    print(len(sc.objects),'objets',sum(len(o.data.polygons) for o in sc.objects if o.type=='MESH'),'faces',flush=True)
    return sc
if __name__=='__main__':
    scene=installer()
    import promenade
    promenade.installer(scene)
    bpy.ops.wm.save_as_mainfile(filepath=str(FICHIER),compress=True)
