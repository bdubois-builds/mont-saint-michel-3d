"""Écorché des volées, des pavements et des chemins de caméra. Coordonnées monde du master."""
from repere import *
from appuis import lit
from mathutils import Matrix
d=root;cal=d/'calculs'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.preferences.filepaths.save_version=0
S=bpy.context.scene;S.name="Niveaux • Les volées de l’abbaye"
def col(n):
    c=bpy.data.collections.new(n);S.collection.children.link(c);return c
C=[col(n) for n in ['01   Marches et repos','02   Sols et appuis','03   Trajectoires optiques','04   Repères des seuils','05   Lumière et appareils']]
def mat(n,cl,shine=0):
    m=bpy.data.materials.new(n);m.use_nodes=True
    s=m.node_tree.nodes.get('Principled BSDF');m.diffuse_color=(*cl,1);s.inputs['Base Color'].default_value=m.diffuse_color
    s.inputs['Roughness'].default_value=.67
    if shine:s.inputs['Emission Color'].default_value=m.diffuse_color;s.inputs['Emission Strength'].default_value=shine
    return m
arg=mat('Chaux',(.72,.668,.54));fir=mat('Schiste',(.18,.29,.29));hot=mat('Sienne',(.75,.23,.08))
stone=mat('Granit',(.52,.51,.44))
jets={'27':mat('Grand parcours',(.003,.32,.28),.16),'28':mat('Chapelle',(.94,.24,.025),.28),'22':mat('Aquilon',(.015,.16,.36),.22)}
D=json.loads((d/'Reperes.json').read_text());T=Matrix(D['vers_HT']).inverted()
def ajout(name,data,c):
    o=bpy.data.objects.new(name,data);C[c].objects.link(o);o.matrix_world=T;return o
A=np.load(cal/'appuis.npz');noms=json.loads((d/'Objets.json').read_text())
ids=set(int(k[1:-1]) for k in A.files if k.endswith('t'))
stairs={39,47,48,63,64,280,557,898,960,963,974,980,982,1003,1007,1012,1015,1017,1020,1021,1423,1441}
for i in sorted(ids):
    if i in (1389,1101,1103,559,1104,1395,1409,1452,571,1496,1497,1498,1499,1500,1501,1495,255,256,1391):continue
    k=f'm{i:04}';v=A[k+'v'];f=A[k+'t'];me=bpy.data.meshes.new(k)
    if i==48:
        # Sur l'objet composite des paliers de l'Aquilon, conserver les dalles des deux repos sans les hautes joues latérales.
        M=np.array(D['raccords']['PM-AQ']['M']);a=(v-M[:3,3])@M[:3,:3];sel=np.zeros(len(v),bool)
        for l,r,h in [(17.236,17.965,3.842),(13.848,14.718,13*3.842/22)]:
            sel|=(a[:,0]>l-.001)&(a[:,0]<r+.001)&(a[:,2]>h-.122)&(a[:,2]<h+.001)
        f=f[sel[f].all(1)];ids0,indices=np.unique(f.ravel(),return_inverse=True);v=v[ids0];f=indices.reshape(-1,3)
        assert len(f)>30
    me.from_pydata(v.tolist(),[],f.tolist());me.update()
    o=ajout(noms[k],me,0 if i in stairs else 1);o['Objet extrait']=k
    me.materials.append(hot if i in stairs else arg if v[:,2].max()>75 else stone if v[:,2].max()>69 else fir)
    if i in stairs:
        b=o.modifiers.new('Arêtes de lecture','BEVEL');b.width=.012;b.segments=2;b.limit_method='ANGLE'
from mortier import joint
for j,(a,b,y,k) in enumerate(joint()):
    o=ajout('Mortier du palier • '+str(j+1),bpy.data.meshes.new('Chaux'),0)
    o.data.from_pydata([(x,t,z) for z in [k-.116,k-.009] for x,t in [(a+.004,y-.009),(b-.004,y-.009),(b-.004,y+.009),(a+.004,y+.009)]],[],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    o.matrix_world=T@Matrix(D['raccords']['PM-AQ']['M']);o.data.materials.append(arg)
for k,P in np.load(cal/'pistes.npz').items():
    if k=='22':P=P[1390:]
    cv=bpy.data.curves.new(k,type='CURVE');cv.dimensions='3D';cv.bevel_depth=.15;cv.bevel_resolution=2;cv.resolution_u=1
    sp=cv.splines.new('POLY');sp.points.add(len(P)-1);sp.points.foreach_set('co',np.ascontiguousarray(np.c_[P[:,:3],np.ones(len(P))].ravel(),'f'))
    cv.materials.append(jets[k])
    o=ajout('Optique • '+k+(' depuis 1 391' if k=='22' else ''),cv,2);o.visible_shadow=False
for k,v in D['raccords'].items():
    for j,p in enumerate(v['seuils'],1):
        o=ajout(k+f' • {j:02d} • {p[2]:.2f}',None,3);o.matrix_world=T@Matrix.Translation(p)
        o.empty_display_size=.21;o.show_name=False;o.empty_display_type='CIRCLE';o['Cote projet']=p[2]
for e in csv.DictReader((d/'Appuis.csv').open(encoding='utf-8-sig')):
    if not float(e['Deport_m']):continue
    o=ajout('Appui '+e['Raccord']+' • '+e['Rang'],None,3)
    o.matrix_world=T@Matrix.Translation([float(e[i]) for i in ['X_HT','Y_HT','Z_mesure']])
    o.empty_display_size=.09;o.empty_display_type='SPHERE';o['Déport']=float(e['Deport_m'])
C[3].hide_viewport=True;C[1].hide_viewport=True;C[1].hide_render=True
def oriente(n,dat,src,q):
    o=ajout(n,dat,4)
    o.matrix_world=T@Matrix.Translation(src)@(Vector(q)-Vector(src)).to_track_quat('-Z','Y').to_matrix().to_4x4()
    return o
def soleil(loc,force,col,r):
    l=bpy.data.lights.new('Jour','SUN');l.energy=force;l.color=col;l.angle=r
    return oriente('Jour',l,loc,(0,0,0))
soleil((-20,-15,32),3.1,(1,.92,.8),.22);soleil((15,28,15),1.1,(.8,.94,1),.42)
s=S;w=bpy.data.worlds.new('Lumière du ciel');s.world=w;w.use_nodes=True;w.node_tree.nodes.get('Background').inputs[0].default_value=(.65,.795,.92,1);w.node_tree.nodes.get('Background').inputs[1].default_value=.73
s.render.engine='CYCLES';s.render.threads_mode='FIXED';s.render.threads=3
s.cycles.samples=12;s.cycles.max_bounces=2;s.cycles.use_denoising=True
s.render.film_transparent=True;s.render.resolution_percentage=100
s.render.resolution_x=1496;s.render.resolution_y=1004;s.render.image_settings.file_format='PNG'
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.render.image_settings.color_mode='RGBA'
s.unit_settings.system='METRIC';s.use_nodes=True;tree=s.node_tree;tree.nodes.clear()
nodes=tree.nodes;source=nodes.new('CompositorNodeRLayers');mix=nodes.new('CompositorNodeAlphaOver')
mix.inputs[1].default_value=(4.1,3.95,3.65,1);tree.links.new(source.outputs[0],mix.inputs[2])
output=nodes.new('CompositorNodeComposite');tree.links.new(mix.outputs[0],output.inputs[0])
source.location=(-400,0);mix.location=(-130,0);output.location=(120,0)
for j,(name,ctr,offset,scale) in enumerate([('Ensemble',(1,-19,70),(30,-128,101),105),('Vis',(-15.26,8.5,66.2),(-45,109,44),17.8),('Repos',(-21.97,-20.4,67.5),(16,-90,45),21.3),('Doubles volées',(24,-4.4,73.3),(-36,73,35),23.2)],1):
    c=bpy.data.cameras.new(name);c.type='ORTHO';c.ortho_scale=scale;c.clip_end=500
    o=oriente(name,c,Vector(ctr)+Vector(offset),ctr)
    if j==1:
        B=np.array(o.matrix_world.inverted()@T)
        vs=np.concatenate([A[key+'v'] for key in [f'm{i:04}' for i in sorted(stairs)]]+[p[:,:3] for p in np.load(cal/'pistes.npz').values()])
        L=vs@B[:3,:3].T+B[:3,3]
        a,b=L.min(0),L.max(0)
        delta=(a+b)/2;delta[2]=0
        c.ortho_scale=max((b-a)[0],(b-a)[1]*1496/1004)*1.10
        o.matrix_world=o.matrix_world@Matrix.Translation(delta)
        print('Cadre',a,b,c.ortho_scale)
    m=s.timeline_markers.new(name,frame=j);m.camera=o
    if j==1:s.camera=o
s.frame_end=4;s.frame_set(1)
for screen in bpy.data.screens:
    for a in screen.areas:
        if a.type=='VIEW_3D':
            v=a.spaces.active;v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=8;v.overlay.show_overlays=False;v.shading.color_type='MATERIAL'
s['Nature']='Extraits dans le couloir de visite. Masquer les sols pour isoler les marches. Les 4 images sont 4 points de vue fixes.'
assert not bpy.data.libraries
bpy.ops.wm.save_as_mainfile(filepath=str(d/'Escaliers.blend'),compress=True)
(d/'Rendus').mkdir(exist_ok=True)
for i in ([1] if '--ensemble' in sys.argv else [1,2,3,4]):
    s.frame_set(i);s.render.filepath=str(d/'Rendus'/('Plateau-%d.png'%i));bpy.ops.render.render(write_still=True)

