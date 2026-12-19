"""Réouvrir l'étude sans accès à la V39. Contrôler cadrages, géométrie, images."""
import hashlib, json
from pathlib import Path
import bpy

racine=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(racine/'Modele/Terrasse-Chevet.blend'),load_ui=False,use_scripts=False)
print('Bibliothèques',[(x.filepath,x.users) for x in bpy.data.libraries])
print('Images',[(im.name,im.packed_file.size if im.packed_file else 0) for im in bpy.data.images])
for groupe in ('objects','meshes','materials','worlds','images','node_groups','lights','collections','cameras'):
    externes=[b.name for b in getattr(bpy.data,groupe) if b.library or b.is_missing]
    assert not externes,(groupe,externes[:10])
assert all(im.packed_file for im in bpy.data.images if im.source=='FILE')
assert len(bpy.data.scenes)==4
for sc in bpy.data.scenes:
    print(sc.name,sc.camera.name,len(sc.objects))
    essai=sc.name.endswith('Étude')
    assert len([o for o in sc.objects if o.name.startswith('Zinc • ')])==(0 if essai else 3)
    assert len([o for o in sc.objects if o.name.startswith('Essai • ')])==(3 if essai else 0)
    assert sum(o.name.startswith('Pinacle • ') for o in sc.objects)==40
    assert all(not o.hide_render for o in sc.objects)
    assert sc.world and sc.camera and sc.camera in sc.objects.values()
    assert all(len(o.data.polygons) for o in sc.objects if o.type=='MESH')
    assert len([o for o in sc.objects if o.type=='LIGHT' and not o.hide_render])==2
    if essai:
        col=sc.collection.children['Étude • Couverture minérale du chevet']
        assert not col.hide_render and not col.hide_viewport
        assert col['mesures']['ajours']['controle']['pieces_non_raccordees']==0
print('Validation Blender terminée')
if (racine/'Images/Terrasse-Etude.json').is_file():
    for vue in ('Terrasse','Galerie'):
        images=[]
        for etat in ('V39','Etude'):
            p=racine/f'Images/{vue}-{etat}.jpg'
            m=json.loads(p.with_suffix('.json').read_text())
            assert hashlib.sha256(p.read_bytes()).hexdigest()==m.pop('photo')
            m.pop('variante')
            images.append(m)
        assert images[0]==images[1]
        print('Contrôle des deux prises',vue,images[0]['taille'])
