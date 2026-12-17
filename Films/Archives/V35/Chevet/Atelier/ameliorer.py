"""Chevet V35. Mesures en mètres dans le repère du master, au niveau des logis."""
from commun import *
from math import cos,sin,pi,tau,sqrt
import bmesh,random
from mathutils.geometry import normal
Z=V((0,0,1))
A=V((34.25,-16.06,0)); T=V((.5,.8660254038,0)); N=T.cross(Z)
FACADE='Logis sud • granit à joints clairs'
TAILLE='Logis sud • pierre de taille'
LICHEN='Arcs-boutants • pierre grise et lichens des glacis'
EAU='Verre en losange • chœur, triforium et chapelles'
CLE='Chevet • contrôle V35'
BASE='Châtelet et logis'
def motif(mat):
    return tuple(mat.get('msm_motif_metres',[1,1]))[:2]

def patine(mat,nom,k):
    m=mat.copy()
    m.name='Logis V35 • '+nom
    nt=m.node_tree
    bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    p=bs.inputs['Base Color']
    q=nt.nodes.new('ShaderNodeVectorMath')
    q.operation='SCALE';q.label='Patine au droit du chevet'
    q.location=(bs.location.x-210,bs.location.y+215)
    q.inputs['Scale'].default_value=k
    nt.links.new(p.links[0].from_socket,q.inputs[0]);nt.links.new(q.outputs[0],p)
    return m

def simple(n,c,rough,metal=0):
    m=bpy.data.materials.new('Logis V35 • '+n)
    m.use_nodes=True
    b=m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=(*c,1.)
    b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    return m

def parement(s,mats):
    """Attribuer un dépliage métrique aux parements du relevé.
    Conserver l'UV d'origine pour le toit, les baies et les faces hors zone."""
    o=s.objects[BASE]
    assert not o.library and o.matrix_world.is_identity
    me=o.data=o.data.copy()
    uv0=me.uv_layers.active
    uv=me.uv_layers.new(name='Chevet • assises métriques')
    me.uv_layers.active=uv0
    uv0.active_render=True
    fac=patine(mats[0],'Assises du logis',1.23)
    nt=fac.node_tree
    q=nt.nodes.new('ShaderNodeUVMap');q.uv_map=uv.name;q.label='Assises métriques'
    q.location=(-1680,320)
    for l in list(nt.links):
        if l.from_node.type=='TEX_COORD' and l.from_socket.name=='UV':nt.links.new(q.outputs[0],l.to_socket)
    for n in nt.nodes:
        if n.type=='NORMAL_MAP':n.uv_map=uv.name
    idx=len(me.materials)
    me.materials.append(fac)
    # Faire passer le relevé derrière le retour de la façade déjà taillée.
    r=V((.83845,.54498,0)).normalized();u=Z.cross(r)
    ref=V((35.885,-19.237,0))
    nbt=0
    for v in me.vertices:
        p=v.co
        if not (33<p.x<38 and -21.6<p.y<-16 and 66<p.z<84.2):continue
        x=(p-ref)@u;d=(p-ref)@r
        if -1.68<x<2.68 and -.04<d<.87:
            v.co-=r*((d+.075)*min(1.,(x+1.68)*5,(2.68-x)*5,(84.2-p.z)*3,(p.z-66)*2))
            nbt+=1
    me.update()
    # États d'appareil distincts du pan médian et des deux pans du châtelet.
    J=V((.942,-.336,0)).normalized();K=V((.207,.978,0)).normalized()
    k,l=motif(fac);nfaces=0
    for f in me.polygons:
        p=f.center; x,y,z=p; n=f.normal
        if z<64.8 or y>1.15 or y<-21.6 or x<29.55:continue
        a=(p-A)@T;b=(p-A)@N
        if y>-.067 and 47.12<x<48.23 and z<74.75:continue
        if 47.064<x<47.293 and -2.703<y<-2.35 and 73.86<z<74.89:continue
        if x>42.6:
            t=J if y<-.335*(x-42.7)-4.5 and x<46.78 or y<-5.73 else K
            if x>47.86 and y>-.44:t=V((1,0,0))
            if z>77.85 and n.z>.39:continue
            if x>48.22 and z<70.:continue
        elif y<-15.95 or (a<1. and b<-.5):
            t=u
            if z>82.5 and n.z>.34:continue
        else:
            t=T
            if z>77.78 and n.z>.37:continue
            if z>78.1 and b<-1.15 and n.z>.34:continue
            if b<-3.35 and z<78.4:continue
            # Conserver la profondeur et le vitrage au fond des percements.
            if -.6<a<12.86 and b<-.12 and z<76.46 and n@N>.53:continue
            if 7.25<a<10.6 and 1.93<b<2.085 and z<73.54 and n@N>.54:continue
        if n.z>.66 and z>76.9:continue
        if abs(n.z)>.76:
            e,h=t,t.cross(Z)
        else:
            e,h=(t if abs(n@t)<.715 else t.cross(Z)),Z
        for li in f.loop_indices:
            vv=me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv=(vv@e/k,vv@h/l)
        f.material_index=idx; nfaces+=1
    me.update()
    return dict(faces=nfaces,sommets_en_retrait=nbt,motif=[k,l],calque=uv.name)

class Taille:
    def __init__(self,coll,mats):
        self.mat=mats;self.coll=coll;self.lots={}
        self.sommets=[];self.faces=[];self.ind=[];self.n=0
        self.base(A,T)
    def base(self,p,t):
        self.p=V(p);self.t=V(t).normalized();self.nor=self.t.cross(Z)
    def point(self,x,y,z):return self.p+self.t*x+self.nor*y+Z*z
    def solide(self,anneaux,mi=1):
        k=len(self.sommets);nc=len(anneaux[0])
        inv=normal(anneaux[0])@(anneaux[1][0]-anneaux[0][0])<0
        for j,row in enumerate(anneaux):
            self.sommets.extend(row[::-1] if inv else row)
            if not j:self.faces.append(tuple(reversed(range(k,k+nc))))
            else:
                for i in range(nc):
                    a=k+i;b=k+(i+1)%nc
                    self.faces.append((a-nc,b-nc,b,a))
            k+=nc
        self.faces.append(tuple(range(k-nc,k)))
        self.ind.extend([mi]*(2+(len(anneaux)-1)*nc));self.n+=1
    def dalle(self,x0,x1,y0,y1,z0,z1,m=1):
        assert x1>x0 and y1>y0 and z1>z0
        self.tranche([(x0,z0),(x1,z0),(x1,z1),(x0,z1)],y0,y1,m)
    def tranche(self,xz,d0,d1,m=1):
        self.solide([[self.point(x,d,z)for x,z in xz]for d in (d0,d1)],m)
    def fil(self,x0,x1,yz,m=1):
        self.solide([[self.point(x,y,z) for y,z in yz]for x in (x0,x1)],m)
    def tour(self,x,y,prof,m=1,n=20,angle=0):
        self.solide([[self.point(x+r*cos(tau*i/n+angle),y+r*sin(tau*i/n+angle),z)for i in range(n)]for z,r in prof],m)
    def lot(self,label,bevel=.006):
        name='Logis V35 • '+label
        me=bpy.data.meshes.new(name)
        me.from_pydata(self.sommets,[],self.faces)
        me.update()
        assert not me.validate(),label
        for mat in self.mat:me.materials.append(mat)
        me.polygons.foreach_set('material_index',np.asarray(self.ind,dtype='i'))
        uv=me.uv_layers.new(name='Taille • coordonnées métriques')
        for f in me.polygons:
            n=f.normal;u=Z.cross(n)
            if u.length<.003:u=self.t.copy()
            u.normalize();v=n.cross(u)
            a,b=motif(self.mat[f.material_index])
            for li in f.loop_indices:
                p=me.vertices[me.loops[li].vertex_index].co
                uv.data[li].uv=(p@u/a,p@v/b)
        me.update()
        bm=bmesh.new();bm.from_mesh(me)
        assert all(e.is_contiguous for e in bm.edges)
        assert all(f.calc_area()>1.e-8 for f in bm.faces)
        vol=bm.calc_volume(signed=True)
        assert vol>0
        bm.free()
        ob=bpy.data.objects.new(name,me);self.coll.objects.link(ob)
        if bevel:
            b=ob.modifiers.new('Arêtes adoucies','BEVEL')
            b.width=bevel;b.segments=2;b.limit_method='ANGLE';b.angle_limit=.45;b.harden_normals=True
            b.use_clamp_overlap=True
        self.lots[label]=dict(pierres=self.n,faces=len(self.faces),biseau_mm=round(bevel*1000,2))
        self.n=0;self.sommets=[];self.ind=[];self.faces=[]
        return ob
def consoles(g,x0,x1,nb,z,d=0.,large=.22):
    pas=(x1-x0)/nb
    for i in range(nb):
        x=x0+i*pas
        b=large*.5
        g.fil(x-b,x+b,[(d-.17,z),(d+.093,z),(d+.11,z+.106),(d+.157,z+.143),
              (d+.18,z+.205),(d+.27,z+.258),(d+.276,z+.36),(d-.17,z+.36)],2)
        g.dalle(x-b-.028,x+b+.028,d-.07,d+.288,z+.34,z+.426,1)
    g.fil(x0-b,x1+b,[(d-.085,z+.397),(d+.28,z+.397),(d+.329,z+.434),
          (d+.329,z+.509),(d+.293,z+.54),(d-.085,z+.54)],1)

def logis(g):
    g.base(A,T);x0=-.55;x1=12.945;n=31
    w=(x1-x0)/n
    consoles(g,x0,x1,21,76.34,.034)
    g.lot('Modillons du front sud-est')
    # Arcades sur retrait. Le fond est opaque, comme la maçonnerie du relevé.
    for i in range(n):
        x=x0+(i+.5)*w
        a,b=x-w*.5+.002,x+w*.5-.002
        r=.131;R=.209;z=77.46
        g.dalle(a,b,.115,.252,76.881,77.846,3)
        g.dalle(a,b,.16,.419,76.83,77.008,2)
        for lo,hi in [(a,x-r),(x+r,b)]:
            g.dalle(lo,hi,.246,.376,77.006,z,1)
            g.dalle(lo-.002,hi+.002,.245,.405,z-.065,z-.005,2)
        for j in range(7):
            al=pi*j/7+.005;be=pi*(j+1)/7-.005
            def q(r,t):return (x+r*cos(t),z+r*sin(t))
            g.tranche([q(r,al),q(R,al),q(R,be),q(r,be)],.246,.406 if j==3 else .393,2 if j in (1,4) else 1)
        arc=[(x+R*cos(pi*j/12),z+R*sin(pi*j/12))for j in range(13)]
        g.tranche([(a,z),(a,77.832),(b,77.832),(b,z)]+arc,.248,.361,0)
        g.fil(a-.001,b+.001,[(.07,77.77),(.372,77.77),(.434,77.86),(.434,77.964),(.319,78.004),(.07,78.004)],2)
    g.lot('Trente et une arcatures en retrait',.0034)
    # Seuils, piédroits, linteaux et traverses dans les réservations existantes.
    for x,z,h,w in [(3.51,75.35,.88,.412),(7.46,75.37,.94,.444),(11.13,75.39,.89,.407),
                    (1.84,72.77,1.494,.466),(5.35,72.82,1.485,.459),(12.16,72.84,1.48,.474),
                    (1.18,69.66,1.601,.492),(5.93,69.615,1.593,.487),(11.749,69.68,1.54,.477)]:
        r=.5*w
        d=.098 if z>75 else .135
        g.dalle(x-r-.182,x+r+.182,-.158,d+.041,z-.144,z+.024,2)
        g.dalle(x-r-.177,x+r+.177,-.148,d,z+h-.03,z+h+.148,1)
        for xo in [x-r-.133,x+r-.034]:
            nb=round(h/.289)
            for j in range(nb):
                g.dalle(xo,xo+.167,-.183,d,z+j*h/nb+.003,z+(j+1)*h/nb-.003,1 if j%3 else 2)
        g.dalle(x-r,x+r,-.116,-.098,z,z+h,5)
        for j in range(1,int(h/.317)+1):
            g.dalle(x-r,x+r,-.112,-.044,z+j*.295-.013,z+j*.295+.013,4)
        g.dalle(x-.015,x+.015,-.099,-.054,z,z+h,4)
    g.lot('Embrasures et traverses',.0043)
    # Couverture du contrefort relevé, en deux pentes.
    for j in range(8):
        def pan(h):return 2.235-(h-73.54)*.739
        z=73.54+j*.212;e=z+.211
        g.fil(7.137,10.568,[(pan(z)-.252,z-.023),(pan(z)+.051,z-.023),(pan(e)+.051,e),(pan(e)-.252,e)],1 if j%2 else 2)
    for j in range(4):
        g.fil(7.75,10.55,[(.89-j*.193,75.214+j*.278),(1.054-j*.193,75.214+j*.278),
                        (.86-j*.193,75.497+j*.278),(.694-j*.193,75.497+j*.278)],2)
    g.dalle(7.11,10.59,1.823,2.301,73.425,73.571,2)
    g.lot('Glacis du contrefort',.009)

def retour(g):
    angle=V((46.74,-6.31,0))
    for i,(t,d,n) in enumerate([(V((.9408,-.339,0)),4.54,8),(V((.202,.979,0)),6.229,11)]):
        g.base(angle,t)
        x0,x1=(-d,-.023) if i==0 else (.006,d)
        consoles(g,x0,x1,n,75.968,-.066,.217)
        # Table de couronnement. Conserver les créneaux et leur silhouette.
        g.dalle(x0-.046,x1+.048,-.126,.198,76.46,76.588,1)
        if i:
            intervals=[(-.1,1.15),(1.83,3.72),(4.51,6.14)]
        else:
            intervals=[(-4.49,-3.49),(-2.76,-1.39),(-.81,.075)]
        for lo,hi in intervals:
            g.dalle(lo,hi,-.499,.134,78.094,78.236,2)
    g.lot('Retour d’angle et consoles',.007)
    g.base((41.622,-3.89,0),(1,0,0))
    g.tour(0,0,[(79.075,1.111),(79.206,1.172),(79.305,1.258),(79.409,1.265),(79.48,1.218)],2,36)
    g.tour(0,0,[(79.454,1.32),(79.565,1.32),(79.83,1.099),(80.49,.702),
               (81.1,.409),(81.75,.18),(82.15,.128)],6,36)
    # Pureau décroissant vers l'épi de la tourelle.
    for (za,ra),(zb,rb),n in [((79.568,1.32),(79.83,1.099),2),((79.83,1.099),(80.49,.702),5),
                            ((80.49,.702),(81.1,.409),5),((81.1,.409),(81.75,.18),5)]:
        for k in range(n):
            z=za+(zb-za)*k/n;z1=z+(zb-za)/n
            r0=ra+(rb-ra)*k/n;r1=r0+(rb-ra)/n
            g.tour(0,0,[(z-.015,r0+.023),(z+.003,r0+.025),(z1+.002,r1+.006)],6,36)
    g.tour(0,0,[(81.688,.155),(82.29,.145),(82.33,.178),(82.432,.156),(82.481,.089),
              (82.595,.145),(82.699,.141),(82.731,.07),(82.848,.019)],4,20)
    g.base((44.55,-2.114,0),(1,0,0))
    g.tour(0,0,[(82.28,.615),(82.48,.481),(82.699,.307),(82.943,.195)],6,24)
    g.tour(0,0,[(82.819,.208),(82.978,.207),(83.111,.157),(83.566,.096),(83.674,.191),
              (83.756,.205),(83.861,.149),(83.888,.062),(84.105,.024)],4,24)
    g.lot('Couverture de la tourelle',.005)

def percements(g):
    # Archère du pan oriental, jours étroits de la tour et du contrefort.
    for x,y,t,z,h,w in [
            (47.397,-2.537,(.205,.979,0),73.912,.91,.291),
            (42.232,-4.85,(.844,.536,0),72.11,.91,.183),
            (41.414,-5.014,(.991,-.124,0),74.39,.843,.179),
            (45.713,-6.103,(.29,.957,0),72.03,.961,.187)]:
        g.base((x,y,0),t);a=w/2
        g.dalle(-a-.114,a+.114,-.115,.088,z-.093,z+.009,2)
        g.dalle(-a-.121,a+.121,-.115,.084,z+h-.009,z+h+.118,1)
        for j in range(3):
            for u in (-a-.101,a-.015):
                g.dalle(u,u+.116,-.131,.066,z+h*j/3+.001,z+h*(j+1)/3-.002,1 if j!=1 else 2)
        g.dalle(-a,a,-.063,.012,z,z+h,5)
        g.dalle(-.014,.014,.008,.028,z,z+h,4)
    g.base(A,T)
    g.dalle(8.4,8.899,2.028,2.14,72.694,72.813,2)
    for x in [8.349,8.832]:g.dalle(x,x+.119,1.844,2.136,72.811,73.423,1)
    g.dalle(8.465,8.843,1.896,2.054,72.793,73.435,5)
    g.dalle(8.465,8.843,2.048,2.081,73.081,73.112,4)
    # Corbeaux et extrados de la baie en retour. Le renfoncement du relevé est conservé.
    g.base((47.707,-.14,0),(.992,-.121,0))
    for j in range(9):
        t0=j*pi/9+.006;t1=(j+1)*pi/9-.006
        def v(t,r):return (cos(t)*r,74.03+sin(t)*r*1.26)
        g.tranche([v(t0,.424),v(t0,.624),v(t1,.624),v(t1,.424)],-.238,.104 if j!=4 else .137,2 if j%3 else 1)
    for j in range(9):
        g.dalle(.408,.607,-.246,.095,74.031-(j+1)*.324,74.025-j*.324,1 if j%3 else 2)
    g.lot('Baies du retour et archères',.0045)

def souches(g):
    # Epaulements au droit des deux niveaux de toiture. Les axes viennent des
    # coupes à Z 86, 87 et 88 du relevé partagé par deux objets du master.
    for j,(x,y,h,r,z0) in enumerate([(34.454,-18.05,89.287,.369,82.193),(32.433,-16.236,89.30,.399,81.17)]):
        g.base((x,y,0),(.841,.541,0))
        z=86.34+.758*j
        g.tour(0,0,[(z0,.659),(z-.16,.662),(z+.091,.617),(z+.456,r+.024),(z+.527,r),(h-.37,r-.008)],0,12)
        g.tour(0,0,[(h-.414,r-.005),(h-.381,r+.039),(h-.289,r+.042),(h-.26,r+.011),
                  (h-.141,r+.018),(h-.114,r+.07),(h-.031,r+.071),(h,r+.021)],2,16)
        g.tour(0,0,[(h-.002,.244),(h+.001,.239)],4,16)
    for j,(x,y,tx,ty,w,d,z,h) in enumerate([
            (30.995,-14.683,.75,.661,1.462,1.098,81.59,89.30),
            (35.95,-5.769,.5,.866,.92,.97,80.10,85.108),
            (36.968,-6.327,.5,.866,.918,1.053,79.14,83.246),
            (44.919,-4.019,.941,-.339,1.36,.815,78.37,81.396)]):
        g.base((x,y,0),(tx,ty,0));a=w/2;b=d/2
        g.dalle(-a,a,-b,b,z,h-.306,0)
        for off,e,q in [(-1.097,-1.003,.036),(-.369,-.248,.034),(-.251,-.112,.009),(-.114,0,.074)]:
            g.dalle(-a-q,a+q,-b-q,b+q,h+off,h+e,2 if q>.02 else 1)
        for dx in [-.218,.218]:
            g.dalle(dx*w-.171*w,dx*w+.171*w,-b*.66,b*.66,h-.003,h+.001,4)
    # Solin encastré autour de la souche du retour.
    g.base((44.919,-4.019,0),(.941,-.339,0))
    g.fil(-.798,.825,[(-.246,79.057),(.937,78.861),(.937,79.132),(.559,79.517),
                         (.547,79.746),(.331,79.745),(.269,79.51),(-.246,79.21)],6)
    g.lot('Souches et couronnements des cheminées',.009)
def sculpter(o):
    """Identifier les pétales par leurs anneaux fermés, sans toucher au fût.
    Les angles et la cote du bouton restent ceux du relevé V33."""
    assert o.matrix_world.is_identity
    pos=coins(o);zmax=pos[:,2].max()
    ed=np.empty((len(o.data.edges),2),'i');o.data.edges.foreach_get('vertices',ed.ravel())
    b=np.bincount(ed.min(axis=1),minlength=len(pos))-np.bincount(ed.max(axis=1),minlength=len(pos))
    bornes=np.r_[0,np.flatnonzero(b.cumsum()==0)+1]
    blocs=[(i,j)for i,j in zip(bornes,bornes[1:])if j-i in (56,30) and pos[i:j,2].min()>zmax-(3.99 if o.name.endswith('E03') else .48)]
    if not blocs:return 0
    me=o.data=o.data.copy()
    bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table()
    uv=bm.loops.layers.uv.active;origine=list(bm.verts);retrait=[];count=0
    def courbe(a,ferme,n):
        # Interpolation cubique des retombées et des contours.
        t=np.arange((len(a) if ferme else len(a)-1)*n+(0 if ferme else 1))/n
        i=t.astype(int);u=(t-i).reshape((-1,)+(1,)*(a.ndim-1))
        def at(d):return a[(i+d)%len(a)] if ferme else a[(i+d).clip(0,len(a)-1)]
        q,r,s,w=map(at,(-1,0,1,2))
        return r+.5*u*((s-q)+u*((2*q-5*r+4*s-w)+u*(3*r-3*s+w-q)))
    for i,j in blocs:
        seg=8 if j-i==56 else 6
        v0=origine[i:j]
        caps=[f for f in v0[0].link_faces if len(f.verts)==seg]
        if len(caps)!=1:continue
        mi=caps[0].material_index
        if mi not in (1,3):continue
        count+=1
        a=pos[i:j].reshape((-1,seg,3))
        resol=4 if o.name.endswith('E03') else 2
        data=courbe(a,False,resol)
        anneaux=[]
        for k,ring in enumerate(data):
            raw=courbe(ring,True,resol)
            centre=raw.mean(axis=0)
            phase=np.arange(len(raw))*(tau/len(raw))
            # Nervure centrale et deux sillons, fondus au col et à la pointe.
            env=sin(pi*k/(len(data)-1))**.65
            r=1.+env*(.076*np.cos(phase*4)-.043*np.cos(phase*2))
            r*=1.-.057*env
            pts=centre+(raw-centre)*r[:,None]
            anneaux.append([bm.verts.new(v) for v in pts])
        def face(verts,smooth=True):
            f=bm.faces.new(verts);f.material_index=mi;f.smooth=smooth
            f.normal_update()
            n=f.normal;u=Z.cross(n)
            if u.length<.001:u=V((1,0,0))
            u.normalize();v=n.cross(u)
            for loop in f.loops:
                p=loop.vert.co;loop[uv].uv=(u@p,v@p)
        face(anneaux[0][::-1],False)
        for prev,nxt in zip(anneaux,anneaux[1:]):
            for k in range(len(prev)):face([prev[k-1],prev[k],nxt[k],nxt[k-1]])
        face(anneaux[-1],False)
        retrait.extend(v0)
    bmesh.ops.delete(bm,geom=retrait,context='VERTS')
    assert all(e.is_contiguous for e in bm.edges)
    bm.normal_update();bm.to_mesh(me);bm.free()
    assert not me.validate()
    me.update()
    assert abs(coins(o)[:,2].max()-zmax)<.00001
    if o.name.endswith('E03'):
        b=o.modifiers.new('V35 • taille du bouton','BEVEL')
        gr=o.vertex_groups.new(name='Bouton du fleuron')
        ids=[v.index for v in me.vertices if v.co.z>zmax-.281]
        gr.add(ids,1.,'REPLACE')
        b.limit_method='VGROUP';b.vertex_group=gr.name;b.width=.0068
        b.segments=3;b.harden_normals=True
    o['V35 • lobes retaillés']=count
    return int(count)

def vitrage():
    m=bpy.data.materials[EAU]
    assert not m.library
    nt=m.node_tree;nodes={n.label:n for n in nt.nodes}
    reseau=nodes['Réseau extérieur et verre filtré']
    a=reseau.inputs[1].links[0].from_node
    assert a.type=='MIX_SHADER' and abs(a.inputs[0].default_value-.052)<1.e-4
    bs=a.inputs[1].links[0].from_node
    tr=a.inputs[2].links[0].from_node
    assert bs.type=='BSDF_PRINCIPLED' and tr.type=='BSDF_TRANSPARENT'
    # Le verre extérieur est diélectrique. Ni source ni plan lumineux ajouté.
    a.inputs[0].default_value=.148
    tr.inputs['Color'].default_value=(.49,.565,.59,1)
    bs.inputs['Metallic'].default_value=0.
    bs.inputs['IOR'].default_value=1.522
    bs.inputs['Specular IOR Level'].default_value=.618
    rampe=nodes['Nuance du verre par losange'].color_ramp
    colors=[(.009,.016,.021),(.016,.035,.049),(.028,.046,.058),(.043,.047,.043),(.057,.047,.032)]
    assert len(rampe.elements)==len(colors)
    for e,c in zip(rampe.elements,colors):e.color=(*c,1)
    # Préserver les occlusions et l'irrégularité des carreaux.
    rug=bs.inputs['Roughness'].links[0].from_node
    assert abs(rug.inputs[1].default_value-.274)<.0001
    rug.inputs[1].default_value=.198
    assert all(l.is_valid for l in nt.links)
    return dict(materiau=m.name,coefficient_du_melange_transparent=[.052,.148],
                ior=1.522,metallique=[.22,0],jour=nodes['Jour diffus à travers les carreaux'].inputs['Strength'].default_value)

def appliquer(s):
    if CLE in s:return json.loads(s[CLE])
    assert not bpy.data.collections.get(CLE)
    c=bpy.data.collections.new(CLE)
    s.collection.children.link(c)
    c.color_tag='COLOR_05'
    base=bpy.data.materials[FACADE]
    pierre=bpy.data.materials[TAILLE]
    mats=[base,pierre,bpy.data.materials[LICHEN],patine(base,'Retrait des arcatures',.31),
          simple('Fer vieilli',(.035,.032,.029),.68,.53),simple('Vitre en retrait',(.013,.022,.024),.26,.03),
          bpy.data.materials['Passerelle • ardoises et lichens']]
    bilan={'parement':parement(s,mats)}
    print('Parement',bilan,flush=True)
    g=Taille(c,mats)
    logis(g);retour(g);souches(g);percements(g)
    bilan['tailles']=g.lots
    print('Tailles',g.lots,flush=True)
    bilan['lobes']={o.name:sculpter(o) for o in list(s.objects) if o.name.startswith('Pinacle • ')}
    assert bilan['lobes']['Pinacle • E03']>=15
    bilan['vitraux']=vitrage()
    s[CLE]=json.dumps(bilan,ensure_ascii=False,sort_keys=True)
    bpy.context.view_layer.update()
    print('V35 •',sum(bilan['lobes'].values()),'lobes, verre',bilan['vitraux'],flush=True)
    return bilan

