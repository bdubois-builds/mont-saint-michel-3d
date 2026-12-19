"""Isoler la nef, le bras sud et les infirmeries V51, avec matériaux et caméras."""
import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector
from ensemble import COL,NOMS
from vues import vues
D=Path(__file__).resolve().parents[1]
noms=json.loads((D/'v46.json').read_text())
cadres=[noms[j][0]for j in [5,11,12,13,28,29,30,31,32,33,34,35,36,41,50,69,1261,1264,1267,1269,1270,1277,1278,1282,1283,1302,1303,1312,1313,1322,1323,1332,1333,1342,1343,1352,1353,1362,1363,1372,1373,1399,1432,1433,1434,1445,1446,1447,1448]]
dst=D/'Midi-V51.blend'
if len(sys.argv)==1:
    bpy.ops.wm.open_mainfile(filepath=str(dst),load_ui=False,use_scripts=False)
    sc=bpy.context.scene
    assert len(sc.collection.children[COL].objects)==NOMS
    assert len([o for o in sc.objects if o.type=='MESH'])==NOMS+len(cadres)
    assert not bpy.data.libraries
    for im in bpy.data.images:
        if im.source=='FILE':assert im.packed_file,im.name
    import numpy as np
    transformations=json.loads((D/'Mesures/transformations.json').read_text())
    for nom,mat in transformations.items():
        assert np.allclose(np.array(sc.objects[nom].matrix_world),mat,rtol=0,atol=2.e-5),nom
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
# Les parents de la nef et du transept appartiennent au master. Mémoriser
# leur transformation avant de rendre la sélection indépendante de la bibliothèque.
sc.frame_set(398);bpy.context.view_layer.update()
import numpy as np
etats={o.name:o.matrix_world.copy() for o in sc.objects if o.type=='MESH'}
for o in sc.objects:
    if o.type=='MESH' and o.name.startswith(('Bas-côté','Bras sud','Tripartition')):
        print(o.name, o.parent and o.parent.name,list(o.matrix_world.translation),flush=True)
        assert min((o.matrix_world@Vector(p)).z for p in o.bound_box)>65., o.name
    o.select_set(True)
bpy.ops.object.make_local(type='ALL')
for o in sc.objects:
    if o.type=='MESH':
        o.parent=None
        o.matrix_world=etats[o.name]
bpy.context.view_layer.update()
(D/'Mesures/transformations.json').write_text(json.dumps({n:[list(l)for l in m] for n,m in etats.items()},ensure_ascii=False,indent=1))
bpy.ops.outliner.orphans_purge(do_recursive=True)
for im in bpy.data.images:
    if im.source=='FILE' and im.packed_file is None:
        im.pack()
print('Images',len(bpy.data.images),sum((im.packed_file.size if im.packed_file else 0)for im in bpy.data.images),list(bpy.data.libraries))
bpy.ops.object.select_all(action='DESELECT')
sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=True
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.34
sc.render.resolution_x=1440;sc.render.resolution_y=864;sc.render.resolution_percentage=100
from ciel import installer
installer(sc)
for nom in reversed(vues):
    if nom in ('Oblique','Baie','Panorama','Diffus'):continue
    pos,cible,l=vues[nom];vue=Vector(cible)-Vector(pos)
    cam=bpy.data.cameras.new(nom);c=bpy.data.objects.new(nom,cam);sc.collection.objects.link(c)
    c.location=pos;c.rotation_euler=Vector(vue).to_track_quat('-Z','Y').to_euler();cam.lens=l;sc.camera=c
# Cadrage d’étude, conservé indépendamment de la caméra animée.
v=json.loads((D/'Mesures/repere.json').read_text())
from mathutils import Matrix
cam=bpy.data.cameras.new('Cour • Junghans')
cam.lens=v['focale'];cam.sensor_width=36
o=bpy.data.objects.new(cam.name,cam);sc.collection.objects.link(o)
o.rotation_euler=Matrix(v['rotation']).to_euler();o.location=v['position']
o['Format de comparaison']='4 × 3, 900 px sur 675 ou multiple'
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.overlay.show_overlays=False;space.shading.color_type='MATERIAL'
            rv=space.region_3d;rv.view_distance=38;rv.view_location=Vector((-15,-15,89.9))
            rv.view_rotation=Vector((.48,1.24,-.581)).to_track_quat('-Z','Y')
from visite import sequence
sequence(sc)
sc['usage']='Lancer la lecture de la caméra active ou choisir Visite • Autour de l’oratoire. Le paysage et les arrières du Mont sont dans le fichier complet.'
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)


