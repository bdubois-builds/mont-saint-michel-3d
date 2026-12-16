"""Scène 28, maquette autonome et vues d'étude."""
from narthex import *
from chapelle import *
from pathlib import Path
from mathutils import Euler
from math import radians
import sys
out=Path(__file__).resolve().parents[1]
libre='Visite-Trente-Cierges.blend'
master='Mont-Saint-Michel-Trente-Cierges.blend'
nom='28 • Notre-Dame des Trente-Cierges'
# Matrice issue du repère des Hôtes, conservée dans la visite autonome.
ref=Matrix(((.99477625,-.1020796,0,-14.),(.1020796,.99477625,0,26.95999908),(0,0,1.,69.36000061),(0,0,0,1.)))
vues={
    '01':('Vers l’abside',(8.16,-.424,1.42),(15.91,-1.315,2.429),19.7),
    '02':('La colonne de l’avant-salle',(-1.432,-2.692,1.41),(.34,.42,1.864),15.5),
    '03':('Le doubleau peint',(13.38,-2.37,1.56),(9.28,-.17,4.67),19.),
    '04':('Le sanctuaire',(12.462,-1.135,1.485),(16.56,-2.055,1.646),22.5),
    '05':('Retour sur la première travée',(14.42,-3.038,1.563),(8.71,.247,2.20),20.),
    '06':('Le seuil de la chapelle',(4.29,1.047,1.482),(9.3,.181,1.64),26.),
    '07':('Les quatre ogives',(1.708,2.858,1.238),(.136,.028,2.816),16.8),
    '08':('Le verre et les plombs',(16.96,-2.938,2.14),(18.852,-2.103,2.54),21.),
    '09':('Le passage depuis le promenoir',(-4.11,1.965,1.47),(.04,1.394,1.42),21.),
    '10':('L’arc rampant',(-.82,2.38,1.51),(2.72,.861,1.556),19.)
}
def lumiere(sc,lot,rep):
    amb=bpy.data.worlds.new('TC • Jour tamisé');amb.use_nodes=True
    sc.world=amb
    sky=amb.node_tree.nodes['Background'];sky.inputs['Color'].default_value=(.52,.66,.93,1.);sky.inputs['Strength'].default_value=.28
    # Le fond suit la direction du rayon au travers de la verrière.
    n=amb.node_tree.nodes.new;rel=amb.node_tree.links.new
    xyz=n('ShaderNodeSeparateXYZ');rel(n('ShaderNodeTexCoord').outputs['Generated'],xyz.inputs[0])
    mp=n('ShaderNodeMapRange');rel(xyz.outputs['Z'],mp.inputs['Value'])
    mp.inputs['From Min'].default_value=-.44;mp.inputs['From Max'].default_value=.41
    couleur=n('ShaderNodeValToRGB');rel(mp.outputs[0],couleur.inputs[0])
    ram=couleur.color_ramp;ram.elements[0].color=(.39,.595,.844,1);ram.elements[1].color=(.126,.166,.149,1)
    ram.elements.new(.49).color=(.921,.941,.992,1)
    ram.elements.new(.579).color=(.57,.546,.47,1)
    rel(couleur.outputs[0],sky.inputs[0]);sky.inputs[1].default_value=4.35
    def e(n,p,c,w,col,size=.5,l=None,typ='AREA'):
        m=bpy.data.lights.new('TC • '+n,typ)
        ob=bpy.data.objects.new(m.name,m);lot.objects.link(ob);ob.parent=rep
        ob.location=p;ob.rotation_euler=(V(c)-V(p)).to_track_quat('-Z','Y').to_euler()
        m.energy=w;m.color=col;ob.visible_camera=False;ob.visible_transmission=False
        if typ=='AREA':
            m.shape='DISK';m.size=size
            if l:m.shape='RECTANGLE';m.size_y=l
        else:m.shadow_soft_size=size
        return ob
    soleil=(1,.864,.691);chaud=(1,.703,.423);froid=(.67,.808,1)
    e('Jour de l’abside',(19.40,AY,2.65),(13.,-.82,1.45),180,froid,1.4,2.4)
    e('Rayon depuis l’est',(20.1,AY-.23,3.02),(14.64,-1.42,.052),460,soleil,.42)
    e('Soupirail du cloître',(1.223,4.16,3.338),(-.54,1.13,1.14),179,froid,.746,.733)
    e('Pierre du vestibule',(-1.06,-2.69,.32),(.56,-.81,2.36),39,chaud,.65)
    e('Rasant sur la corbeille',(1.544,-1.264,3.26),(-.12,-.06,1.624),34,soleil,.84)
    e('Jour du promenoir',(-4.24,1.677,2.34),(.08,1.63,1.31),41,soleil,1.10)
    e('Retour de l’arc',(3.848,1.292,2.468),(5.271,.389,1.02),14,chaud,.668)
    for j,x in enumerate([8.612,13.282]):
        e('Second jour '+str(j+1),(x,4.246,3.42),(x-.518,.61,.02),165,soleil,.851,1.97)
        e('Jeu de lumière sur le mur nord '+str(j+1),(x-.13,3.53,1.21),(x+.05,3.826,3.551),46,chaud,.362)
    e('Douelle peinte',(9.24,.88,3.75),(11.04,-.33,5.785),43,soleil,1.134)
    e('Renvoi du dallage',(11.48,-2.26,1.124),(12.729,-.61,4.930),32,soleil,1.49)
    e('Parement ouest',(9.22,-2.486,2.72),(7.07,-1.136,3.672),26,soleil,1.29)
    e('Autel',(15.2,-.72,3.52),(16.65,-2.172,1.21),59,soleil,.946)
    e('Vierge',(14.15,1.633,2.937),(14.82,.931,2.015),28,soleil,.433)
    e('Banquette et autel',(16.837,-3.606,1.22),(15.875,-1.75,2.147),17,chaud,.32)
def regler(s):
    r=s.render;r.engine='CYCLES';r.resolution_x=2560;r.resolution_y=1440;r.resolution_percentage=100
    s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
    c=s.cycles;c.samples=192;c.use_denoising=True;c.use_adaptive_sampling=True;c.adaptive_threshold=.019
    c.max_bounces=10;c.transmission_bounces=8;c.diffuse_bounces=5;c.transparent_max_bounces=12;c.sample_clamp_indirect=5
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.53
    r.fps=24;r.image_settings.file_format='PNG';r.filepath='//Epreuves/TC-'
def camera(lot,rep,nom,pt,vise,focale):
    cam=bpy.data.cameras.new('TC • '+nom);obj=bpy.data.objects.new(cam.name,cam);lot.objects.link(obj)
    obj.parent=rep;obj.location=pt;obj.rotation_euler=(V(vise)-V(pt)).to_track_quat('-Z','Y').to_euler()
    cam.lens=focale;cam.clip_start=.024;cam.clip_end=194.;cam.passepartout_alpha=1.
    return obj
def fabriquer():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    s=bpy.context.scene;s.name=nom;s.use_fake_user=True;regler(s)
    with bpy.data.libraries.load(str(out/"Vestibule.blend"),link=False) as (src,dst):dst.collections=[n for n in src.collections if n.startswith("TC • 00")]
    s.collection.children.link(dst.collections[0])
    rac=bpy.data.collections.new('TC • Notre-Dame des Trente-Cierges')
    s.collection.children.link(rac);rep=bpy.data.objects.new('TC • Repère de la colonne',None)
    rac.objects.link(rep);rep.matrix_world=ref@place()
    rep['Orientation']='X vers l’abside, Y vers la Merveille. Les cotes de maquette sont en mètres.'
    rep['Sources']='Corroyer fig. 16, AD50 28 Fi 148, Gout tome II p. 479–480 et dossier photographique.'
    rep['Limites']='Largeurs, hauteurs, liaison, mobilier et lumière interprétés. Consulter le carnet.'
    d=palette();b=Corps()
    petite_salle(b);passage(b);nef(b);doubleau(b);chevet(b)
    from mobilier import disposer
    disposer(b)
    lots={}
    for a,n,bev in b.liste:
        if n not in lots:
            x=bpy.data.collections.new('TC • '+n);rac.children.link(x);lots[n]=x
        obj=a.finir(lots[n],d,rep,bev)
        print(a.nom,a.nb,flush=True)
    for n in [L,'09 • Vues et trajectoire']:
        x=bpy.data.collections.new('TC • '+n);s.collection.children.link(x)
        if n==L:lumiere(s,x,rep)
        else:
            for i,(name,pt,v,f) in vues.items():
                obj=camera(x,rep,i+' • '+name,pt,v,f)
                if i=='01':s.camera=obj
            from mouvement import animer
            animer(s,x,rep,camera)
    for screen in bpy.data.screens:
        for ar in screen.areas:
            if ar.type=='VIEW_3D':
                a=ar.spaces.active;a.camera=s.camera;a.clip_start=.013;a.clip_end=2200
                a.overlay.show_overlays=False;a.region_3d.view_perspective='CAMERA'
                a.shading.color_type='MATERIAL';a.shading.show_cavity=True
    s.frame_set(1);bpy.context.view_layer.update()
    bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
    assert not [l for l in bpy.data.libraries if l.users_id]
    bpy.ops.wm.save_as_mainfile(filepath=str(out/libre),compress=True)
if __name__=='__main__':fabriquer()
