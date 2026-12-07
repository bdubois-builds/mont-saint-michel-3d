"""Création non destructive d’une scène de promenade à partir des trois originaux."""
import sys,os,bpy as b
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from jonctions import *
from mathutils import Vector
import crypte_lien
village=D.scenes['Ateliers • Jour']
s=village
b.context.window.scene=s
if Path("bourg.py").exists():
 import bourg
 bourg.construire(s)
c=D.scenes["La Merveille"]
b.context.window.scene=c
c.frame_set(1)
if Path("Profondeurs.blend").exists():crypte_lien.ouvrir(c)
with D.libraries.load(str(Path("Abbatiale.blend").resolve()))as(src,out):out.scenes=src.scenes
a=out.scenes[0]
b.context.window.scene=a
a.frame_set(1)
def fix(block):
 if block.animation_data:block.animation_data_clear()
def frozen(s):
 fix(s)
 for o in list(s.objects):
  if o.type in ['CAMERA','LIGHT']:
   fix(o);fix(o.data)
frozen(a);frozen(c);frozen(village)
for o in a.objects:
 if o.parent is None:o.location.z+=DZ
b.context.view_layer.update()
west=a.objects['Portail de la façade occidentale']
k.MATS=list(west.data.materials)
blue=k.powder('Bleu ardoise • peinture à l’huile',(.033,.063,.089),.46)
lamp=k.powder('Verre • lueur de cire',(.77,.399,.141))
for node in lamp.node_tree.nodes:
 if node.type=='BSDF_PRINCIPLED':
  node.inputs['Emission Color'].default_value=(1,.519,.112,1)
  node.inputs['Emission Strength'].default_value=4.3
k.MATS.extend([blue,lamp])
for ob in (west,a.objects['Bas-côté • fenêtres et voûtes d’arêtes'],a.objects['Bas-côté • fenêtres et voûtes d’arêtes.007']):
 supprimer(ob,lambda p,m,i:((m==6)|(m==8))&(p[i,2]<BASE+(4.38 if ob==west else 3.66)))
# Ébrasement oblique. La partie médiane rejoint la position mesurée de la baie dans le parement.
p=coords(west)
p[:,0]+=W*np.clip((4.66-abs(p[:,0]))/2.61,0,1)
# Reculer le dos de l'embrasure de façon à ce qu'aucun parement ne dépasse sur le parvis.
p[:,1]=np.minimum(p[:,1],.54)
west.data.vertices.foreach_set('co',p.ravel());west.data.update()
b.context.window.scene=c
entaille(c.objects["Transept • banquettes, embrasures et pierres de taille"],N,19.535,-DZ,.752,2.763)
b.context.window.scene=s
def oldportal(p,m,i):
 x,y,z=relatif(p)[i].T
 return (np.abs(y-W)<1.25)&(z<3.84)&((m==1)|(m==2)|(m==3)|(m==4))
supprimer(s.objects["Façade occidentale • parement et arcatures"],oldportal)
import fond;fond.degager(s)
for name in ["Cloître","Patine • sculpture du cloître"]:
 col=D.collections[name];s.collection.children.unlink(col);col.use_fake_user=False
for ob in list(s.objects):
 if ob.name.startswith("Pleine mer"):fix(ob);ob.location.z=5.95
 if ob.name.startswith(('Cloître • sol, grilles','Archange • référence')):D.objects.remove(ob,do_unlink=True)
def haut(p):
 x,y,z=relatif(p).T
 u,v=local(*p[:,:2].T)
 clo=(u> -13.10)&(u<14.36)&(v> -10.07+.08*u)&(v<10.68)&(z>=-DZ-.216)
 ref=(u>=14.32)&(u<51.)&(v>-1.93)&(v<9.04)&(z>=-DZ-.20)&(z<14.)
 esc=(np.abs(x-N)<1.55)&(y>9.37)&(y<19.91)&(z>=-DZ-.21)&(z<=3.79)
 step=(np.abs(x-S)<1.50)&(y< -8.76)&(y> -10.49)&(z>=-.16)&(z<=3.85)
 ay=np.abs(y)
 nave=(x>=-35.87)&(x<=-11.57)&(ay<9.56)&((z<7.58)|((ay<5.03)&(z<19.38)))
 tran=(x>=-11.90)&(x<=-.91)&(ay<19.42)&(z<np.where(ay<5.,21.75,17.09))
 d=np.hypot(np.maximum(0,x-8.61),y)
 choir=(x> -1.52)&(d<np.where(z<11.37,14.1,5.66))&(z<24.65)
 port=(x< -35.27)&(x> -36.88)&(abs(y-W)<1.4)&(z<3.86)
 return clo|ref|esc|step|((z>=-.19)&(nave|tran|choir|port))
scan=['Merveille','Abbatiale','Châtelet et logis','Tribunes et bâtiments monastiques','Flèche et clocher','Terrasse ouest et soubassements','Versants et grève du Mont']
for o in list(s.objects):
 if o.name in scan or o.name.startswith(('Merveille •','Merveille ouest','Clair-étage','Arcs-boutants')):
  supprimer(o,lambda p,m,i:(haut(p)|crypte_lien.interieur(p))[i])
if Path("degre.py").exists():
 import degre
 degre.construire(s)
for ob in list(c.objects):
 # Élévations simplifiées du décor extérieur en double avec les volumes de l'église.
 if ob.name.startswith(('Clocher • abat','Nef romane, chevet','Pinacles à crochets','Terrasse de l’ouest','Bras nord du transept')) or (ob.type=='MESH' and ob.matrix_world.translation.z>150):
  D.objects.remove(ob,do_unlink=True)
def annex(src,title,selection=None):
 cc=D.collections.new(title);s.collection.children.link(cc)
 for child in src.collection.children:
  if selection is None or child.name.startswith(selection):cc.children.link(child)
 for ob in src.collection.objects:
  if ob.type=='EMPTY':cc.objects.link(ob)
 return cc
abb=annex(a,'Église haute')
clo=annex(c,'Cloître et réfectoire',('Merveille • cloître détaillé','Observatoire •','Lumière • reflets'))
if Path("Profondeurs.blend").exists():
 with D.libraries.load(str(Path("Profondeurs.blend").resolve()))as(source,dest):dest.scenes=source.scenes
 dep=dest.scenes[0];frozen(dep)
 annex(dep,'Salles basses')
 D.scenes.remove(dep)
D.scenes.remove(c)
D.scenes.remove(a)
links=D.collections.new('Portails et passage du cloître')
s.collection.children.link(links)
for d,theta in [(1,.14),(-1,.072)]:
 vantail(links,'Portail ouest • chêne et bleu de Prusse',-35.718,W+d*1.012,.057,-d*theta,1.073,3.609,-d,True)
 vantail(links,'Porte du Saut-Gaultier • battant à panneaux',S+d*1.14,-9.61,.022,pi/2+d*.105,1.183,3.593,d)
liaison(links)
m=k.Work()
for j in [-1,0,1]:
 y=W+.77*j
 m.box(-35.878,-35.63,y-.383,y+.383,-.14,.051,0)
finish(m,links,'Raccord du seuil • pierre bouchardée',bevel=.007)
s.name='La Traversée'
s.timeline_markers.clear()
s.render.engine='CYCLES'
s.cycles.samples=100;s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=True
s.cycles.max_bounces=7;s.cycles.diffuse_bounces=3;s.cycles.volume_bounces=1
s.cycles.transparent_max_bounces=12
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96
s.view_settings.view_transform="AgX";s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=.44
sun=D.objects['Soleil • lumière rasante']
# Le soleil de l'église reste isolé des décors opaques de la maquette aérienne.
sun.light_linking.receiver_collection=abb
sun.light_linking.blocker_collection=abb
sun.data.energy=31.5
for ob in list(abb.all_objects):
 if ob.type=='LIGHT' and ob.data.type!='SUN':ob.data.energy*=2.71
 if ob.name.startswith('Atmosphère de l’abbatiale'):
  ob.hide_viewport=True
  nodes=ob.data.materials[0].node_tree
  fix(nodes)
  next(n for n in nodes.nodes if n.type=='VOLUME_SCATTER').inputs['Density'].default_value=.0032
for ob in list(s.objects):
 if ob.name.startswith("Pleine mer"):fix(ob);ob.location.z=5.95
 if ob.type=='CAMERA':
  ob.data.clip_end=70000
  ob.data.clip_start=.03
 if ob.name.startswith("Soleil du sud-ouest"):ob.data.energy=3.65
 if ob.name.startswith("Réverbération • nord") and ob.type=='LIGHT':ob.data.energy=.59
s.use_nodes=False
s.frame_set(1)
cam=D.cameras.new("Marche • perspective humaine");cam.lens=21;cam.clip_end=70000;cam.clip_start=.025
o=D.objects.new("Traversée • plan-séquence",cam);s.collection.objects.link(o);s.camera=o
o.location=nef(-51,W,1.54);o.rotation_euler=(pi/2+.14,0,ANG-pi/2)
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  q=area.spaces.active;q.region_3d.view_perspective='CAMERA';q.shading.type='SOLID'
  q.overlay.show_overlays=False;q.clip_start=.025;q.clip_end=70000
  q.shading.color_type='TEXTURE'
s.render.resolution_x=2560;s.render.resolution_y=1440;s.render.resolution_percentage=100
if Path("sequence.py").exists():
 import sequence
 sequence.construire(s)
b.context.preferences.filepaths.save_version=0
if Path("preparer.py").exists():exec(Path("preparer.py").read_text())
D.orphans_purge(do_recursive=True)
b.ops.file.pack_all()
b.ops.wm.save_as_mainfile(filepath=str(Path(os.getenv('CIBLE','Traverse.blend')).resolve()),compress=True)
print("Sauvegarde",s.name,len(s.objects))
