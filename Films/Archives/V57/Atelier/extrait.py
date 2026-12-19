"""Isoler les ouvrages de l’atlas V57, avec matériaux et caméras."""
import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector
from ensemble import COL,NOMS
from vues import vues
from repere import xyz
D=Path(__file__).resolve().parents[1]
from vues import reglage
# Cet extrait ne transporte ni la végétation d'instance ni l'environnement.
# Cadres proches dont les anciens ouvrages restent utiles à la lecture.
hist=json.loads((D/'v46.json').read_text())
cadres=[hist[i][0] for i in ([336,3705,1008,90,167,412,438,243,502,100,104,129,3654,181,314,256,516] if '--contexte' in sys.argv else [])]
dst=D/'Atlas-V57.blend'
if len(sys.argv)==1:
    bpy.ops.wm.open_mainfile(filepath=str(dst),load_ui=False,use_scripts=False)
    sc=bpy.context.scene
    assert len(sc.collection.children[COL].objects)==NOMS
    assert len([o for o in sc.objects if o.type=='MESH'])==NOMS+len(sc.collection.children['Contexte • éléments antérieurs'].objects)
    assert not bpy.data.libraries
    for im in bpy.data.images:
        if im.source=='FILE':assert im.packed_file,im.name
    import numpy as np
    transformations=json.loads((D/'Mesures/transformations.json').read_text())
    for nom,mat in transformations.items():
        assert np.allclose(np.array(sc.objects[nom].matrix_world),mat,rtol=0,atol=2.e-5),nom
    from solides import controle,ecrire
    ecrire([controle(o,o.data) for o in sc.collection.children[COL].objects])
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
sc.frame_set(398);bpy.context.view_layer.update()
import numpy as np
etats={o.name:o.matrix_world.copy() for o in sc.objects if o.type=='MESH'}
for o in sc.objects:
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
installer(sc)('Guerite')
for nom in ('Guerite','Fanils','Cour','Gabriel','Moulin','Tour','Rue3','Rue5','Rue7','Terrasse','Loggia','Bosquet','Comble','Palier','Angle','Calotte','Plomb','Chevet','Rayon','Nord','Refec','Pignon','Lancettes'):

    cam=bpy.data.cameras.new(nom);c=bpy.data.objects.new(nom,cam);sc.collection.objects.link(c)
    cam.clip_start=.02;cam.clip_end=2500
    c['Rapport largeur sur hauteur']=reglage(c,nom)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.overlay.show_overlays=False;space.shading.color_type='MATERIAL'
            rv=space.region_3d;rv.view_distance=22;rv.view_location=Vector((-92,-69,13))
            rv.view_rotation=Vector((.168,1.,-.21)).to_track_quat('-Z','Y')
sc.camera=sc.objects['Guerite']
sc.render.resolution_y=round(sc.render.resolution_x/1.35)
sc['usage']='Détails V57 dans leur repère métrique. Choisir une caméra de détail et régler le rapport qui lui est associé. Ouvrir Mont-V57 pour le contexte complet.'
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
