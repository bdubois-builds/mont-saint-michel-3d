"""Étude à part, en coordonnées de la V45. Ne modifie jamais le master."""
from mesurer import *
from logis import LOGIS,pt,ud
import math
from mathutils import Vector
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
rep=D/'Mesures'
base=np.loadtxt(rep/'degre-V43.csv',delimiter=',',skiprows=1)
def material(name,c):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*c,1)
    m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=m.diffuse_color
    return m
gris=material('Abords',(.45,.445,.403))
ocre=material('Tour initiale',(.616,.374,.223))
grisbleu=material('Cône libre',(.524,.205,.138))
bleu=material('Raccord avec réservation du degré',(.108,.432,.418))
clair=material('Marches',(.842,.76,.585))
def forme(n,v,f,m,col=s.collection):
    geom=bpy.data.meshes.new(n);geom.from_pydata(v,[],f);geom.update();geom.materials.append(m)
    o=bpy.data.objects.new(n,geom);col.objects.link(o);o.color=m.diffuse_color
    return o
for i,n,v,f,_,_ in geometrie('apres'):
    if n==LOGIS:
        edges=np.vstack([f[:,[0,1]],f[:,[1,2]]])
        _,labels=connected_components(coo_matrix((np.ones(len(edges)),edges.T),shape=(len(v),len(v))),directed=False)
        label=labels[np.argmin(np.linalg.norm(v-[43.86,28.65,39],axis=1))]
        assert (labels==label).sum()==360
        vv=v.copy();ff=f[labels[f[:,0]]==label]
        f=f[labels[f[:,0]]!=label]
    elif not n.startswith(('V43','V45')):continue
    X,Y,Z=v[f].mean(1).T;k=(X>38)&(X<48)&(Y>21.5)&(Y<34.2)&(Z<66.)
    if not k.any():continue
    j,t=np.unique(f[k].ravel(),return_inverse=True)
    forme(n,v[j].tolist(),t.reshape(-1,3).tolist(),clair if 'V43 • 04' in n else gris)
# Surfaces de comparaison. Le vieux fût est unique et commun aux trois états.
fixe=ff[vv[ff,2].min(1)>61.96]
forme('Tour au-dessus du talus',vv.tolist(),fixe.tolist(),gris)
R0=ff[vv[ff,2].min(1)<=61.96]
def collection(n):
    c=bpy.data.collections.new(n);s.collection.children.link(c);return c
C=[collection(n)for n in ['A • Pied V45','B • Cône libre','C • Raccord au degré']]
def etude(libre):
    V=[];F=[]
    # Raccord au fût conservé à 61,97 m. Le nuage donne un fruit voisin de
    # 22 cm par mètre. Fermer le profil au droit de la joue de l'escalier.
    N=192
    for j,z in enumerate([39,50.5,51.78,52.1,52.45,52.8,53.2,53.6,54.,54.5,55,56,57,58,59,60,61,61.97]):
        a=np.arange(N)*math.tau/N
        r0=np.interp(z,[39,56,61.97],[3.05,3.02,2.26])
        r=np.interp(z,[39,51.72,53.15,54.2,55.8,57.5,59.8,61.97],[4.34,4.34,4.129,3.79,3.465,3.037,2.58,2.26])
        k=np.interp(np.cos(a),[-1,-.15,.42,1],[0.,0.,1.,1.])
        dist=r0+k*(r-r0)
        x=40.81+dist*np.cos(a);y=28.65+dist*np.sin(a)
        if not libre:
            # Les deux plis sous le côté ouest des marches se raccordent au
            # soubassement V43. Ne jamais repousser la rive du degré.
            x=np.minimum(x,44.27+1.79*(np.maximum(y,26.12)-26.49)/4.29-.045)
        V.extend(zip(x,y,[z]*N))
        if j:
            for i in range(N):
                t=(j-1)*N+i;u=(j-1)*N+(i+1)%N
                F.extend([(t,u,t+N),(u,u+N,t+N)])
    # Talus de raccord entre le contrefort et l'angle sud de la tour.
    for h,dep in [(50.45,.99),(54.01,.941),(55.6,.898),(57.47,.512),(59.94,.032),(60.74,-.024)]:
        t=len(V)
        if h>50.45:
            for i in range(4):
                a=t-4+i;b=t-4+(i+1)%4
                F.extend([(a,b,a+4),(b,b+4,a+4)])
        def sommet(u,d):
            x,y,z=pt(u,d,h)
            if not libre:x=min(x,44.27+1.79*(max(y,26.12)-26.49)/4.29-.045)
            return x,y,z
        V.extend([sommet(u,d) for u,d in [(4.023,-.224),(4.023,dep),(5.172,dep+.026),(6.696,-.081)]])
    return V,F
trees=[]
for col,(verts,faces),m in zip(C,[(vv.tolist(),R0.tolist()),etude(True),etude(False)],[ocre,grisbleu,bleu]):
    o=forme(col.name,verts,faces,m,col);o['statut']='Étude isolée, aucun effet sur Mont-V45.blend'
    trees.append(BVHTree.FromPolygons(verts,faces,all_triangles=True))
    col.hide_viewport=col!=C[-1];col.hide_render=col!=C[-1]
_,sol=arbre('apres',(37,51,22,35))
def emprise(tree,x,y,z):
    # Intersection à hauteur des pieds, avec marge verticale de 2 cm.
    return tree.ray_cast((x,y,z+.02),(0,0,1),10.)[0] is not None
nom=['V45','libre','reserve']
stats_socle={}
for selection,P in [('controle43',base[:,3:]),('marches',[(44.27+1.79*(y-26.49)/4.29+decal,y,52.017+(j+1)*3.453/19) for j in range(19) for y in np.linspace(26.49+j*4.29/19+.014,26.49+(j+1)*4.29/19-.014,10) for decal in np.arange(.01,1.16,.02)])]:
    occ=np.array([[int(emprise(t,*p))for t in trees] for p in P])
    np.savetxt(rep/('socle-'+selection+'.csv'),np.column_stack([P,occ]),fmt='%.5f',delimiter=',',header='x,y,z,V45,libre,reserve',comments='')
    stats_socle[selection]=dict(n=len(P),**dict(zip(nom,map(int,occ.sum(0)))))
x,y,z,c,rank,b=laser();u,d=ud(x,y)
k=(u>4.05)&(u<=8.8)&(z>53.7)&(z<59.5)&(d>.035)&(d<2.55)&(rank==1)
points=np.column_stack([x[k],y[k],z[k]])
for i,t in enumerate(trees):stats_socle[nom[i]]=stats(np.array([t.find_nearest(q)[3] for q in points]))
print(stats_socle)
(rep/'socle.json').write_text(json.dumps(stats_socle,ensure_ascii=False,indent=1))
assert stats_socle['marches']['reserve']==0 and stats_socle['controle43']['reserve']==0
# Pour l'inspection, une seule collection d'hypothèse à la fois.
cam=bpy.data.cameras.new('Détail');s.camera=bpy.data.objects.new('Détail',cam);s.collection.objects.link(s.camera)
s.camera.location=(52.11,31.65,60.2);cam.lens=32
s.camera.rotation_euler=(Vector((44.19,28.05,55.97))-s.camera.location).to_track_quat('-Z','Y').to_euler()
for a in bpy.context.screen.areas if bpy.context.screen else []:
    if a.type=='VIEW_3D':
        a.spaces.active.region_3d.view_perspective='CAMERA'
        a.spaces.active.shading.color_type='MATERIAL'
        a.spaces.active.overlay.show_overlays=False
s.world=bpy.data.worlds.new('Lumière du jour');s.world.use_nodes=True
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.79,.89,1,1)
l=bpy.data.lights.new('Soleil','SUN');l.energy=4.2;l.angle=.141
o=bpy.data.objects.new('Soleil',l);s.collection.objects.link(o);o.rotation_euler=Vector((-1,-.32,-.97)).to_track_quat('-Z','Y').to_euler()
s.render.engine='CYCLES';s.cycles.samples=6;s.cycles.use_denoising=True
s.render.resolution_percentage=100;s.render.resolution_x=850;s.render.resolution_y=510
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=97
s.render.filepath='//Images/Socle.jpg'
bpy.ops.wm.save_as_mainfile(filepath=str(D/'Etude-Socle.blend'),compress=True)
bpy.ops.wm.open_mainfile(filepath=str(D/'Etude-Socle.blend'),load_ui=False,use_scripts=False)
assert not list(bpy.data.libraries) and not bpy.data.collections['C • Raccord au degré'].hide_render
bpy.ops.render.render(write_still=True)
