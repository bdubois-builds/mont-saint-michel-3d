"""Validation de la salle, des dégagements et de l'animation après réouverture du .blend."""
import bpy,sys,math,collections
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p))
from promenade import FICHIER,PLANS,pose
from treuil import Y,Z,X,L,R
bpy.ops.wm.open_mainfile(filepath=str(FICHIER),use_scripts=False,load_ui=True)
s=bpy.context.scene
assert s.name=='La salle de la Roue',s.name
assert len(bpy.data.scenes)==2
assert not bpy.data.libraries and not any(bpy.utils.blend_paths(absolute=True,packed=False))
print('Salle de la Roue • Blender',bpy.app.version_string,'• fichier autonome')
print('Scène initiale',s.name,'• caméra',s.camera.name)
print('Images fixes',s.render.resolution_x,'×',s.render.resolution_y,'•',s.cycles.samples,'échantillons maximum')
assert s.camera.name.startswith('R. 01 ')
meshes=[o for o in s.objects if o.type=='MESH']
lights=[o for o in s.objects if o.type=='LIGHT']
assert all(not o.visible_transmission and not o.visible_glossy for o in lights)
assert all(not o.visible_camera for o in lights)
assert len([o for o in s.objects if o.type=='CAMERA'])==12
assert len([o for o in meshes if o.name.startswith('Berceau')])==3
print(len(meshes),'maillages •',sum(len(o.data.polygons) for o in meshes),'faces avant modificateurs •',len(bpy.data.materials),'matériaux')
print('3 berceaux, 12 caméras fixes et',len(lights),'sources exclues du champ, des reflets et des rayons de transmission.')
root=s.objects['Roue • axe du poulain']
inv=root.matrix_world.inverted()
deg=bpy.context.evaluated_depsgraph_get()
# Une BVH par objet sur les maillages évalués, biseaux compris.
import bmesh
arbres={}
for o in meshes:
    assert o.data.materials[:] and all(o.data.materials[:])
    assert not o.data.validate(verbose=True)
    ob=o.evaluated_get(deg)
    b=bmesh.new();b.from_mesh(ob.data);b.transform(inv@ob.matrix_world)
    arbres[o.name]=BVHTree.FromBMesh(b);b.free()
def vise(pos,d):
    dist=70.;nom=None
    v=V(d).normalized()
    for n,a in arbres.items():
        pt,_,j,h=a.ray_cast(V(pos),v,dist)
        if pt is not None and h<dist:dist=h;nom=n
    return nom,dist
def ecart(pt,noms=None):
    h=10.
    for n,a in arbres.items():
        if noms and not n.startswith(noms):continue
        _,_,j,d=a.find_nearest(pt,h)
        if j is not None:h=min(h,d)
    return h
# Enveloppe cylindrique à la hauteur des têtes de clou. Sondage
# à trois abscisses, sans les paliers et les deux joues solidaires.
dis=[]
for j in range(720):
    u=j*math.tau/720
    for x in (X-L/2,X,X+L/2):
        pt=V((x,Y-3.024*math.sin(u),Z+3.024*math.cos(u)))
        dis.append(ecart(pt,('Berceau','Pavement','Trémie','Revers du treuil','Côté corde','Portillon','Traîneau')))
print(f'Jeu minimal échantillonné à la périphérie du tambour, parmi {len(dis)} points, {min(dis):.3f} m.')
assert min(dis)>.018
# Détection des fuites de jour hors des trois ouvertures du pignon.
origines=[(x,y,1.549) for x in (-3.728,4.872) for y in (3.91,7.122,9.84,11.81)]
origines+=[(.058,3.072,1.333),(.679,11.79,1.813),(-.492,6.218,2.76),(.843,7.953,3.826)]
echecs=[];nb=jours=0
for i,ori in enumerate(origines):
    for k in range(1800):
        z=2*(k+.5)/1800-1;theta=k*2.39996322973
        r=math.sqrt(1-z*z);v=V((r*math.cos(theta),r*math.sin(theta),z))
        a,b=vise(ori,v);nb+=1
        if not a:
            if v.y<0:
                q=V(ori)+v*((1.04-ori[1])/v.y)
                if any(abs(q.x-x)<r+.04 and lo-.045<q.z<hi+.05 for x,r,lo,hi in [(-3.894,.488,.76,2.694),(0,.827,-.34,3.464),(4.891,.493,.738,2.731)]):
                    jours+=1;continue
            echecs.append((i,[round(n,3) for n in v]))
print('Balayage depuis',len(origines),'points •',nb,'directions •',jours,'sorties vers les baies •',len(echecs),'autres sorties.')
assert not echecs,echecs[:8]
for o in sorted([o for o in s.objects if o.type=='CAMERA'],key=lambda ob:ob.name):
    h=ecart(o.location)
    assert h>o.data.clip_start+.026
    print(o.name,'• recul local',round(h,3),'m • visée',vise(o.location,o.rotation_euler.to_matrix()@V((0,0,-1)))[0])
film=bpy.data.scenes['Roue • Parcours 15 s']
bpy.context.window.scene=film
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
assert (film.frame_end-film.frame_start+1)*film.render.fps_base/film.render.fps==15.
print('Parcours • 360 images à 24 i/s •',film.render.resolution_x,'×',film.render.resolution_y)
for a,b,nom,f in PLANS:
    dist=[];regard=[];du=[]
    for i in range(a,b+1):
        film.frame_set(i)
        assert film.camera.name==nom,(i,film.camera.name)
        dg.update();o=film.camera.evaluated_get(dg)
        x,q,_=pose(i);pos=inv@o.matrix_world.translation
        assert (pos-x).length<.0001 and abs(o.rotation_quaternion.dot(q))>.9999
        dist.append(ecart(pos))
        regard.append(vise(pos,q@V((0,0,-1)))[1])
        if i>a:du.append((pos-p0).length)
        p0=pos
    print(f'Images {a:03d}–{b:03d} • {nom} • {min(dist):.3f} m de distance minimale aux surfaces • visée centrale ≥ {min(regard):.3f} m • avance ≤ {max(du)*24:.2f} m/s')
    assert min(dist)>.18 and min(regard)>.8
print('Contrôles terminés. Les sondes mesurent le maillage et la trajectoire. Elles ne certifient pas les dimensions historiques.')
