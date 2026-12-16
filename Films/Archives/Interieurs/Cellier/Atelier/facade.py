"""Contrôler les raccords dans la maquette. Les caméras de contrôle ne sont pas enregistrées."""
from pathlib import Path
import bpy,sys
from mathutils import Vector as V
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'Atelier'))
from reperes import REP,JOURS
MURS=['Terrasse ouest et soubassements','Merveille • salle des Chevaliers']
bpy.ops.wm.open_mainfile(filepath=str(R/'Master-lie.blend'),load_ui=False,use_scripts=False)
sc=bpy.data.scenes['00 • Le Mont • master']
dg=bpy.context.evaluated_depsgraph_get()
dg.update()
interferences={}
inv=REP.inverted()
n=0
for c in JOURS:
    for h in (2.593,3.21,3.89,4.43,5.37,5.801,6.031,6.18):
        for u in (-.123,.086):
            p=V((c+u,-3.,h));q=V((c+u,-.209,h))
            for org,dir,dist in [(p,(0,1,0),(q-p).length),(V((c+u,2.,h)),(0,-1,0),2.118)]:
                ok,x,normal,j,o,m=sc.ray_cast(dg,REP@org,REP.to_3x3()@V(dir),distance=dist)
                n+=1
                if ok:interferences.setdefault(o.name,[]).append(tuple(round(t,3) for t in inv@x))
print('Intérieur des ébrasements',n,'trajets et',sum(map(len,interferences.values())),'obstacles')
for nom,pts in interferences.items():print(nom,pts[:4])
assert not interferences
assert not any(o.type=='LIGHT' and o.name.startswith('CL ') for o in sc.objects)
# Prendre les objets et matériaux du master. Pas de changement du fichier source.
s=bpy.data.scenes.new('Contrôle des percements')
bpy.context.window.scene=s
s.collection.children.link(bpy.data.collections['Cellier'])
for name in MURS+[o.name for o in sc.objects if o.name.startswith('Merveille • Chevaliers • travée')]:
    s.collection.objects.link(sc.objects[name])
s.world=bpy.data.worlds.new('Ciel gris de contrôle')
s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.679,.797,1.,1.)
s.world.node_tree.nodes['Background'].inputs[1].default_value=.877
m=bpy.data.lights.new('Lumière rasante','SUN')
m.energy=2.82;m.angle=.053;m.color=(1.,.888,.773)
o=bpy.data.objects.new(m.name,m);s.collection.objects.link(o)
o.rotation_euler=(REP.to_3x3()@V((-.841,-1.,-1.238))).to_track_quat('-Z','Y').to_euler()
s.render.engine='CYCLES';s.cycles.samples=9;s.cycles.use_denoising=True;s.cycles.max_bounces=6;s.cycles.denoising_use_gpu=False
s.render.threads_mode='FIXED';s.render.threads=3;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
for titre,a,b,focale,w,h in [('Nord',(-14.34,38.21,3.24),(-14.27,0.,3.914),42.,1136,390),('Detail',(-16.7,9.708,2.348),(-13.67,0.,4.147),48.,684,710)]:
    cam=bpy.data.cameras.new(titre);cam.lens=focale;cam.sensor_width=36
    ob=bpy.data.objects.new(titre,cam);s.collection.objects.link(ob)
    ob.location=REP@V(a);ob.rotation_euler=(REP@V(b)-ob.location).to_track_quat('-Z','Y').to_euler()
    s.render.resolution_x=w;s.render.resolution_y=h
    s.camera=ob
    s.render.filepath=str(R/'Rendus'/('Facade-'+titre+'.jpg'))
    bpy.ops.render.render(write_still=True,scene=s.name)

