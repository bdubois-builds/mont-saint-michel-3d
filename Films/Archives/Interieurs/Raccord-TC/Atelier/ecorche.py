"""Vue d'étude, côté ouest de l'avant-salle au plan D. Aucune maçonnerie ajoutée au master."""
from outils import *
import bmesh
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
sc=bpy.context.scene
sc.name='D • Avant-salle • Demi-volume ouest'
sc['Lecture']='X ≤ +0,16 m dans le repère local TC. Les faces refermées aux traits de coupe servent à la lecture des solides.'
sc['Source']=meta['master']
sc.render.engine='CYCLES';sc.cycles.use_denoising=True;sc.cycles.samples=64
sc.render.resolution_x=1920;sc.render.resolution_y=1080
def mat(name,color):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1)
    m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=m.diffuse_color
    bs.inputs['Roughness'].default_value=.82
    # Teinte de lecture sur les chants. Les voûtains sont parfois des coques ouvertes.
    # La face intérieure visible de ces coques est signalée sans la combler dans les mailles.
    nt=m.node_tree;mix=nt.nodes.new('ShaderNodeMixShader');geom=nt.nodes.new('ShaderNodeNewGeometry')
    sep=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(geom.outputs['Position'],sep.inputs[0])
    a=nt.nodes.new('ShaderNodeMath');a.operation='GREATER_THAN';a.inputs[1].default_value=.105
    nt.links.new(sep.outputs['X'],a.inputs[0])
    b=nt.nodes.new('ShaderNodeMath');b.operation='MULTIPLY'
    nt.links.new(geom.outputs['Backfacing'],b.inputs[0]);nt.links.new(a.outputs[0],b.inputs[1])
    em=nt.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(.426,.135,.066,1)
    nt.links.new(b.outputs[0],mix.inputs[0]);nt.links.new(bs.outputs[0],mix.inputs[1])
    nt.links.new(em.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],nt.nodes.get('Material Output').inputs[0])
    if name=='Plans de coupe':
        bs.inputs['Emission Color'].default_value=(.462,.151,.077,1);bs.inputs['Emission Strength'].default_value=.57
    return m
pierre=mat('Calcaire • étude',(.66,.586,.483))
terre=mat('Plans de coupe',(.445,.131,.064))
fond=mat('Sol',(.335,.318,.276))
relief=mat('Moulures',(.775,.692,.57))
for k,(nom,v,f) in objets.items():
    if not nom.startswith(('TC •','MV • Vestibule')) or v[:,0].min()>.16 or v[:,0].max()<-4: continue
    mesh=bpy.data.meshes.new(nom)
    mesh.from_pydata(v.tolist(),[],f.tolist());mesh.materials.append(relief if k in ('o056','o065') else fond if k=='o067' else pierre)
    mesh.materials.append(terre)
    bm=bmesh.new();bm.from_mesh(mesh)
    bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.000005)
    for pt,n in [((.16,0,0),(1,0,0)),((-4.,0,0),(-1,0,0)),((0,3.73,0),(0,1,0))]:
        result=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],dist=1.e-6,plane_co=pt,plane_no=n,clear_outer=True)
        edges=[e for e in result['geom_cut'] if isinstance(e,bmesh.types.BMEdge) and e.is_valid and e.is_boundary]
        if edges:
            for face in bmesh.ops.holes_fill(bm,edges=edges,sides=0)['faces']:
                if max(abs((p.co-Vector(pt)).dot(Vector(n))) for p in face.verts)<.0001:face.material_index=1
    bm.normal_update();bm.to_mesh(mesh);bm.free();mesh.update()
    if not len(mesh.polygons):continue
    o=bpy.data.objects.new(nom,mesh);sc.collection.objects.link(o)
    bev=o.modifiers.new('Accroche de lumière','BEVEL');bev.width=.004;bev.segments=2;bev.limit_method='ANGLE'
def point(o,p,q):
    sc.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.cameras.new('D • Vers le promenoir')
cam.type='ORTHO';cam.ortho_scale=10.32
o=bpy.data.objects.new(cam.name,cam)
point(o,(15,-3.3,5.26),(-1.55,.09,1.85));sc.camera=o
for i,(pos,flux,large,couleur) in enumerate([((4,-4,6),670,5,(1,.865,.685)),((2.8,4,3),330,4,(.77,.86,1)),((-3.8,1.82,2.1),72,1.25,(1,.74,.46))]):
    l=bpy.data.lights.new('Jour '+str(i+1),'AREA');l.energy=flux;l.shape='DISK';l.size=large;l.color=couleur
    point(bpy.data.objects.new(l.name,l),pos,(-.44,.23,1.3))
sc.world=bpy.data.worlds.new('Papier');sc.world.use_nodes=True
nt=sc.world.node_tree;bg=nt.nodes.get('Background');bg.inputs[0].default_value=(.86,.867,.84,1)
m=nt.nodes.new('ShaderNodeMath');m.operation='MULTIPLY_ADD';m.inputs[1].default_value=3.1;m.inputs[2].default_value=.295
nt.links.new(nt.nodes.new('ShaderNodeLightPath').outputs[0],m.inputs[0]);nt.links.new(m.outputs[0],bg.inputs[1])
for scr in bpy.data.screens:
    for ar in scr.areas:
        if ar.type=='VIEW_3D':
            a=ar.spaces.active;a.camera=o;a.overlay.show_overlays=False;a.region_3d.view_perspective='CAMERA'
            a.shading.color_type='MATERIAL';a.shading.show_cavity=True
bpy.ops.wm.save_as_mainfile(filepath=str(D/'Coupe-D.blend'),compress=True)
