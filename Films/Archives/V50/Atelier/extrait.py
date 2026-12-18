"""Isoler les deux terrasses et les volées du parvis V50, avec matériaux et caméras."""
import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector
from ensemble import COL,NOMS
from vues import vues
D=Path(__file__).resolve().parents[1]
noms=json.loads((D/'v46.json').read_text())
cadres=[noms[j][0]for j in [10,11,12,13,23,25,26,35,36,49,1261,1282,1380,3643,3645,3723,3730,3731,3732,3987]]
dst=D/'Parvis-V50.blend'
if len(sys.argv)==1:
    bpy.ops.wm.open_mainfile(filepath=str(dst),load_ui=False,use_scripts=False)
    sc=bpy.context.scene
    assert len(sc.collection.children[COL].objects)==NOMS
    assert len([o for o in sc.objects if o.type=='MESH'])==NOMS+len(cadres)
    assert not bpy.data.libraries
    for im in bpy.data.images:
        if im.source=='FILE':assert im.packed_file,im.name
    print('Extrait relu',dst.stat().st_size,len(bpy.data.images),len(sc.objects))
    sys.exit(0)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
with bpy.data.libraries.load(str(Path(sys.argv[1]).resolve()),link=False) as (a,b):
    b.collections=[c for c in a.collections if c==COL]
    b.objects=[n for n in a.objects if n in cadres]
assert len(b.objects)==len(cadres)
reperes=bpy.data.collections.new("Contexte • éléments antérieurs")
sc.collection.children.link(reperes)
for o in b.objects:reperes.objects.link(o)
assert len(b.collections)==1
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
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.34
sc.render.resolution_x=1440;sc.render.resolution_y=864;sc.render.resolution_percentage=100
sc.world=bpy.data.worlds.new('Atelier • ciel');sc.world.use_nodes=True
sky=sc.world.node_tree.nodes['Background'];sky.inputs[0].default_value=(.76,.858,1,1)
sky.inputs[1].default_value=1.16
light=bpy.data.lights.new('Matin','SUN');light.energy=5;light.angle=.078;light.color=(1,.887,.748)
ob=bpy.data.objects.new('Matin',light);sc.collection.objects.link(ob)
ob.rotation_euler=Vector((.48,1.11,-1)).to_track_quat('-Z','Y').to_euler()
for nom in reversed(vues):
    pos,cible,l=vues[nom];vue=Vector(cible)-Vector(pos)
    cam=bpy.data.cameras.new(nom);c=bpy.data.objects.new(nom,cam);sc.collection.objects.link(c)
    c.location=pos;c.rotation_euler=Vector(vue).to_track_quat('-Z','Y').to_euler();cam.lens=l;sc.camera=c
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.overlay.show_overlays=False;space.shading.color_type='MATERIAL'
            rv=space.region_3d;rv.view_distance=38;rv.view_location=Vector((-43,-11,81.6))
            rv.view_rotation=Vector((1.17,-.91,-.697)).to_track_quat('-Z','Y')
from visite import sequence
sequence(sc)
sc['usage']='Extrait du parvis. Lancer la lecture de la caméra active ou choisir Visite • Passage nord. Le contexte lointain reste dans la scène complète.'
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
