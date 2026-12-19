"""Recouper localement les faces de la V40. Un attribut de face pilote la dépose
et les fragments situés hors emprise reprennent matériaux et UV d'origine."""
import bpy,numpy as np
from extraire import array
import tour_boucle as tb
S,N=-43.50,-26.55
# Plans successifs du parement supérieur. Le premier et le dernier retrouvent les deux abouts V25.
def axe(y):return 133.90+.172*(y+35)
points=[(133.17,S),(axe(-39.45),-39.45),(axe(-29.45),-29.45),(136.067,N)]
def plans(decalage=0):
    out=[(0,1,0,-S),(0,-1,0,N)]
    for (a,y),(b,z) in zip(points,points[1:]):
        pente=(b-a)/(z-y);out.append((1,-pente,0,-a+pente*y+decalage))
    return out
def ligne(y):
    return float(np.interp(y,[p[1] for p in points],[p[0]for p in points]))
def boucles(soubassement=False):
    # Tour Boucle. La limite de la nappe pavée suit le milieu du parapet.
    out=[]
    for j,(a,b)in enumerate(zip(tb.BASTION,tb.BASTION[1:])):
        (x,y),(u,v),l=tb.repere(a,b)
        out.append([(x,y,0,-a[0]*x-a[1]*y+(.42 if j==0 else 3.)),
                    (-x,-y,0,b[0]*x+b[1]*y+(.17 if j==3 else 3.)),
                    (u,v,0,-a[0]*u-a[1]*v+.15),(-u,-v,0,a[0]*u+a[1]*v+4),
                    (0,0,1,1.0 if soubassement else -17.35),(0,0,-1,18.55)])
    return out
def masque(o,ind):
    nom='V41 • Réserve des courtines'
    assert not o.modifiers.get(nom)
    if o.data.library or o.data.users>1:o.data=o.data.copy()
    m=o.data;a=m.attributes.new(nom,'BOOLEAN','FACE');a.data.foreach_set('value',ind)
    mod=o.modifiers.new(nom,'NODES')
    t=bpy.data.node_groups.new(nom,'GeometryNodeTree');mod.node_group=t
    for d in ['INPUT','OUTPUT']:t.interface.new_socket(name='Géométrie',in_out=d,socket_type='NodeSocketGeometry')
    i=t.nodes.new('NodeGroupInput');f=t.nodes.new('NodeGroupOutput')
    n=t.nodes.new('GeometryNodeInputNamedAttribute');n.data_type='BOOLEAN';n.inputs['Name'].default_value=a.name
    g=t.nodes.new('GeometryNodeDeleteGeometry');g.domain='FACE'
    t.links.new(n.outputs['Attribute'],g.inputs['Selection']);t.links.new(i.outputs[0],g.inputs[0]);t.links.new(g.outputs[0],f.inputs[0])
    i.location=(-540,120);n.location=(-545,-80);f.location=(240,90)
    o.modifiers.move(len(o.modifiers)-1,0);m.update()
def tronquer(q,P):
    morceaux=[]
    for a,b,c,d in P:
        T=[a*x[0]+b*x[1]+c*x[2]+d for x in q]
        if max(T)<=0:return morceaux+[q]
        if min(T)>=0:continue
        pos=[];neg=[]
        for i,v in enumerate(q):
            h,r=T[i-1],T[i]
            if h*r<0:
                u=q[i-1]+(v-q[i-1])*h/(h-r);pos.append(u);neg.append(u)
            if r<=0:neg.append(v)
            if r>=0:pos.append(v)
        if len(neg)>2:morceaux.append(neg)
        q=pos
    return morceaux
def coupe(o,col,regions,k):
    m=o.data;M=np.array(o.matrix_world)
    V=array(m.vertices,'co',3,'f')@M[:3,:3].T+M[:3,3]
    J=array(m.loops,'vertex_index');L=array(m.polygons,'loop_start')
    # Ne parcourir en Python que les polygones traversés par un plan.
    low=V[J].reshape(-1,3)
    xmin=np.minimum.reduceat(low[:,0],L);xmax=np.maximum.reduceat(low[:,0],L)
    ymin=np.minimum.reduceat(low[:,1],L);ymax=np.maximum.reduceat(low[:,1],L)
    I=np.flatnonzero((xmax>118)&(xmin<151)&(((ymin<N)&(ymax>S))|((ymax>20)&(ymin<53))))
    if not len(I):return 0,0
    start=L[I];cnt=array(m.polygons,'loop_total')[I];order=np.cumsum(cnt)-cnt
    j=J[np.arange(cnt.sum())+np.repeat(start-order,cnt)]
    xs=V[j];tous=np.zeros(len(I),bool);chute=tous.copy()
    for P in regions:
        inside=np.ones(len(I),bool);touch=inside.copy()
        for a,b,c,d in P:
            T=xs[:,0]*a+xs[:,1]*b+xs[:,2]*c+d
            inside&=np.minimum.reduceat(T,order)>=0
            touch&=np.maximum.reduceat(T,order)>0
        tous|=inside;chute|=touch
    flag=np.zeros(len(L),bool);flag[I[chute]]=True
    if o.name=='Tours, échauguettes et clochetons':
        # Les six faces du fruit primitif et quatre du fût de l'ancienne guérite
        # appartiennent à des îles plus vastes. Les masquer séparément (source V40 figée).
        for ids,lo,hi in [(range(42,48),1,8),(range(1722,1726),4,17.825)]:
            for i in ids:
                q=V[list(m.polygons[i].vertices)]
                assert q[:,0].min()>120 and q[:,1].min()>24 and q[:,1].max()<48
                assert abs(q[:,2].min()-lo)<.001 and abs(q[:,2].max()-hi)<.001
                flag[i]=True
    if not flag.any():return 0,0
    bords=I[chute&~tous];raccord=tb.Maille('V41 • Coupe %02d • '%k+o.name[:34])
    if len(bords):
        uv=m.uv_layers.active;tri=array(m.loop_triangles,'polygon_index')
        for u in np.flatnonzero(np.isin(tri,bords)):
            f=m.loop_triangles[int(u)];mat=m.materials[f.material_index]
            verts=[np.array((*V[J[l]],*(uv.data[l].uv if uv else (0,0)))) for l in f.loops]
            R=[verts]
            for P in regions:R=[s for q in R for s in tronquer(q,P)]
            for q in R:
                if mat:raccord.face([v[:3]for v in q],mat.name,uv=[v[3:]for v in q])
        if raccord.f:raccord.objet(col)
    masque(o,flag)
    return int(flag.sum()),len(raccord.f)
def appliquer(s,col):
    bilan={}
    for o in list(s.objects):
        n=o.name
        if o.type!='MESH':continue
        pav=n.startswith(('Pavés des venelles et courtines • ','Pavés et marches • réseau public','Sur les rives • mousses'))
        if n.startswith('V25 • ') and any(a in n for a in ('Courtines • blocage','Archères','Moellons •','Couvre-murs','Rive •','Gargouilles')):
            R=[plans(.98)]
        elif n in ('Courtines et mâchicoulis','Tours, échauguettes et clochetons',"Tours de l'est • assises et embrasures",'Courtines • talus de fondation','Moellons • Courtines et mâchicoulis'):
            R=[plans()]
        elif n=='Versants et grève du Mont':
            R=[plans()+[(0,0,1,-12.33)]]
        elif pav or n.startswith(('V25 • Dalles de schiste','Marches • pierres et nez adoucis','Dalles de passage •')):
            R=[plans()]+(boucles(n.startswith("Pavés et marches • réseau public")) if pav else [])
        else:continue
        count,nb=coupe(o,col,R,len(bilan))
        if count:bilan[n]=[count,nb]
    return bilan
