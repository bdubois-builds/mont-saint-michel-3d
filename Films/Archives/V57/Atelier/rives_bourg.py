"""Trois rives du côté oriental de la Grande Rue, calées sur les échos de bâtiment.
Les entraits, la pose et la teinte des ardoises sont des restitutions.
"""
from taille import *
from degager import pts
SEUIL={
    3:((104.02,-70.37),(101.95,-74.41)),
    5:((111.74,-49.17),(109.79,-54.92)),
    7:((98.93,-80.68),(96.48,-84.99))}
def axes(j):
    a,b=np.array(SEUIL[j]);l=np.linalg.norm(b-a);u=(b-a)/l
    return a,u,u[::-1]*[1,-1],l

def relever(o):
    # Ramener le nez du brisis sous la nouvelle crête. Le décalage est nul
    # sur les deux niveaux inférieurs et sur les autres baies de la maison.
    import bpy
    a,u,d,l=axes(5)
    p=pts(o,False);x=(p[:,:2]-a)@u;y=(p[:,:2]-a)@d
    z=p[:,2]
    f=np.clip((z-21.14)/2.12,0,1)*np.clip((y+1.09)/.84,0,1)*((x>-.287)&(x<l+.38))
    assert f.max()>.31,(o.name,f.max())
    titre='V57 • Ligne de la sablière'
    M=np.asarray(o.matrix_world)
    dz=(-.629*f)[:,None]*np.linalg.inv(M[:3,:3])[:,2]
    assert not o.library and o.data.users==1
    if o.data.library:
        o['V57 • origine']=o.data.name
        o.data=o.data.copy()
    a=o.data.attributes.new(titre,'FLOAT_VECTOR','POINT')
    a.data.foreach_set('vector',dz.astype('f').ravel())
    g=bpy.data.node_groups.get(titre)
    if not g:
        g=bpy.data.node_groups.new(titre,'GeometryNodeTree')
        for n,sens in [('Support','INPUT'),('Rive','OUTPUT')]:g.interface.new_socket(name=n,in_out=sens,socket_type='NodeSocketGeometry')
        sel=g.nodes.new('GeometryNodeInputNamedAttribute');sel.data_type='FLOAT_VECTOR';sel.location=(-301,-142)
        sel.inputs['Name'].default_value=titre
        entree=g.nodes.new('NodeGroupInput');entree.location=(-317,104)
        sortie=g.nodes.new('NodeGroupOutput');sortie.location=(186,120)
        m=g.nodes.new('GeometryNodeSetPosition');m.location=(-55,86)
        l=g.links.new
        l(entree.outputs[0],m.inputs['Geometry']);l(sel.outputs[0],m.inputs['Offset']);l(m.outputs[0],sortie.inputs[0])
    o.modifiers.new(titre,'NODES').node_group=g
    return int(np.sum(f>0))

def bordure(q,limite):
    if not q:return []
    a=q[-1];res=[]
    for b in q:
        r=limite(*a);s=limite(*b)
        if (r<0)!=(s<0):
            p=r/(r-s)
            res.append(tuple((1.-p)*x+p*y for x,y in zip(a,b)))
        if s>=0:res.append(b)
        a=b
    return [p for j,p in enumerate(res)if math.dist(p,res[j-1])>.0002]
def aire(q):return abs(sum(p[0]*r[1]-p[1]*r[0]for p,r in zip(q,q[1:]+q[:1])))/2
def coupe2(o,q,z,t,mat):
    if len(q)>2 and aire(q)>.000018:
        o.panneau(q,decal(z,-t),z,mat)

def bourg(lots):
    for j in (3,5,7):
        a,u,d,L=axes(j)
        # x mesure la façade, y la saillie vers la voie. L'ordre de l'anneau
        # reste direct dans l'espace du Mont grâce à l'inversion de x.
        def P(q):
            x,y,z=q.T
            return np.c_[a+(L-x[:,None])*u+y[:,None]*d,z]
        bois=Lot();rives=Lot();ardoise=Lot();eau=Lot()
        if j==3:
            e=1.312
            contour=[(-.022,-.181),(L+.013,-.181),(L+.013,.826),(L-.882,e),(1.255,e),(-.022,.521)]
            pans=[lambda x,y:22.178+1.104*x,lambda x,y:22.931+1.041*(L-x),lambda x,y:23.53+1.303*(e-y)]
            # Petit pan coupé, pente de chaque versant et arêtier en plomb.
        elif j==5:
            e=1.034
            contour=[(.059,-1.865),(L-.104,-1.865),(L-.104,e),(.059,e)]
            pans=[lambda x,y:22.913-.503*y]
            rives.bloc(.044,L-.086,-2.732,-1.856,23.207,lambda x,y:23.325+.606*(y+2.732),'schiste2')
            rives.tube((.038,-1.865,23.853),(L-.085,-1.865,23.853),.052,'solin',12)
        else:
            e=1.236
            contour=[(-.44,-.589),(L+.04,-.589),(L+.04,.541),(L-.317,e),(-.44,e)]
            pans=[lambda x,y:17.166-.333*y]
        def h(x,y):return min(f(x,y)for f in pans)
        def rive(a,b,prof):
            p=np.array(a);q=np.array(b);v=q-p;n=np.linalg.norm(v);v=v/n
            t=np.r_[-v[1],v[0]]
            for haut,bas,m in [(-.048,-.231,'chene'),(.009,-.073,'solin')]:
                o=[p-t*.018,q-t*.018,q+t*.04,p+t*.04]
                rives.panneau(o,decal(h,bas),decal(h,haut),m,.005)
            if prof:
                a,b=sorted((p[0],q[0]))
                # Chéneau à pans coupés, avec larmier et colliers de soutien.
                z=h((a+b)/2,e)
                for u0,v0 in zip(np.linspace(pi,2*pi,9),np.linspace(pi,2*pi,9)[1:]):
                    def tuyau(r,t):return[e+.091+r*cos(t),z-.032+r*sin(t)]
                    q=[tuyau(.091,u0),tuyau(.091,v0),tuyau(.080,v0),tuyau(.080,u0)]
                    r=Lot();r.panneau(q,a,b,'zinc')
                    lots.ajouter('Grande Rue • Chéneaux',r,lambda q:P(q[:,[2,0,1]]))
                eau.tube((a,e+.18,z-.032),(b,e+.18,z-.032),.012,'solin')
                for x in np.linspace(a+.083,b-.083,int((b-a)/.524)+1):
                    eau.bloc(x-.013,x+.013,e-.02,e+.142,z-.141,z-.118,'fer')
        if j==7:
            # Fermer la sous-face sur la sablière noire de la maison à colombage.
            bois.bloc(.047,L-.061,-.282,-.102,16.484,17.181,'chene')
            eau.bloc(.007,L-.035,-.117,-.091,16.89,17.146,'solin')
        for p,q in zip(contour[1:],contour[2:]+contour[:1]):
            if j!=3 or p[1]>=.68:rive(p,q,p[1]==q[1]==e)
        for i,z in enumerate(pans):
            def admissible(q):
                for f in pans:
                    if f!=z:q=bordure(q,lambda x,y:f(x,y)-z(x,y))
                return q
            poly=admissible(contour)
            coupe2(bois,poly,decal(z,-.027),.111,'chene')
            coupe2(ardoise,poly,decal(z,-.012),.039,'schiste5')
            x,y=np.array(poly).T;lo=x.min();hi=x.max();p=y.min();q=y.max()
            # Lits horizontaux à joints décalés, orientés pour chacun des versants.
            renverse=j==3 and i<2
            if renverse:lo,hi,p,q=p,q,lo,hi
            n=max(1,round((q-p)/(.117 if j==3 else .145)))
            for k in range(n):
                v,w=np.linspace(p,q,n+1)[k:k+2]
                v+=.0015;w-=.0014
                for r,t in coupe(lo-.165*(k%2),hi+.098,.233):
                    r+=.0021;t-=.0021
                    l=[(r,v),(t,v),(t,w),(r,w)]
                    if renverse:l=[(y,x)for x,y in l]
                    for a0,b0 in zip(poly,poly[1:]+poly[:1]):
                        l=bordure(l,lambda x,y:(b0[0]-a0[0])*(y-a0[1])-(b0[1]-a0[1])*(x-a0[0]))
                    teinte=R.choices(['schiste1','schiste2','schiste3','schiste4','schiste5','patine'],[32,26,26,7,8,1 if j!=5 else 2])[0]
                    coupe2(ardoise,l,decal(z,R.uniform(-.004,.004)),.02,teinte)
            for p1,p2 in zip(poly,poly[1:]+poly[:1]):
                if any(max(abs(f(*s)-z(*s))for s in [p1,p2])<1e-5 for f in pans[i+1:]):
                    rives.tube((*p1,z(*p1)+.009),(*p2,z(*p2)+.009),.04,'solin')
                if j==3 and all(abs(x)<.035 or abs(x-L)<.035 for x,y in (p1,p2)):
                    rive(p1,p2,False)
        for x in np.linspace(.16,L-.16,max(3,int(L/.533))):
            y=e-.077
            if j==3:y=min(y,.472+x*.615,.788+(L-x)*.49)
            if j==7 and x>L-.32:y=.668
            if j==5 and x>L-.179:continue
            z=h(x,y)-.181
            for u0,v0 in [(-.203,y*.5),(y*.5,y)]:
                bois.bloc(x-.049,x+.049,u0,v0,decal(h,-.235),decal(h,-.117),'chene',.004)
            bois.tube((x,-.15,z-.623),(x,y-.14,z-.028),.057,'chene',8)
            if j!=3:bois.bloc(x-.047,x+.047,-.199,.067,z-.703,z-.112,'chene')
        v={3:'080 • Demi-croupe',5:'043 • Retour sur rue',7:'039 • Auvent'}[j]
        for nom,obj in [('Voliges et consoles',bois),('Couverture',ardoise),('Rives',rives),('Zinguerie',eau)]:lots.ajouter('Bourg • '+v+' • '+nom,obj,P)
