"""Repère du jardin sud et modifications réversibles de la V39."""
from math import sin,cos,pi,sqrt
import bpy,numpy as np
from mathutils import Vector
from collections import Counter

COL='Jardin sud • Les quatre bancs'
MOD='Jardin sud • Emprise'
MUR='Murets, terrasses et garde-corps'
SOL='Versants et grève du Mont'
ARBRES=tuple('Arbre • terrasses du sud-est • %03d'%i for i in (0,4,6,8,9)) + tuple("Buisson %03d"%j for j in (579,812,592,671,704,733))
BANCS=[(-.79,-.367),(6.46,-.35),(13.86,-.412),(20.73,-.397)]
def monde(u,v,z):return (-6.2+.928*u-.372*v,-78.5+.372*u+.928*v,z)
def local(x,y,z):return ((x+6.2)*.928+(y+78.5)*.372)/.999568,(-(x+6.2)*.372+(y+78.5)*.928)/.999568,z
def sol(u,v):
    return 35.6110819-.008557893*u+.02013706*v+.0003931235*u*u-.0000059804*v*v+.0000521743*u*v
def rive(u):
    return np.interp(u,[-8,-5.71,-4.34,7.15,25.79,27],[-.07,-1.19,-1.806,-2.668,-2.292,-2.28])
def bord(u):
    return np.interp(u,[-10,-6,-4,0,10,15,19,23,25,28],[11.9,14.3,15.38,15.11,14.03,13.47,13.05,12.60,11.93,9.62])
def chemin(u):
    y=-.79+.05*cos(u*2.3)+.04*sin(4.2*u)+.021*sin(12*u)
    for x,b in BANCS:
        q=(u-x)/2.22
        if abs(q)<1:
            y+=1.97*(1-q*q)**1.17
    if u< -3:y+=min(2.,.23*(-3-u)**2)
    return y
def vertices(o):
    a=np.empty(len(o.data.vertices)*3,'f')
    o.data.vertices.foreach_get('co',a)
    m=np.asarray(o.matrix_world)
    return local(*(a.reshape(-1,3)@m[:3,:3].T+m[:3,3]).T)
def masque(o,indices,mode='POINT',delta=None):
    if not len(indices):return
    assert not o.modifiers.get(MOD)
    if o.data.library or o.data.users>1:o.data=o.data.copy()
    mesh=o.data
    if delta is not None:
        ix=mesh.attributes.new(MOD,'FLOAT_VECTOR','POINT')
        ix.data.foreach_set('vector',np.asarray(delta,np.float32).ravel())
    else:
        ix=mesh.attributes.new(MOD,'BOOLEAN',mode)
        flag=np.zeros(len(ix.data),dtype=bool)
        flag[indices]=True
        ix.data.foreach_set('value',flag)
    mod=o.modifiers.new(MOD,'NODES')
    t=bpy.data.node_groups.new(MOD,'GeometryNodeTree');mod.node_group=t
    for direction in ['INPUT','OUTPUT']:
        t.interface.new_socket(name='Géométrie',in_out=direction,socket_type='NodeSocketGeometry')
    i=t.nodes.new('NodeGroupInput');o2=t.nodes.new('NodeGroupOutput')
    s=t.nodes.new('GeometryNodeInputNamedAttribute')
    s.data_type='FLOAT_VECTOR' if delta is not None else 'BOOLEAN'
    s.inputs['Name'].default_value=ix.name
    if delta is not None:
        g=t.nodes.new('GeometryNodeSetPosition')
        t.links.new(s.outputs['Attribute'],g.inputs['Offset'])
    else:
        g=t.nodes.new('GeometryNodeDeleteGeometry');g.domain=mode
        t.links.new(s.outputs['Attribute'],g.inputs['Selection'])
    t.links.new(i.outputs[0],g.inputs[0]);t.links.new(g.outputs[0],o2.inputs[0])
    i.location=(-530,150);s.location=(-530,-90);o2.location=(230,100)
    if mode=='POINT':o.modifiers.move(len(o.modifiers)-1,0)
    mesh.update()
def faces_mur(o):
    # Identifier les prismes par leur géométrie plutôt que par un indice global.
    u,v,z=vertices(o)
    m=o.data
    ids=np.empty(len(m.loops),dtype='i');m.loops.foreach_get('vertex_index',ids)
    starts=np.empty(len(m.polygons),dtype='i');m.polygons.foreach_get('loop_start',starts)
    counts=np.diff(np.r_[starts,len(ids)])
    def moy(x):return np.add.reduceat(x[ids],starts)/counts
    a,b,h=map(moy,(u,v,z))
    indices=[]
    for i in np.where((a>-5.51)&(a<25.51)&(abs(b-rive(a))<.40)&(h>35.31)&(h<36.5)&(counts==4))[0]:
        p=m.polygons[int(i)]
        if p.normal.z<.88 or p.material_index!=2:continue
        sl=np.arange(i-9,i+1)
        if np.max(abs(a[sl]-a[i]))>.78 or np.max(abs(b[sl]-b[i]))>.56:continue
        indices.extend(sl.tolist())
    # Calage des deux tracés d'origine par coordonnées, indépendamment du découpage du secteur.
    import json
    from pathlib import Path
    if len(indices)!=470:raise ValueError('Emprise du muret bas incompatible')
    refs=json.loads(Path(__file__).with_name('depose.json').read_text())
    cs=np.where((a>-14)&(a<49)&(b>-5.5)&(b<25)&(h>32)&(h<46)&(counts==4))[0]
    sommets=np.column_stack((a[cs],b[cs],h[cs]))
    for groupe,points in refs.items():
        for pt in points:
            pos=cs[np.linalg.norm(sommets-pt,axis=1)<.001]
            if len(pos)!=1:raise ValueError((groupe,pt,len(pos)))
            i=int(pos[0])
            if m.polygons[i].material_index!=2 or m.polygons[i].normal.z<.25:raise ValueError((groupe,i))
            if i<9 or any(np.ptp(arr[i-9:i+1])>1.61 for arr in (a,b)):raise ValueError('Prisme non reconnu')
            indices.extend(range(i-9,i+1))
    return sorted(set(indices))
def preparation(s):
    report={}
    mur=s.objects[MUR]
    faces=faces_mur(mur)
    if len(faces)!=2450:raise ValueError('Emprise du muret incompatible (%d faces)'%len(faces))
    if any(not s.objects.get(n) or s.objects[n].hide_viewport or s.objects[n].hide_render for n in ARBRES):
        raise ValueError('Arbre manquant ou déjà masqué dans le secteur')
    o=s.objects[SOL]
    assert o.matrix_world.is_identity
    u,v,z=vertices(o)
    # Dégager seulement l'épaisseur de la nouvelle nappe en laissant les talus intacts.
    d=np.minimum.reduce([u+7.7,26.4-u,v-rive(u)+.22,bord(u)+.92-v])
    a=(d>0)&(z>34.2)&(z<36.75)
    dz=np.zeros((len(u),3))
    dz[a,2]=np.minimum(0,sol(u[a],v[a])-.078-z[a])*np.clip(d[a]*1.8,0,1)
    # Jardin privé. Stabiliser le sol sous les dalles et dégager le débord du toit.
    clos=np.minimum.reduce([u-27.32,42.71-u,v+2.24-.117*(u-28),10.21+.045*(u-28)-v])
    keep=(clos>0)&(z>33)&(z<38.6)
    dz[keep,2]=np.minimum(0,35.88-z[keep])*np.clip(clos[keep]*2.5,0,1)
    # Au pied de la montée, contenir le terrain triangulé sous le revêtement.
    from raccords import RAMPE
    ligne=np.asarray(RAMPE)
    trace=np.interp(u,ligne[:,0],ligne[:,1])
    k=(u>-7.58)&(u<17.6)&(v>bord(u)-.15)&(v<trace+.14)&(z>34)&(z<39)
    dz[k,2]=np.minimum(0,sol(u[k],v[k])-.08-z[k])
    masque(o,np.flatnonzero(a|keep|k),delta=dz)
    report['sommets_abaisses']=int((dz[:,2]<0).sum())
    masque(mur,faces,'FACE');report['faces_mur_reservees']=len(faces)
    # La V39 porte un second revêtement triangulé sur le revers de la pelouse.
    chemin=s.objects['Pavés et marches • réseau public']
    cr=np.array([local(*(chemin.matrix_world@p.center)) for p in chemin.data.polygons])
    x,y,z=cr.T
    vis=(x>-7.85)&(x<22.24)&(abs(y-(15.99-.105*x))<.49)&(z>35.64)&(z<36.09)
    restes=[int(i) for i in np.flatnonzero(vis) if chemin.data.polygons[int(i)].material_index==4]
    if len(restes)<63:raise ValueError(('Lisière',len(restes)))
    # Les joues verticales de l'ancien chemin descendent jusqu'à -0,50 m.
    # Leur altitude moyenne ne permet pas de les repérer avec celle de la dalle.
    bandes=(x>-7.85)&(x<22.62)&(abs(y-(15.99-.105*x))<1.02)
    for i in np.flatnonzero(bandes):
        p=chemin.data.polygons[int(i)]
        if p.material_index!=0 or abs(p.normal.z)>.01:continue
        haut=max((chemin.matrix_world@chemin.data.vertices[j].co).z for j in p.vertices)
        if 35.70<haut<36.08:restes.append(int(i))
    masque(chemin,restes,'FACE')
    report['revetement_masque']=len(restes)
    report['semis']={}
    for o in list(s.objects):
        if o.type!='MESH' or o.hide_render or len(o.data.polygons) or len(o.data.edges):continue
        if not o.name.startswith(('Estran • Jardins','Estran • Prairies fleuries','Broussailles','Graminées','Fougères','Bas-côtés • brins','Blocs ')):continue
        u,v,z=vertices(o)
        avant=(u>-7.94)&(u<26.9)&(v>rive(u)-.18)&(v<bord(u)+1.25)&(z>34.5)&(z<37.15)
        jardin=(u>27.42)&(u<42.62)&(v>-2.2+.117*(u-28))&(v<9.9+.045*(u-28))&(z>34.5)&(z<38)
        tiers=(u>-9)&(u<29)&(v>bord(u)-.15)&(v<np.interp(u,ligne[:,0],ligne[:,1])+.37)&(z>34.5)&(z<44.2)
        a=np.flatnonzero(avant|jardin|tiers)
        if len(a):masque(o,a);report['semis'][o.name]=len(a)
    report['semis_total']=sum(report['semis'].values())
    for n in ARBRES:
        obj=s.objects[n];assert not obj.hide_render
        obj.hide_render=obj.hide_viewport=True
    report['arbres_masques']=list(ARBRES)
    return report
def afficher(s,actif=True):
    c=s.collection.children[COL]
    c.hide_render=c.hide_viewport=not actif
    for o in s.objects:
        if o.modifiers.get(MOD):
            m=o.modifiers[MOD]
            m.show_render=m.show_viewport=actif
    for n in ARBRES:s.objects[n].hide_render=s.objects[n].hide_viewport=actif
