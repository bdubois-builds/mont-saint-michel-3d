"""Écorché dans le repère de la croisée. Les positions témoins sont distinctes des mailles sources."""
import bpy,bmesh,sys,math
from mathutils import Matrix,Vector
from axes import *
d=p
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.preferences.filepaths.save_version=0
S=bpy.context.scene;S.name="Transept • essai de niveaux"
def col(n):
 c=bpy.data.collections.new(n);S.collection.children.link(c);return c
C=[col(n) for n in ['01   Croisée et bras','02   Dalle du transept','03   Trente-Cierges','04   Saint-Martin','05   Lumière et appareils','06   Recouvrement projeté au nu de coupe']]
def mat(n,cl,shine=0):
    m=bpy.data.materials.new(n);m.use_nodes=True
    s=m.node_tree.nodes.get('Principled BSDF');m.diffuse_color=(*cl,1);s.inputs['Base Color'].default_value=m.diffuse_color
    s.inputs['Roughness'].default_value=.67
    if shine:s.inputs['Emission Color'].default_value=m.diffuse_color;s.inputs['Emission Strength'].default_value=shine
    return m

arg=mat('Chaux',(.70,.61,.46));stone=mat('Granite',(.46,.47,.42))
mer=mat('Trente-Cierges',(.10,.36,.34));ochre=mat('Saint-Martin',(.62,.26,.115))
lait=mat('Chants en coupe',(.93,.86,.68));rouge=mat('Interférence',(.83,.008,.002),.58);fer=mat('Fonte',(.075,.10,.115));verre=mat('Verre • repère',(.16,.38,.44),.20)
def ajout(name,data,c):
    o=bpy.data.objects.new(name,data);C[c].objects.link(o);return o
def cle(o,h):
    for j,z in [(1,0),(2,h),(3,0),(4,h)]:
        o.location.z=z;o.keyframe_insert(data_path="location",index=2,frame=j)
    for f in o.animation_data.action.fcurves:
        for q in f.keyframe_points:q.interpolation='CONSTANT'
N=ajout('Nord • translation de lecture',None,2);Q=ajout('Sud • translation de lecture',None,3)
Delta=80.61-71.05-87*30/323
cle(N,80.61-70.35-79*30/323);cle(Q,Delta)
def coupe(n,q,t,j,parent,teinte):
    a,b=(0.,7.65);lo=np.array((a,-20.35,68.9));hi=np.array((b,20.35,101.82))
    P=q[t];sel=((P.max(1)>=lo)&(P.min(1)<=hi)).all(1)
    good=t[sel]
    if not len(good):return
    ix,faces=np.unique(good.ravel(),return_inverse=True)
    me=bpy.data.meshes.new(n)
    me.from_pydata(q[ix].tolist(),[],faces.reshape(-1,3).tolist());me.update()
    me.materials.append(teinte);me.materials.append(lait)
    bm=bmesh.new();bm.from_mesh(me)
    for coord,norm in [((a,0,0),(1,0,0)),((b,0,0),(-1,0,0)),((0,20.35,0),(0,-1,0)),((0,-20.35,0),(0,1,0)),((0,0,102.38),(0,0,-1))]:
        geom=list(bm.verts)+list(bm.edges)+list(bm.faces)
        r=bmesh.ops.bisect_plane(bm,geom=geom,plane_co=coord,plane_no=norm,dist=.000001,clear_inner=True)
        edges=[e for e in r['geom_cut'] if isinstance(e,bmesh.types.BMEdge) and e.is_boundary]
        if edges:
            faces=bmesh.ops.holes_fill(bm,edges=edges,sides=0)['faces']
            for f in faces:f.material_index=1
    bm.to_mesh(me);bm.free();me.update()
    o=ajout(n,me,j);o.parent=parent
    if n==A:o['Sous-face']=80.31
def select(n):
 if n.startswith(('TC • Deux travées','TC • Pénétrations','TC • Arc en','TC • Piles','TC • Abside','TC • Assises','TC • Dallage de pierre','TC • Verre','TC • Autel')):return 2,N,mer if 'Verre' not in n else verre
 if n.startswith(('CR • SM •','SM • Claveaux','SM • Dallage','SM • Lit','SM • Petit','SM • Plombs','SM • Grisaille','SM • Retours','SM • Autel','SM • Croix')):return 3,Q,ochre if 'Plombs' not in n else fer
 if n==A:return 1,None,fer
 if n.startswith(('Bras nord •','Bras sud • baies','Croisée • quatre','Croisée • supports','Arc oriental','Absidioles • parement oriental','Couples cintrés','Voûtains • voiles','Pilier de la croisée','Corde de chanvre','Pile 00 ','Pile 11 ','Verrières • barlotières','Verrières • plombs','Frises longitudinales','Reprise • ocul')):return 0,None,fer if n.startswith('Verrières') else stone if n.startswith(('Croisée','Arc oriental','Pile ')) else arg
for i,n,k,m,c,t in R:
 a=select(n)
 if a:coupe(n,*geo(i),*a)
# Facette de lecture sur le seul plan de coupe, échantillonnée au sommet du maillage.
from sondes import tree,sonde
sol=tree('SM • Petit appareil','SM • Claveaux','CR • SM •')
# Aplats de dessin amovibles, au nu de la coupe uniquement. Jamais pris en compte pour les mesures.
C.append(col('07   Aplats de coupe • lecture uniquement'))
pl=mat('Papier des chants',(.88,.72,.48),.28)
def cap(n,quads,par=None):
    v=[];f=[]
    for a,b,c,d in quads:
        i=len(v);v.extend([(-.024,*k) for k in (a,b,c,d)]);f.append((i,i+1,i+2,i+3))
    me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.update();me.materials.append(pl)
    o=ajout(n,me,6);o.visible_shadow=False;o.parent=par
def face(a,b,z,t):
    return [(a,z),(a,t),(b,t),(b,z)]
cap('Chants • bras et pavement',[face(-19.71,18.06,80.31,80.61),face(-20.1,-19.26,80.59,93.05),face(17.777,18.17,80.59,86.49)])
for k,arbre,par,y,ray,z,ep in [('SM',sol,Q,-12.303,4.332,74.638,.188),('TC',tree('TC • Arc en plein','TC • Pénétrations','TC • Deux travées','TC • Piles et'),N,12.726,2.807,73.565,.335)]:
    def etat(y):
        a=sonde(arbre,0,y,72.4,1);b=sonde(arbre,0,y,80.2,-1)
        if a is None or b is None or a<z-.04:return None
        return (y,a,b)
    ligne=[etat(r) for r in np.linspace(y-ray,y+ray,851)]
    if k=='SM':
        # Rayons dans le plan, y compris au droit des naissances.
        def rayon(theta,retour):
            u=Vector((0,math.cos(theta),math.sin(theta)))
            a=Vector((0,y,z))
            return arbre.ray_cast(a+u*6,-u,3)[0] if retour else arbre.ray_cast(a,u,6)[0]
        qs=[]
        for alpha in np.linspace(0,np.pi,581):
            l,r=rayon(alpha,False),rayon(alpha,True)
            if l is not None and r is not None:
                ll=tuple(l)[1:];rr=tuple(r)[1:]
                if alpha>0 and prev:qs.append([*prev,rr,ll])
                prev=[ll,rr]
            else:prev=None
        ligne=[]
    else:qs=[]
    for l,r in zip(ligne,ligne[1:]):
        if not l or not r:continue
        u,v,w=l;i,j,g=r;qs.append([(u,v),(u,w),(i,g),(i,j)])
    if k=='SM':
        qs.extend([face(-16.836,-16.644,70.966,74.70),face(-7.964,-7.77,70.966,74.70),face(-16.68,-7.928,70.816,71.046)])
    cap('Chant du berceau • '+k,qs,par)

q=[(y,sonde(sol,0,y,80.2,-1)+Delta) for y in np.linspace(-14.8,-9.81,500)]
v=[];tri=[]
for (y,z),(Y,Z) in zip(q,q[1:]):
 if min(z,Z)<=80.31:continue
 i=len(v);v.extend([(-.055,y,80.31),(-.055,Y,80.31),(-.055,Y,Z),(-.055,y,z)]);tri.append((i,i+1,i+2,i+3))
me=bpy.data.meshes.new('Alerte au nu');me.from_pydata(v,[],tri);me.update();me.materials.append(rouge)
o=ajout('Pénétration dans la dalle • coupe uniquement',me,5);o.visible_shadow=False
for j in [1,2,3,4]:
    for prop in ('hide_render','hide_viewport'):
        setattr(o,prop,j%2==1);o.keyframe_insert(data_path=prop,frame=j)
T=Matrix.Identity(4)
def oriente(n,dat,src,q):
    o=ajout(n,dat,4)
    o.matrix_world=T@Matrix.Translation(src)@(Vector(q)-Vector(src)).to_track_quat('-Z','Y').to_matrix().to_4x4()
    return o
def soleil(loc,force,col,r):
    l=bpy.data.lights.new('Jour','SUN');l.energy=force;l.color=col;l.angle=r
    return oriente('Jour',l,loc,(0,0,0))
soleil((-22,-24,39),4,(1,.92,.8),.22);soleil((15,28,15),1.1,(.8,.94,1),.42)
s=S;w=bpy.data.worlds.new('Lumière du ciel');s.world=w;w.use_nodes=True;w.node_tree.nodes.get('Background').inputs[0].default_value=(.65,.795,.92,1);w.node_tree.nodes.get('Background').inputs[1].default_value=.73
s.render.engine='CYCLES';s.render.threads_mode='FIXED';s.render.threads=3
s.cycles.samples=12;s.cycles.max_bounces=2;s.cycles.use_denoising=True
s.render.film_transparent=True;s.render.resolution_percentage=100
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.image_settings.file_format='PNG'
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.render.image_settings.color_mode='RGBA'
s.unit_settings.system='METRIC';s.use_nodes=True;tree=s.node_tree;tree.nodes.clear()
nodes=tree.nodes;source=nodes.new('CompositorNodeRLayers');mix=nodes.new('CompositorNodeAlphaOver')
mix.inputs[1].default_value=(4.1,3.95,3.65,1);tree.links.new(source.outputs[0],mix.inputs[2])
output=nodes.new('CompositorNodeComposite');tree.links.new(mix.outputs[0],output.inputs[0])
source.location=(-400,0);mix.location=(-130,0);output.location=(120,0)

for j,(name,ctr,offset,scale) in enumerate([('Le transept',(2,0,86.26),(-54,-7,9),64.),('Essai T478',(2,0,86.26),(-54,-7,9),64.),('La voûte sud',(1,-12.303,78.47),(-68,-7,7),15.2),('Essai sud',(1,-12.303,78.47),(-68,-7,7),15.2)],1):
    c=bpy.data.cameras.new(name);c.type='ORTHO';c.ortho_scale=scale;c.clip_end=500
    o=oriente(name,c,Vector(ctr)+Vector(offset),ctr)
    m=s.timeline_markers.new(name,frame=j);m.camera=o
    if j==1:s.camera=o
s.frame_end=4;s.frame_set(1)
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D':
            v=a.spaces.active;v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=8;v.overlay.show_overlays=False;v.shading.color_type='MATERIAL'
s['Notice']='1 et 3 • master en place. 2 et 4 • essai de translation T478, dalle fixe. Rouge • pénétration dans le plan E = 0. Les bouchons de coupe sont graphiques. Mesurer dans les DXF.'
s['Coordonnées']='E, N, Z. Matrice de passage depuis Blender dans Coupes.json.'
assert not bpy.data.libraries
bpy.ops.wm.save_as_mainfile(filepath=str(d/'Transept.blend'),compress=True)
(d/'Rendus').mkdir(exist_ok=True)
for j in ([1,4] if '--test' in sys.argv else [1,4,2,3]):
    s.frame_set(j);s.render.filepath=str(d/'Rendus'/('Coupe-%d.png'%j));bpy.ops.render.render(write_still=True)

