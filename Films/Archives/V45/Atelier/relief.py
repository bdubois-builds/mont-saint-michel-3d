"""Vues de contrôle calculées à partir des triangles extraits du fichier rouvert."""
import bpy,sys,numpy as np,math
from mathutils import Vector
from secteur import geometrie,D
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
r=sc.render;r.engine='CYCLES';r.threads_mode='FIXED';r.threads=4
r.resolution_x=int(sys.argv[1]);r.resolution_y=round(r.resolution_x*.6);r.resolution_percentage=100
r.image_settings.file_format='JPEG';r.image_settings.quality=96
sc.cycles.samples=int(sys.argv[2]);sc.cycles.max_bounces=3;sc.cycles.use_denoising=True
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.world=bpy.data.worlds.new('Horizon');sc.world.use_nodes=True
sky=sc.world.node_tree.nodes['Background'];sky.inputs[0].default_value=(.69,.82,.97,1)
sky.inputs[1].default_value=.92
light=bpy.data.lights.new('Jour','SUN');light.energy=4;light.angle=.14;light.color=(1,.86,.69)
ob=bpy.data.objects.new('Jour',light);sc.collection.objects.link(ob)
ob.rotation_euler=Vector((-.84,-.58,-.91)).to_track_quat('-Z','Y').to_euler()
def mat(label,c):
    m=bpy.data.materials.new(label);m.use_nodes=True
    n=m.node_tree.nodes;bs=n.get('Principled BSDF');L=m.node_tree.links.new
    t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=4;t.inputs['Detail'].default_value=6
    L(n.new('ShaderNodeNewGeometry').outputs['Position'],t.inputs['Vector'])
    k=n.new('ShaderNodeValToRGB')
    for el,i,st in zip(k.color_ramp.elements,[.51,1.36],[.24,.75]):
        el.position=st;el.color=(*[v*i for v in c],1)
    L(t.outputs['Fac'],k.inputs[0]);L(k.outputs[0],bs.inputs['Base Color'])
    return m
palette=[mat(str(i),c)for i,c in enumerate([(.44,.378,.30),(.345,.292,.236),(.52,.458,.377),(.117,.15,.19),(.17,.18,.19),(.047,.054,.048),(.36,.34,.29),(.37,.445,.452),(.24,.253,.225)])]
cam=bpy.data.cameras.new('Contrôle');sc.camera=bpy.data.objects.new('Contrôle',cam);sc.collection.objects.link(sc.camera)
cam.type='ORTHO'

vues={'Est':((43,23.21,63.65),(1,.255,.086),33.5),
    'Aplomb':((41.27,22.17,64),(.118,.022,1.),23.6),
    'Ronde':((47.72,25.61,76.61),(-.854,-.441,-.745),31),
    'Cour':((49.78,27.16,54.76),(-1,-.493,1.793),18),
    'Bandeau':((50.89,25.51,68.44),(-1,-.223,-.272),27),
    'Dallage':((40.51,20.395,74.1),(-.26,.488,-1),20),
    'Ensemble':((43.8,22.06,65.06),(.913,.585,.706),37.5)}
for nom in (sys.argv[3:] or list(vues)):
    cible,vue,largeur=vues[nom];pos=Vector(cible);d=Vector(vue).normalized()
    if nom in ('Cour','Ronde','Dallage','Bandeau'):
        cam.type='PERSP';sc.camera.location=pos;cam.lens=largeur;cam.clip_start=.035;cam.clip_end=90
        largeur=18;sc.camera.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
        sky.inputs[1].default_value=1.65;sc.view_settings.exposure=.72
    else:
        cam.type='ORTHO';sc.camera.location=pos+d*80;cam.ortho_scale=largeur;cam.clip_start=1;cam.clip_end=160
        sc.camera.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
        sky.inputs[1].default_value=.94;sc.view_settings.exposure=.15
    for phase in (__import__('os').getenv('PHASE', 'avant,apres').split(',')):
        objets=[]
        for i,n,V,F,p,m in geometrie(phase):
            X=V[F].mean(1)
            I=(np.linalg.norm(X[:,:2]-cible[:2],axis=1)<largeur*1.35)&(X[:,2]>2)
            if not I.any() or any(q in n for q in ['mousses','Arbre','Buisson','herbes']):continue
            u,j=np.unique(F[I].ravel(),return_inverse=True)
            a=bpy.data.meshes.new(n);o=bpy.data.objects.new(n,a);sc.collection.objects.link(o);objets.append(o)
            a.vertices.add(len(u));a.vertices.foreach_set('co',V[u].ravel())
            a.loops.add(len(j));a.loops.foreach_set('vertex_index',j.astype('i'))
            a.polygons.add(len(j)//3);a.polygons.foreach_set('loop_start',np.arange(0,len(j),3,dtype='i'))
            for mt in palette:a.materials.append(mt)
            sl=n.lower()
            k=7 if 'baie • relief' in sl else 8 if 'versants' in sl else 5 if any(x in sl for x in ('grilles','menuiseri','baies ','pans de bois','vitrage')) else 3 if any(x in sl for x in ('couverture','versant ouest','logis • couv','ardoise')) else 6 if any(x in sl for x in ('pavés','dallage','dalles','fond de cour')) else -1
            if n.startswith('V45'):
                k=5 if ('06 ·' in n or '12 ·' in n) else 6 if '11 ·' in n else 2 if '10 ·' in n else 1
            if n.startswith('V44'):
                if '08 ·' in sl:k=3
                if '06 ·' in sl or '09 ·' in sl:k=5
                if '05 ·' in sl:k=6
            if n.startswith('V43'):
                if '04 ·' in sl or '07 ·' in sl:k=2
                if '10 ·' in sl:k=5
            if n.startswith('V42'):
                if '08 ·' in sl:k=3
                if '09 ·' in sl:k=5
                if '10 ·' in sl:k=6
                if '02 ·' in sl:k=2
            a.polygons.foreach_set('material_index' ,(np.full(I.sum(),k) if k>=0 else m[I]%3).astype('i'));a.update()
        bpy.ops.mesh.primitive_plane_add(size=350,location=(cible[0],cible[1],5.74))
        objs=bpy.context.object;objets.append(objs);objs.data.materials.append(palette[7])
        r.filepath=str(D/'Images'/(nom+'-'+phase+'.jpg'));bpy.ops.render.render(write_still=True)
        for o in objets:bpy.data.meshes.remove(o.data,do_unlink=True)
