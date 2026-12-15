"""Contrôles géométriques, optiques et de cadrage après réouverture du fichier autonome."""
import bpy,sys,math,bmesh,collections
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from pathlib import Path
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p))
from parcours import pose,plans
bpy.ops.wm.open_mainfile(filepath=str(p.parent/'Crypte-Saint-Martin.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene
assert s.name=='Crypte Saint-Martin'
assert not bpy.data.libraries and not [i for i in bpy.data.images if not i.packed_file and i.source=='FILE']
assert all(not o.visible_transmission and not o.visible_glossy for o in s.objects if o.type=='LIGHT')
print('Blender',bpy.app.version_string,'•',len(s.objects),'objets •',len(bpy.data.materials),'matériaux')
print('Bibliothèques externes',len(bpy.data.libraries))
print('Lampes exclues des réflexions et transmissions',sum(o.type=='LIGHT' for o in s.objects))
print('Panneaux de verre sans émission',sum(m.name.startswith('SM • Verre soufflé') and m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value==0 for m in bpy.data.materials))
m=s.objects['SM • Repère du transept sud'].matrix_world.copy()
print('Origine du repère en mètres',tuple(round(f,4) for f in m.translation))
dg=bpy.context.evaluated_depsgraph_get()
dg.update()
inv=m.inverted()
geometries=[]
nb=0
for o in s.objects:
    if o.type!='MESH':continue
    assert o.data.materials and all(o.data.materials)
    assert not o.data.validate(),o.name
    nb+=len(o.data.polygons)
    ev=o.evaluated_get(dg)
    geometries.append((o.name,BVHTree.FromObject(o,dg),ev.matrix_world.inverted()@m))
print('Polygones avant modificateurs',nb,'• maillages contrôlés',len(geometries))
def distance(p):
    return min(((b.find_nearest(t@p,5.)[-1] or 5),k) for k,b,t in geometries)
cams=[o for o in s.objects if o.type=='CAMERA']
assert len(cams)==12
print('Dégagement minimal des douze vues fixes',round(min(distance(inv@o.matrix_world.translation)[0] for o in cams),3),'m')
def lancer(p,v):
    h,q,n,j,o,mw=s.ray_cast(dg,m@V(p),m.to_3x3()@V(v),distance=22)
    return h,(inv@q if h else None),o.name if h else 'vide'
def nommer(p,d):
    h,q,n=lancer(p,d)
    print('Sonde',p,'direction',d,'•',n,'•',tuple(round(x,3) for x in q) if h else 'ouvert')
    assert h and 'SM •' in n
    return q
for x in [-3.68,-1.48,.05,1.34,3.04,4.36,5.42,6.73]:
    up=nommer((x,-.32,2.808),(0,0,1))
    assert up.z>4.83
for y in [-2.,0.,2.4]:
    nommer((-1.826,y,1.635),(0,0,-1))
for z in [1.42,2.03,2.819,3.42,4.09,4.32,4.56,5.05,5.45,5.8,6.]:
    q=nommer((3.635,-.716,z),(1,0,0))
    assert q.x>4.2
for k in range(5):
    q=nommer((2.672+.26*k,3.065,2.24),(0,0,-1))
    assert abs(q.z-.152*(k+1))<.021
prises=0;vides=0
for o in cams:
    for i in range(21):
        for j in range(13):
            u=2*(i+.5)/21-1;v=2*(j+.5)/13-1
            d=o.matrix_world.to_3x3()@V((u*18,(v*.3125+o.data.shift_y)*36,-o.data.lens))
            h,*_=lancer(inv@o.matrix_world.translation,inv.to_3x3()@d.normalized())
            prises+=1;vides+=not h
print('Sondes de cadrage en contact avec le décor',prises-vides,'sur',prises,'• ouvertures directes sur le monde',vides)
f=bpy.data.scenes['Saint-Martin • Parcours 15 s']
bpy.context.window.scene=f
bpy.context.view_layer.update()
cameras=[o for o in f.objects if o.type=='CAMERA' and o.name.startswith('SM • ')]
assert len(cameras)==3 and f.frame_end==360
for j,(a,b,titre,foc) in enumerate(plans):
    cam=next(k for k in cameras if titre in k.name)
    distances=[]
    for frame in range(a,b+1):
        idx,position,rot,net=pose(frame)
        distances.append(distance(position)[0])
        if frame in (a,(a+b)//2,b):
            f.frame_set(frame)
            assert (cam.location-position).length<.001,(cam.name,frame,cam.location[:],position[:])
            assert abs(cam.rotation_quaternion.dot(rot))>.9999
    print(titre,'• images',a,'à',b,'• marge minimale',round(min(distances),3),'m')
    assert min(distances)>.10
print('Contrôle terminé.')

