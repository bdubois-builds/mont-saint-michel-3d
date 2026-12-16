"""Contrôler les raccords dans la maquette. Les caméras de contrôle ne sont pas enregistrées."""
from pathlib import Path
import bpy,sys
from mathutils import Vector as V
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'Atelier'))
from reperes import REP,FENETRES,axe
from percements import MURS
bpy.ops.wm.open_mainfile(filepath=str(R/'Master-lie.blend'),load_ui=False,use_scripts=False)
sc=bpy.data.scenes['00 • Le Mont • master']
dg=bpy.context.evaluated_depsgraph_get()
dg.update()
interferences={}
inv=REP.inverted()
n=0
for f in FENETRES:
    face,c,b,d,r=f
    v=V((1,0,0)) if face=='E' else V((0,1,0))
    for h in (.67,1.143,1.622,2.59,3.25,3.85,4.83,5.37):
        for u in (-.123,.086):
            p=V(axe(f,.024,u,h))
            q=V(axe(f,d-.393,u,h))
            ok,x,normal,j,o,m=sc.ray_cast(dg,REP@p,REP.to_3x3()@(q-p).normalized(),distance=(q-p).length-.001)
            n+=1
            if ok:interferences.setdefault(o.name,[]).append(tuple(round(t,3) for t in inv@x))
print('Intérieur des ébrasements',n,'trajets et',sum(map(len,interferences.values())),'obstacles')
for nom,pts in interferences.items():print(nom,pts[:4])
assert not interferences
assert not any(o.type=='LIGHT' and o.name.startswith('AU ') for o in sc.objects)
# Prendre les objets et matériaux du master. Pas de changement du fichier source.
s=bpy.data.scenes.new('Contrôle des percements')
bpy.context.window.scene=s
s.collection.children.link(bpy.data.collections['Aumônerie'])
for name in MURS+[o.name for o in sc.objects if o.name.startswith('Merveille • Hôtes • travée') or o.name=='Merveille • mur des Hôtes']:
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
for titre,a,b,focale,w,h in [('Nord',(17.39,47.78,3.1),(17.48,7.07,3.39),39.,1136,390),('Est',(57.32,-.354,2.155),(36.1,.431,3.08),48.,760,526)]:
    cam=bpy.data.cameras.new(titre);cam.lens=focale;cam.sensor_width=36
    ob=bpy.data.objects.new(titre,cam);s.collection.objects.link(ob)
    ob.location=REP@V(a);ob.rotation_euler=(REP@V(b)-ob.location).to_track_quat('-Z','Y').to_euler()
    s.render.resolution_x=w;s.render.resolution_y=h
    s.camera=ob
    s.render.filepath=str(R/'Rendus'/('Facade-'+titre+'.jpg'))
    bpy.ops.render.render(write_still=True,scene=s.name)

