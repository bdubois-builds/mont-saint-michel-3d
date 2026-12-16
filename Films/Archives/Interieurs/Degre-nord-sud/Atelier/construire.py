"""Blender 4.5 LTS • galerie remontant de Saint-Étienne vers le promenoir."""
from pathlib import Path
import sys
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'Atelier'))
from lumiere import *
from mathutils import Matrix
VUES=[
('Le grand degré',(-3.139,-22.927,-1.816),(-3.294,-13.817,-1.28),22.,.005),
('Les deux jours',(-3.441,-11.673,.38),(-3.314,-22.724,-.19),24.,.009),
('À la rencontre des deux galeries',(2.647,J,.041),(-2.581,-24.132,-1.338),18.5,-.024),
('Les premières marches',(-3.743,-23.967,-1.686),(-3.067,-18.021,-1.491),19.,.149),
('La porte au repos',(-4.219,-20.711,-1.821),(-2.578,-17.256,-1.436),19.5,.083),
('Le retour du midi',(-2.574,-17.165,-1.278),(-3.314,-24.416,-.56),18.75,.067),
('Au ras des marches',(-2.71,-16.706,-2.23),(-3.291,-12.923,-.611),21.,.049),
('La fenêtre du nord',(-3.675,-6.921,1.34),(-3.02,-.113,1.537),21.,.039),
('Les jours superposés',(-3.712,-18.806,-1.373),(-3.29,-25.011,.013),23.,.021),
('Le petit berceau',(-2.934,-24.337,-1.733),(2.815,-24.14,-.027),19.,.041)]
def collection(n,parent):
    c=bpy.data.collections.new(n);parent.children.link(c);return c
def objet(n,d,c,p):
    ob=bpy.data.objects.new(n,d);c.objects.link(ob);ob.parent=p;return ob
def regler(s):
    s.render.engine='CYCLES';s.cycles.samples=192;s.cycles.use_adaptive_sampling=True
    s.cycles.adaptive_threshold=.018;s.cycles.use_denoising=True;s.cycles.max_bounces=10
    s.cycles.transparent_max_bounces=12;s.cycles.diffuse_bounces=5;s.cycles.transmission_bounces=7
    s.cycles.caustics_reflective=False;s.cycles.caustics_refractive=False
    s.render.resolution_x=2400;s.render.resolution_y=1500;s.render.resolution_percentage=100
    s.render.fps=24;s.render.fps_base=1.;s.render.filepath='//Rendus/Galerie-'
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_depth='16'
    s.world=bpy.data.worlds.new('NS • Ciel maritime');s.world.use_nodes=True
    w=s.world.node_tree.nodes['Background'];w.inputs[0].default_value=(.736,.826,1.,1);w.inputs[1].default_value=.31
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.324
    s.unit_settings.system='METRIC'
def apercu(s):
    for e in bpy.data.screens:
        for a in e.areas:
            if a.type!='VIEW_3D':continue
            v=a.spaces.active;v.camera=s.camera;v.clip_start=.016;v.clip_end=2100
            v.region_3d.view_location=s.camera.matrix_world.translation;v.region_3d.view_distance=5.31
            v.region_3d.view_perspective='CAMERA';v.overlay.show_overlays=False
            v.shading.color_type='MATERIAL';v.shading.show_cavity=True;v.shading.cavity_type='WORLD'
def construire(dest):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    s=bpy.context.scene;s.name='21 • Galerie nord-sud • Vues';regler(s)
    rac=collection('Galerie nord-sud',s.collection)
    rep=objet('NS • Repère du promenoir',None,rac,None)
    # Même repère que les deux niveaux déjà en place.
    rep.matrix_world=Matrix.Translation((-49.4886,1.5346,70.35))@Matrix.Rotation(.27129,4,'Z')
    rep['Sources']='Gout fig. 60, fig. 284 et pl. XXXV, Corroyer 35 et 37, POP AP56P00514, photographies des deux extrémités.'
    rep['Interprétation']='Emmarchements reconstruits entre les altitudes du master. Portes latérales non raccordées fermées.'
    b=Corps()
    for proc in (sols,cotes,laterale,berceau,jours,fermetures):proc(b);print(proc.__name__,sum(k.nb for k,_,_ in b.liste))
    m=palette()
    cls={k:collection('NS • '+k,rac if not k.startswith('Étude') else s.collection) for k in (M,AP,VOUTE,CH,VIS,'Étude • limites')}
    for p,g,bev in b.liste:
        o=p.finir(cls[g],m,rep,bev)
        if o and p.nom.startswith('Grand berceau'):
            for f in o.data.polygons:f.use_smooth=True
    c=collection('NS • Éclairage des passages',s.collection)
    jour(s,rep,c)
    c=collection('NS • Dix cadrages',s.collection)
    for j,(n,v,u,w,h) in enumerate(VUES):
        nom='NS %02d • '%(j+1)+n
        m=bpy.data.cameras.new(nom);m.lens=w;m.clip_start=.017;m.clip_end=800;m.shift_y=h;m.display_size=.16
        o=objet(nom,m,c,rep);o.location=v;o.rotation_euler=(V(u)-V(v)).to_track_quat('-Z','Y').to_euler()
        if j==0:s.camera=o
    bpy.context.view_layer.update();apercu(s)
    bpy.data.orphans_purge(do_recursive=True)
    print(sum(len(o.data.polygons) for o in s.objects if o.type=='MESH'),'faces')
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
    print(dest,dest.stat().st_size)
if __name__=='__main__':construire(Path(sys.argv[1]).resolve() if len(sys.argv)>1 else base/'Galerie-nord-sud.blend')

