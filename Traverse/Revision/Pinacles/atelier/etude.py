"""Copie légère de travail. Les pièces restent dans leur repère d'assemblage."""
import json, sys
from pathlib import Path
import bpy
from mathutils import Vector
import balustrade, cadres, essai, assembler

def creer(source,dest):
    if dest.exists():raise FileExistsError(dest)
    ops=json.loads((source.parent/'mesures/operations.json').read_text())
    assert assembler.sha(source)==ops['sha256']
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.name='Étude • pinacles du chevet'
    noms=[v['objet']for v in ops['pinacles']['ouvrages']]
    supports=sorted(essai.zones())+[balustrade.SOURCE,'Chevet • claveaux, chaperons et retombées']
    with bpy.data.libraries.load(str(source),link=False) as (base,charge):
        charge.objects=noms+[balustrade.NOM]+supports
    def groupe(n,color):
        c=bpy.data.collections.new(n)
        s.collection.children.link(c);c.color_tag='COLOR_0'+str(color)
        return c
    pin=groupe('01 • Pinacles',3)
    bal=groupe('02 • Garde-corps ajouré',4)
    piles=groupe('03 • Piles, arcs et terrasse',5)
    studio=groupe('04 • Éclairage d’étude',2)
    for o in charge.objects:
        assert o
        (pin if o.name in noms else bal if o.name==balustrade.NOM else piles).objects.link(o)
    s.world=bpy.data.worlds.new('Ciel gris • étude')
    s.world.use_nodes=True
    bg=next(n for n in s.world.node_tree.nodes if n.type=='BACKGROUND')
    bg.inputs['Color'].default_value=(.59,.66,.76,1.)
    bg.inputs['Strength'].default_value=.72
    sun=bpy.data.lights.new('Éclairage d’étude','SUN')
    sun.energy=3.45;sun.angle=.079
    sun.color=(1.,.92,.81)
    src=bpy.data.objects.new(sun.name,sun);studio.objects.link(src)
    src.rotation_euler=Vector((-.65,.45,-.62)).to_track_quat('-Z','Y').to_euler()
    cadres.installer(s)
    s.camera=s.objects['Pinacles • 14-Parapet']
    s.render.engine='CYCLES';s.cycles.samples=20
    s.render.resolution_x=1128;s.render.resolution_y=708
    s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG'
    s.view_settings.view_transform='AgX'
    for e in bpy.data.screens:
        for area in e.areas:
            if area.type!='VIEW_3D':continue
            v=area.spaces.active
            v.overlay.show_overlays=False
            v.shading.light='STUDIO'
            v.shading.show_cavity=True
            v.shading.cavity_type='BOTH'
            v.region_3d.view_location=(22,4.5,101)
            v.region_3d.view_distance=36
            v.region_3d.view_rotation=Vector((-.73,.75,-.34)).to_track_quat('-Z','Y')
            v.clip_start=.015;v.clip_end=3000
    text=bpy.data.texts.new('Read me • Pinnacles')
    text.write('Isolated study in the original coordinate system. The forty crowns are in collection 01. Hide 03 to inspect them alone. The flying buttresses are shown without the rest of the church. Use Traverse-Pinacles.blend for the full context, original light and animated walk.\n')
    text.write('Drones-Center (2022) for the Centre des monuments nationaux. Survey under CC BY 4.0. Derived geometry and interpretation. See the accompanying model credits.\n')
    text.use_fake_user=True
    assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,copy=True)
    bpy.ops.wm.open_mainfile(filepath=str(dest),load_ui=False,use_scripts=False)
    etude=bpy.context.scene
    assert len([o for o in etude.objects if o.type=='MESH'])==len(noms)+1+len(supports)
    imgs=[i for i in bpy.data.images if i.source=='FILE']
    assert all(len(i.packed_files) for i in imgs)
    etude.render.resolution_percentage=55;etude.cycles.samples=5
    etude.render.threads_mode='FIXED';etude.render.threads=3
    etude.render.filepath=str(dest.with_suffix('.png'))
    bpy.ops.render.render(write_still=True)
    print(dest.name,len(imgs),'images incorporées',assembler.sha(dest))

if __name__=='__main__':creer(*(Path(x).resolve() for x in sys.argv[1:]))
