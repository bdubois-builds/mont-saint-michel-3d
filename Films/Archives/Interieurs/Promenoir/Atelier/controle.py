"""Validation de la salle, des quatre jours et de l'animation après réouverture du .blend."""
import bpy,sys,math,collections
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p))
from promenade import FICHIER,PLANS,pose
from taille import AXES
from facades import JOURS
bpy.ops.wm.open_mainfile(filepath=str(FICHIER),use_scripts=False,load_ui=True)
s=bpy.context.scene
assert s.name=='Le Promenoir des moines',s.name
assert len(bpy.data.scenes)==2
assert not bpy.data.libraries and not any(bpy.utils.blend_paths(absolute=True,packed=False))
print('Promenoir des moines • Blender',bpy.app.version_string,'• fichier autonome')
print('Scène initiale',s.name,'• caméra',s.camera.name)
print('Images fixes',s.render.resolution_x,'×',s.render.resolution_y,'•',s.cycles.samples,'échantillons maximum')
assert s.camera.name.startswith('Pm. 01 ')
meshes=[o for o in s.objects if o.type=='MESH']
lights=[o for o in s.objects if o.type=='LIGHT']
assert all(not o.visible_transmission and not o.visible_glossy for o in lights)
colonnes=[o for o in meshes if 'fût monolithe' in o.name]
voutes=[o for o in meshes if '• chaux sur maçonnerie' in o.name]
assert len(colonnes)==5 and len(voutes)==12
assert len([o for o in s.objects if o.type=='CAMERA'])==12
print(len(meshes),'maillages •',sum(len(o.data.polygons) for o in meshes),'faces avant modificateurs •',len(bpy.data.materials),'matériaux')
print('5 supports libres, 12 croisées, 12 caméras fixes et',len(lights),'sources exclues des reflets et des rayons de transmission.')
root=s.objects['Promenoir • repère de la Merveille']
inv=root.matrix_world.inverted()
deg=bpy.context.evaluated_depsgraph_get()
verts=[];faces=[];noms=[]
for o in meshes:
    assert o.data.materials[:] and all(o.data.materials[:])
    assert not o.data.validate(verbose=True)
    ob=o.evaluated_get(deg);me=ob.data;M=inv@ob.matrix_world
    k=len(verts);verts.extend(M@v.co for v in me.vertices)
    faces.extend(tuple(a+k for a in f.vertices) for f in me.polygons)
    noms.extend([o.name]*len(me.polygons))
bvh=BVHTree.FromPolygons(verts,faces)
def vise(pos,d):
    p,n,j,dist=bvh.ray_cast(V(pos),V(d).normalized(),70)
    return noms[j] if p is not None else None,dist
for i,b in enumerate(JOURS):
    total=0
    for ix in range(4):
        for iz in range(5):
            xx=b.x+(b.r-.174)*(.5*ix-.75)
            h=b.naissance-b.bas
            z=b.bas+h*(iz*.18+.123)
            n,d=vise((xx,2.918,z),(0,1,0))
            if n and 'vitrages' in n:total+=1
    print(f'Jour {i+1} • {total}/20 sondes atteignent le verre, les autres touchent les fers ou la pierre.')
    assert total>=12
# Balayage sphérique à hauteur du regard, en incluant les deux côtés de la trémie.
origines=[((a+b)/2,y,1.589) for a,b in zip(AXES,AXES[1:]) for y in (1.314,-1.23)]
origines+=[(20.9,-2.23,.54),(18.58,-2.074,-1.35)]
echecs=[];nb=0
for i,ori in enumerate(origines):
    for k in range(2880):
        z=2*(k+.5)/2880-1;theta=k*2.39996322973
        r=math.sqrt(1-z*z);v=V((r*math.cos(theta),r*math.sin(theta),z))
        a,b=vise(ori,v);nb+=1
        if not a:echecs.append((i,[round(n,3) for n in v]))
print('Échantillonnage depuis',len(origines),'points •',nb,'rayons de contrôle •',len(echecs),'sorties sans intersection.')
if echecs:print('À inspecter',echecs[:8])
film=bpy.data.scenes['Promenoir • Parcours 15 s']
bpy.context.window.scene=film
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
assert (film.frame_end-film.frame_start+1)*film.render.fps_base/film.render.fps==15.
print('Parcours • 360 images à 24 i/s •',film.render.resolution_x,'×',film.render.resolution_y)
for k in (1,2):
    for o in s.objects:
        if o.type=='CAMERA' and o.name.startswith('Pm. %02d'%k):
            print(o.name,'• visée de l’axe central',vise(o.location,o.rotation_euler.to_matrix()@V((0,0,-1)))[0])
for a,b,nom,f in PLANS:
    dist=[];regard=[];du=[]
    for i in range(a,b+1):
        film.frame_set(i)
        assert film.camera.name==nom,(i,film.camera.name)
        dg.update();o=film.camera.evaluated_get(dg)
        x,q,_=pose(i);pos=inv@o.matrix_world.translation
        assert (pos-x).length<.0001 and abs(o.rotation_quaternion.dot(q))>.9999
        dist.append(bvh.find_nearest(pos)[-1])
        regard.append(vise(pos,q@V((0,0,-1)))[1])
        if i>a:du.append((pos-p0).length)
        p0=pos
    print(f'Images {a:03d}–{b:03d} • {nom} • {min(dist):.3f} m de distance minimale aux surfaces • visée centrale ≥ {min(regard):.3f} m • avance ≤ {max(du)*24:.2f} m/s')
    assert min(dist)>.27 and min(regard)>.8
print('Contrôles terminés. Les sondes mesurent le maillage et la trajectoire. Elles ne certifient pas les dimensions historiques.')
