"""Isoler les 17 pièces des trois façades V48, avec matériaux et caméras."""
import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector
from ensemble import COL,NOMS
from vues import vues
D=Path(__file__).resolve().parents[1]
noms=json.loads((D/'v46.json').read_text())
cadres=[noms[j][0]for j in [45,46,68,3735,3736,4234,4235,4236,4237,4238]]
dst=D/'Facades-V48.blend'
if len(sys.argv)==1:
    bpy.ops.wm.open_mainfile(filepath=str(dst),load_ui=False,use_scripts=False)
    sc=bpy.context.scene
    assert len(sc.collection.children[COL].objects)==len(NOMS)
    assert len([o for o in sc.objects if o.type=='MESH'])==len(NOMS)+len(cadres)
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
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.58
sc.render.resolution_x=1440;sc.render.resolution_y=864;sc.render.resolution_percentage=100
sc.world=bpy.data.worlds.new('Atelier • ciel');sc.world.use_nodes=True
sky=sc.world.node_tree.nodes['Background'];sky.inputs[0].default_value=(.76,.858,1,1)
sky.inputs[1].default_value=1.16
light=bpy.data.lights.new('Matin','SUN');light.energy=5;light.angle=.078;light.color=(1,.887,.748)
ob=bpy.data.objects.new('Matin',light);sc.collection.objects.link(ob)
ob.rotation_euler=Vector((-.72,.81,-1)).to_track_quat('-Z','Y').to_euler()
for nom in ['Traîneau','Poulain','GalerieHaute','Corniche','Logis','Toiture','Galerie']:
    pos,cible,l=vues[nom];vue=Vector(cible)-Vector(pos)
    cam=bpy.data.cameras.new(nom);c=bpy.data.objects.new(nom,cam);sc.collection.objects.link(c)
    c.location=pos;c.rotation_euler=Vector(vue).to_track_quat('-Z','Y').to_euler();cam.lens=l;sc.camera=c
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.overlay.show_overlays=False;space.shading.color_type='MATERIAL'
            rv=space.region_3d;rv.view_distance=17;rv.view_location=Vector((37.64,-10.93,73.41))
            rv.view_rotation=Vector((-.88,-.415,-1.11)).to_track_quat('-Z','Y')
sc['usage']='Atelier détaché • 17 objets V48, sans les constructions environnantes. Voir le Mont complet pour les autres bâtiments.'
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)

