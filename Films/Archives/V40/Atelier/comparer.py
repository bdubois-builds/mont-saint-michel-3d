"""Vues d'inspection Cycles. Modèle réouvert, sans végétation, façades et personnel."""
from pathlib import Path
import sys,bpy,numpy as np,math
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Atelier'/'Sud'))
from pierre import matiere
from couvertine import joint,axe
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;r=sc.render
r.engine='CYCLES';r.threads_mode='FIXED';r.threads=4
r.resolution_x=int(sys.argv[1]);r.resolution_y=round(r.resolution_x*.5625);r.resolution_percentage=100
r.image_settings.file_format='JPEG';r.image_settings.quality=96
sc.cycles.samples=int(sys.argv[2]);sc.cycles.max_bounces=3
sc.cycles.use_denoising=True;sc.cycles.seed=441
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.world=bpy.data.worlds.new('Ciel de contrôle');sc.world.use_nodes=True
sky=sc.world.node_tree.nodes['Background'];sky.inputs[0].default_value=(.745,.817,.95,1)
sky.inputs[1].default_value=1.05
light=bpy.data.lights.new('Jour','SUN');light.energy=3.6;light.angle=.17;light.color=(1,.874,.72)
ob=bpy.data.objects.new('Jour',light);sc.collection.objects.link(ob)
ob.rotation_euler=Vector((.55,.44,-.84)).to_track_quat('-Z','Y').to_euler()
def teinte(label,color):
    m=bpy.data.materials.new(label);m.use_nodes=True
    m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*color,1)
    return m
mat=[matiere('Joint',(.1,.092,.082),(.28,.248,.205),6,80,.9),matiere('Granite gris',(.135,.115,.09),(.47,.411,.35),4,68,.82,.005),matiere('Granite brun',(.088,.07,.048),(.344,.308,.257),7,89,.8),teinte('Fond',(.41,.42,.394)),teinte('Voie',(.27,.28,.27))]
donnees={}
def lire(base):
    a=np.load(root/(base+'.npz'))
    for pre in (['']if base!='volumes'else [str(i) for i in range(len(a.files)//3)]):
        V,A,B=(a[pre+k]for k in ['pts','ids','p'])
        T=V[A]
        c=np.add.reduceat(T,B[:,0],axis=0)/B[:,1,None]
        donnees[base+pre]=V,A,B,c
for base in ['mur-avant','mur-apres','pare-avant','pare-apres','volumes','sol','paves']:lire(base)
def charge(name,phase,centre,lim):
    if name.endswith('avant') and phase!='avant' or name.endswith('apres') and phase!='apres' or name.startswith('volumes')and phase!='apres':return
    V,A,B,c=donnees[name]
    masque=(np.linalg.norm(c[:,:2]-centre[:2],axis=1)<lim+(7 if name=='sol'else 2))
    if not masque.any():return
    I=np.where(masque)[0]
    R=B[I]
    loop=A[np.repeat(masque,B[:,1])]
    idx,loc=np.unique(loop,return_inverse=True)
    m=bpy.data.meshes.new(name);obj=bpy.data.objects.new(name,m)
    sc.collection.objects.link(obj)
    m.vertices.add(len(idx));m.vertices.foreach_set('co',V[idx].ravel())
    m.loops.add(len(loc));m.loops.foreach_set('vertex_index',loc.astype('i'))
    m.polygons.add(len(I));m.polygons.foreach_set('loop_start',(np.cumsum(R[:,1])-R[:,1]).astype('i'))
    for a in mat:m.materials.append(a)
    if name.startswith('mur'):k=(R[:,2]==2).astype(int)
    elif name.startswith('volumes'):k=R[:,2]
    else:k=np.full(len(R),3 if name=='sol' else 4 if name=='paves'else 2)
    m.polygons.foreach_set('material_index',k.astype('i'));m.update()
    if name.startswith('volumes'):
        m.materials[1]=joint(mat[1]);D=axe(V)
        uv=m.uv_layers.new(name='UVMap')
        xy=V[loop,:2];uv.data.foreach_set('uv',np.c_[xy@D/.82,V[loop,2]].astype('f').ravel())
    return obj
cam=bpy.data.cameras.new('Mesure');sc.camera=bpy.data.objects.new('Mesure',cam);sc.collection.objects.link(sc.camera)
cam.type='ORTHO'
vues={'Saint-Pierre':((95.28,-30.49,26.46),(.1,-.72,1),7.22),
      'Grande-Rue':((83.95,-46.1,26.31),(-.82,.33,1.16),7.24),
      'Jardin':((11.52,-77.2,35.30),(.25,-.72,1.18),8.40),
      'Chatelet':((46,61.36,49.26),(-1,.09,1.15),7.1),
      'Passage':((60.4,-88.1,14.48),(-.62,-1,1.6),6.4)}
for nom in sys.argv[3:] or vues:
    cible,vue,largeur=vues[nom]
    pos=Vector(cible);d=Vector(vue).normalized()
    sc.camera.location=pos+d*25;cam.ortho_scale=largeur;cam.clip_start=13.5;cam.clip_end=35
    sc.camera.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    for phase in ['avant','apres']:
        obs=[charge(name,phase,cible,largeur) for name in donnees]
        bpy.ops.mesh.primitive_plane_add(size=100,location=(cible[0],cible[1],cible[2]-1.4))
        obs.append(bpy.context.object);obs[-1].data.materials.append(mat[3])
        r.filepath=str(root/'Images'/(nom+'-'+phase+'.jpg'))
        bpy.ops.render.render(write_still=True)
        for ob in obs:
            if ob:bpy.data.meshes.remove(ob.data,do_unlink=True)
