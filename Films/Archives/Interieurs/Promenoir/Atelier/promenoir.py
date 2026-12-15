"""Reconstruction du Promenoir des moines dans le repère du film."""
import sys,os,math
from pathlib import Path
BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE))
from taille import *
import patine,facades,sol,croisees
FICHIER=BASE.parent/'Promenoir-des-moines.blend'
CADRES=[
 ('Entre les deux nefs',(3.03,1.877,1.213),(11.38,-1.04,2.82),19.85),
 ('Vers les deux portes',(15.904,1.863,1.35),(4.07,-2.798,2.265),24.9),
 ('Les chapiteaux',(5.011,-1.64,1.846),(7.148,.009,2.348),55.5),
 ('La descente de l’Aquilon',(21.285,-.896,1.444),(15.336,-.194,1.61),16.865),
 ('Au revers des arcades',(10.518,-2.455,1.42),(20.186,.783,2.525),20.2),
 ('Les nervures',(8.775,1.878,1.79),(11.963,-.364,4.018),17.),
 ('À la grille',(23.197,-2.039,1.656),(18.529,-2.103,-.576),23.43),
 ('Lumière rasante',(14.83,-2.051,1.262),(6.636,.396,2.18),23.7),
 ('Depuis la galerie',(25.948,1.861,1.437),(15.801,-.536,2.303),20.08),
 ('Une corbeille',(13.076,1.46,1.352),(11.674,.016,2.339),51.),
 ('Au pied des fenêtres',(6.967,-1.341,1.585),(9.973,3.236,2.379),25.5),
 ('Sous la voûte courte',(6.821,-1.884,1.52),(.124,1.102,2.532),21.4),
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
    # au travers des vitres ou dans l'axe de la caméra.
    o.visible_glossy=False;o.visible_transmission=False;o.visible_camera=False
    return o

def eclairer(sc,l,a):
    sc.world=bpy.data.worlds.new('Ciel nord • La Manche')
    w=sc.world;w.use_nodes=True
    tree=w.node_tree;ns=tree.nodes
    bg=ns.get('Background');bg.inputs[0].default_value=(.648,.806,.98,1)
    bg.inputs[1].default_value=4.84
    # Le fond visible à travers le vitrage est un ciel couvert variable.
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
    for i,b in enumerate(facades.JOURS):
        x=b.x;z=(b.bas+b.naissance)*.5
        lampe(l,f'Jour {i+1} • lumière de la baie',(x,N+.649,z),(x+.96,-1.2,.682),[316,268,307,253][i],(.655,.817,1.),b.r*1.18,b.naissance-b.bas-.163,128)
        lampe(l,f'Jour {i+1} • rayon oblique',(x,N+.082,z),(x+2.186,-1.42,-.28),[47,123,79,44][i],(1.,.793,.544),.819,b.naissance-b.bas-.212,[38,10,17,28][i])
    for i,x in enumerate((1.27,4.825,9.446,14.221,19.51,24.667)):
        lampe(a,f'Voûtes {i+1} • rebond',(x,.23,.273),(x,-.162,4.2),[40,56,57,46,34,23][i],(.864,.902,1) if i<4 else (1,.46,.224),2.97)
        lampe(a,f'Nefs {i+1} • diffusion',(x,-.32,4.275),(x,.32,.342),[26,24,22,21,11,9][i],(.781,.843,1.) if i<4 else (1,.533,.269),2.46)
    for i,y in enumerate((-2.11,2.12)):
        lampe(a,f'Ouest {i+1} • galerie',(-1.464,y,2.261),(-3.12,y,.973),41,(1,.59,.32),1.472)
        lampe(a,f'Ouest {i+1} • jour indirect',(-1.19,y,1.665),(3.32,y-.51,.136),49,(1,.722,.472),.831,1.723)
    for s in (-1,1):
        lampe(a,'Ambre • voûte orientale',(21.86,s*.506,2.552),(21.893,1.29*s,4.137),213,(1,.339,.118),.09,ouverture=114,mode='SPOT')
    lampe(a,'Ambre • en retrait',(23.722,-1.876,.277),(24.33,-2.672,2.726),366,(1,.404,.141),.269,ouverture=106,mode='SPOT')
    lampe(a,'Ambre • galerie est',(28.746,1.244,.624),(28.76,-.822,1.816),96,(1,.373,.118),1.224)
    lampe(a,'Ambre • retour est',(26.849,1.688,1.63),(22.235,1.25,.412),17,(1,.564,.288),1.294)
    lampe(a,'Aquilon • bas de la grille',(16.881,-2.641,-1.113),(19.03,-1.586,-2.21),54,(1,.543,.224),.434)
    lampe(a,'Aquilon • au droit du garde-corps',(19.506,-1.894,-.235),(20.255,-2.743,1.863),32,(1,.397,.137),.566)

    lampe(a,'Fond de la galerie basse',(17.63,-1.894,-1.69),(15.205,-2.421,-1.625),38,(1,.623,.363),.706)
    lampe(a,'Lueur du puits',(20.621,-2.125,1.818),(18.511,-2.149,-1.99),41,(1,.622,.393),1.182)
    lampe(a,'Le seuil • colonne',(23.551,-.944,1.327),(21.538,-.102,2.328),43,(1,.568,.312),1.418)
    lampe(a,'Est • vers le mur du rocher',(20.17,-.332,1.728),(20.883,-3.19,2.005),33,(1,.546,.281),1.116)
    lampe(a,'Seuils au nord',(19.78,1.02,2.104),(18.803,3.301,1.158),12,(1,.645,.382),1.964)
    lampe(a,'Ambre du bas-côté',(23.353,.413,1.431),(23.212,3.349,1.613),16,(1,.592,.327),2.157)
    lampe(a,'Veilleuse occidentale',(1.051,.246,.566),(-.004,-.282,2.297),19,(1,.764,.552),1.613)
    lampe(a,'Lumière au débouché',(25.348,-1.609,.51),(24.521,-1.995,2.225),64,(1,.458,.188),.837)
    lampe(a,'Pierre au-dessous des voûtes',(4.405,.109,1.86),(6.953,-2.81,2.225),21,(1,.813,.642),2.551)

def installer():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    sc=bpy.context.scene
    sc.name='Le Promenoir des moines'
    sc.unit_settings.system='METRIC';sc.unit_settings.length_unit='METERS'
    groupe=bpy.data.collections.new('Promenoir des moines');sc.collection.children.link(groupe)
    def lot(nom):
        c=bpy.data.collections.new(nom);groupe.children.link(c);return c
    root=bpy.data.objects.new('Promenoir • repère de la Merveille',None)
    groupe.objects.link(root);repere(root)
    root['Source']='Édouard Corroyer, fig. 16, 35 et 55. Photos des collections 066 à 075 du projet.'
    root['Sol du projet']=SOL
    root['Usage']='Restitution pour le film. Cotes indicatives en mètres.'
    mats=patine.palette()
    sols,murs,verre,cols,vou,desc,meub,lumi,reb,cam=[lot(n) for n in (
        '01 • Dallage et seuils','02 • Maçonnerie et passages','03 • Fenêtres hautes',
        '04 • Cinq colonnes et retombées','05 • Douze croisées','06 • Escalier de l’Aquilon',
        '07 • Bancs et cordons','08 • Lumière du nord','09 • Rebond et éclairage de visite','10 • Prises de vue')]
    sol.sol(sols,mats);sol.escalier(desc,mats);sol.mobilier(meub,mats)
    facades.murs(murs,verre,mats);croisees.supports(cols,mats);croisees.voutes(vou,mats)
    eclairer(sc,lumi,reb)
    for i,(titre,p,q,f) in enumerate(CADRES,1):
        nom=f'Pm. {i:02d} • '+titre
        opt=bpy.data.cameras.new(nom);opt.clip_start=.02;opt.lens=f;opt.display_size=.146
        ob=bpy.data.objects.new(nom,opt);cam.objects.link(ob)
        ob.location=p;ob.rotation_euler=(V(q)-V(p)).to_track_quat('-Z','Y').to_euler()
        if i in [3,10]:
            opt.dof.use_dof=True;opt.dof.focus_distance=(V(q)-V(p)).length-.298;opt.dof.aperture_fstop=7.1
        if i==1:sc.camera=ob
    for o in list(groupe.all_objects):
        if o!=root:o.parent=root
    sc.render.engine='CYCLES'
    cy=sc.cycles;cy.samples=256;cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE'
    cy.adaptive_threshold=.011;cy.max_bounces=10;cy.diffuse_bounces=4;cy.glossy_bounces=3
    cy.transparent_max_bounces=12;cy.transmission_bounces=8;cy.sample_clamp_indirect=5
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=-.956
    sc.render.resolution_x=2400;sc.render.resolution_y=1500;sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_depth='16';sc.render.filepath='//Images/promenoir-'
    sc.cursor.location=root.location
    for e in bpy.data.screens:
        for area in e.areas:
            if area.type!='VIEW_3D':continue
            v=area.spaces.active
            v.clip_start=.022;v.clip_end=4000
            v.overlay.show_overlays=False
            v.shading.color_type='MATERIAL';v.shading.show_cavity=True;v.shading.cavity_type='WORLD'
            v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=9
            v.region_3d.view_location=root.location+V((11.4,3.15,2.13))
    bpy.context.view_layer.update()
    print(len(sc.objects),'objets',sum(len(o.data.polygons) for o in sc.objects if o.type=='MESH'),'faces',flush=True)
    return sc
if __name__=='__main__':
    scene=installer()
    import promenade
    promenade.installer(scene)
    bpy.ops.wm.save_as_mainfile(filepath=str(FICHIER),compress=True)
