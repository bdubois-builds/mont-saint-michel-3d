"""Visuels de contrôle, en lumière rasante et matériaux de lecture communs sur les triangles réouverts."""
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

vues={'Haut':((43.48,47.08,53.05),(.535,.39,1.45),21.25),
      'Jardin':((42.84,48.26,51.57),(-.38,1,.39),22.25),
      'Est':((45.6,45.46,51.78),(1,.25,.36),21.5),
      'Porche':((51.24,43.38,49.05),(-1,-.114,.035),15.5),
      'Ronde':((46.90,44.38,53.42),(-1,.03,.35),22),
      'Sortie':((43.27,44.89,48.72),(-.585,.816,.11),17)}
for nom in (sys.argv[3:] or vues):
    cible,vue,largeur=vues[nom];pos=Vector(cible);d=Vector(vue).normalized()
    if nom in ('Porche','Sortie','Ronde'):
        cam.type='PERSP';sc.camera.location=pos;cam.lens=largeur;cam.clip_start=.035;cam.clip_end=90
        largeur=18;sc.camera.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
        sky.inputs[1].default_value=1.65;sc.view_settings.exposure=1. if nom!='Ronde' else .25
    else:
        cam.type='ORTHO';sc.camera.location=pos+d*80;cam.ortho_scale=largeur;cam.clip_start=1;cam.clip_end=160
        sc.camera.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
        sky.inputs[1].default_value=.94;sc.view_settings.exposure=.15
    for phase in (['apres'] if __import__('os').getenv('SIMPLE') else ['avant','apres']):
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
