"""Isoler les 22 pièces V46 sur leur support V45, avec matériaux et caméras."""
import bpy,sys,math
from pathlib import Path
from mathutils import Vector
from cours import COL,NOMS
D=Path(__file__).resolve().parents[1]
dst=D/'Jardin-et-degre.blend'
if len(sys.argv)==1:
    bpy.ops.wm.open_mainfile(filepath=str(dst),load_ui=False,use_scripts=False)
    sc=bpy.context.scene
    assert len(sc.collection.children[COL].objects)==len(NOMS)
    assert len([o for o in sc.objects if o.type=='MESH'])==35
    assert not bpy.data.libraries
    for im in bpy.data.images:
        if im.source=='FILE':assert im.packed_file,im.name
    print('Extrait relu',dst.stat().st_size,len(bpy.data.images),len(sc.objects))
    sys.exit(0)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
with bpy.data.libraries.load(str(Path(sys.argv[1]).resolve()),link=False) as (a,b):
    b.collections=[c for c in a.collections if c in (COL,'V45 • Du Châtelet à la Merveille')]
assert len(b.collections)==2
for col in b.collections:sc.collection.children.link(col)
for ob in sc.objects:ob.select_set(True)
bpy.ops.object.make_local(type='ALL')
bpy.ops.outliner.orphans_purge(do_recursive=True)
for im in bpy.data.images:
    if im.source=='FILE' and im.packed_file is None:
        im.pack()
print('Images',len(bpy.data.images),sum((im.packed_file.size if im.packed_file else 0)for im in bpy.data.images),list(bpy.data.libraries))
bpy.ops.object.select_all(action='DESELECT')
sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=True
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.55
sc.render.resolution_x=1440;sc.render.resolution_y=960;sc.render.resolution_percentage=100
sc.world=bpy.data.worlds.new('Atelier • ciel');sc.world.use_nodes=True
sky=sc.world.node_tree.nodes['Background'];sky.inputs[0].default_value=(.76,.858,1,1)
sky.inputs[1].default_value=1.16
light=bpy.data.lights.new('Matin','SUN');light.energy=5;light.angle=.078;light.color=(1,.887,.748)
ob=bpy.data.objects.new('Matin',light);sc.collection.objects.link(ob)
ob.rotation_euler=Vector((-.88,-.61,-.84)).to_track_quat('-Z','Y').to_euler()
vues={
    'Jardin':((36.833,16.872,83.58),(-.97,-.19,-2.82),28,.52),
    'Margelle':((27.995,17.487,74.841),(1.096,-.332,-.009),23,.8),
    'Palier':((40.79,22.51,72.1),(-.869,.347,-1.058),19,1.57),
    'Degre':((40.63,20.507,73.64),(-.228,.412,-1),20,1.67),
    'Liaison':((54.11,31.12,82.38),(-.874,-.615,-.782),29,.21)}
for nom in ['Palier','Margelle','Jardin']:
    pos,vue,l,expo=vues[nom]
    cam=bpy.data.cameras.new(nom);c=bpy.data.objects.new(nom,cam);sc.collection.objects.link(c)
    c.location=pos;c.rotation_euler=Vector(vue).to_track_quat('-Z','Y').to_euler();cam.lens=l;sc.camera=c
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.overlay.show_overlays=False;space.shading.color_type='MATERIAL'
            rv=space.region_3d;rv.view_distance=17;rv.view_location=Vector((34.6,18.66,71.3))
            rv.view_rotation=Vector((-.88,-.415,-1.11)).to_track_quat('-Z','Y')
sc['usage']='Atelier détaché • 22 pièces V46 sur les 13 pièces V45. Voir le Mont complet pour les autres bâtiments.'
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)

