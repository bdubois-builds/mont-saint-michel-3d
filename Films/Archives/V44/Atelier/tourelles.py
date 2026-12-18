"""Châtelet. Repère IGN69 du master, xy en mètres après déduction de 367760 et 6846810.
Les objets d'origine restent dans le master. Un masque enlève les anciens créneaux,
deux clés relatives ramènent le parement et son support au même profil.
"""
from maille import *
import numpy as np
from math import sin,cos,asin,pi
from random import Random
from shapely.geometry import Polygon,box
from shapely import constrained_delaunay_triangles as triangles

COL='V44 • Terrasse du Châtelet'
PORTE='Châtelet • porte, tourelles et machicoulis'
ASSISES='Châtelet • assises des deux tourelles et du tympan'
ETOFFES='Châtelet • pavoisement'
SCANS=('Châtelet et logis','Merveille')
CLE='V44 • Profil des deux tambours'
def ancien(c):
    # Les tambours sont continus de la base au cordon. Seuls les îlots
    # indépendants de l'attique et de l'ancien parapet sont écartés.
    return c.z>73.43 or (abs(c.z-73.035)<.003 and abs(c.x-48.03)<.15)
TESTS={PORTE:ancien}
A=.034
O=np.array([47.68,19.175])
E=np.array([cos(A),sin(A)])
N=np.array([-sin(A),cos(A)])
def xy(u,v):return tuple(O+u*E+v*N)
def pt(u,v,h):return (*xy(u,v),h)
def profil(V):
    W=V.astype(float).copy()
    x,y,z=W.T
    d=np.array([.9963,.086]);d/=np.linalg.norm(d)
    B=V[:,:2]-[48.06,19.36]
    u=B@d;v=B@np.array([-d[1],d[0]])+.18
    # Ajustement progressif sur l'encorbellement, jambages intacts.
    t=np.clip((z-57.47)/1.72,0,1)
    a=np.sign(u)*np.interp(np.abs(u),[0,1,2.44,4.3],[0,.985,2.515,4.486])
    q=np.interp(v,[-6,-.72,.18,2],[-6,-.77,.091,2.035])
    W[:,:2]+=t[:,None]*(O+a[:,None]*E+q[:,None]*N-W[:,:2])
    # Le fond du tympan est un long quadrilatère. L'enfoncer sous les assises
    # pour éviter qu'il ressorte à mi-hauteur à la suite de la rotation.
    K=(np.abs(z-73.18)<.001)&(np.abs(v-.18)<.02)
    W[K,:2]-=.149*N
    # Conserver les trois bandeaux, les baies et les jours de tir.
    z[:]=np.interp(z,[43,59.23,62.41,63.55,66.13,66.42,67.40,68.81,70.66,71.54,71.85,72.55,72.88,73.50,74.26],
                      [43,59.23,62.18,63.32,65.52,65.81,66.49,67.90,69.38,70.26,70.50,70.96,71.25,71.31,72.86])
    return W
# Le pavoisement se translate en bloc, y compris ses étoiles et ses six clés.
DEPLACEMENT=(-.394,-.735,-1.84)
LOGIS='Merveille • logis et contreforts à l’est'
POLY=[(39.489384,17.222498),(45.09532,18.455805),(42.998272,27.987856),
      (38.19559,26.931265),(37.392334,26.754549),(38.931778,19.757067)]
def flanc(ma,cap):
    # Découpe du coin qui occultait la tourelle ouest, à partir de la dernière
    # assise du bloc V43. Garder ses cinq autres arêtes et ses retours de façade.
    socle=Polygon(POLY)
    reserve=box(42.455,16.95,45.31,21.106)
    retrait=socle.difference(reserve)
    toit=socle.intersection(reserve)
    def cote(polygone,a,b):
        from shapely.geometry.polygon import orient
        J=list(orient(polygone,sign=1).exterior.coords)
        for (x,y),(X,Y) in zip(J,J[1:]):
            ma.face([(x,y,a),(X,Y,a),(X,Y,b),(x,y,b)],M_MOELLON)
    def dessus(polygone,a,m):
        for q in triangles(polygone).geoms:
            ma.face([(x,y,a)for x,y in list(q.exterior.coords)[:-1]],m,vers=(0,0,1))
    cote(socle,69.21,71.32)
    cote(retrait,71.32,75.34)
    dessus(retrait,75.34,M_MOELLON)
    dessus(toit,71.32,M_TAILLE)
    # Retour de la couvertine vers le logis, environ 1 m au-dessus du tablier.
    for x,y,l,w in [(42.762,18.001,.52,3.11),(43.28,20.641,.78,.444)]:
        ma.boite((x,y),(l,0),(0,w),71.26,72.176,M_MOELLON)
        for j in range(5 if w>l else 2):
            if w>l:a,b,L,W=x-.024,y+j*w/5,l+.048,w/5-.005
            else:a,b,L,W=x+j*l/2,y-.024,l/2-.005,w+.048
            cap.boite((a,b),(L,0),(0,W),72.17,72.331,M_TAILLE)
def retailler(V,n):
    x,y,z=V.T
    if n==LOGIS:
        ids=np.flatnonzero((np.abs(z-75.34)<.001)&np.any([np.hypot(x-a,y-b)<.001 for a,b in POLY],axis=0))
        assert len(ids)==6
        return ids
    # Retours du relevé tombant sous la nouvelle couverture. Le haut de la souche reste visible.
    k=(x>=43.32)&(x<51.03)&(y>=13.45)&(y<18.32)&(z>71.47)&(z<74.94)
    k&=(y>15.52) | ((x>45.15)&(x<49.18)&(y>14.88)&(z<73.86))
    k|=(x>45.512)&(x<50.747)&(y>13.532)&(y<15.97)&(z>71.506)&(z<80.24)
    return np.flatnonzero(k)
def caler(scene):
    result={}
    for nom in (PORTE,ASSISES):
        o=scene.objects[nom]
        assert o.parent is None and not o.library and not o.data.shape_keys and o.matrix_world==__import__('mathutils').Matrix.Identity(4)
        if o.data.library or o.data.users>1:o.data=o.data.copy()
        base=o.shape_key_add(name='V43 • Base',from_mix=False)
        W=np.empty(len(base.data)*3,'f');base.data.foreach_get('co',W)
        cle=o.shape_key_add(name=CLE,from_mix=False)
        cle.data.foreach_set('co',profil(W.reshape(-1,3)).ravel().astype('f'))
        cle.value=1
    result[PORTE]=masquer(scene.objects[PORTE],ancien)
    assert result[PORTE]==47*8,result
    for n in (*SCANS,LOGIS):
        o=scene.objects[n]
        if o.data.library:o.data=o.data.copy()
        M=np.array(o.matrix_world);V=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',V)
        ids=retailler(V.reshape(-1,3)@M[:3,:3].T+M[:3,3],n)
        result[n]=len(ids)
        if not len(ids):continue
        g=o.vertex_groups.new(name=MASQUE);g.add(ids.tolist(),1.0,'REPLACE')
        mod=o.modifiers.new(MASQUE,'MASK');mod.vertex_group=g.name;mod.invert_vertex_group=True
    f=scene.objects[ETOFFES];assert len(f.data.shape_keys.key_blocks)==6 and f.parent is None
    f.delta_location=DEPLACEMENT
    return result
def construire(collection):
    from shapely.geometry import Point
    rng=Random(4401)
    objets=[Maille(f'V44 • {j+1:02d} · {n}') for j,n in enumerate([
        'Parapet ouest','Parapet est','Mâchicoulis du front','Tablettes et chaperons',
        'Dallage et collecte des eaux','Scellements du pavoisement','Pignon et rive est',
        'Couverture à deux versants','Faîtage et solins','Raccord au logis ouest','Souche et collerette','Lit de pose sous le seuil'])]
    ou,est,mur,cap,sol,fer,pig,toit,zinc,retour,chem,lit=objets
    flanc(retour,cap)
    def cadre(ma,a,b,c,d,z,h,m):
        ma.prisme(*[[pt(u,v,k)for u,v in [(a,c),(b,c),(b,d),(a,d)]]for k in (z,h)],m)
    def pierre():
        return rng.choice((M_TAILLE,M_TAILLE,M_PT,M_TAILLE,M_COURONNE))
    # Les merlons épousent la courbure des fûts. La gorge est ouverte vers le toit.
    demi=2.515
    for signe,ma in ((-1,ou),(1,est)):
        def arc(a,b,r,h,z,H,mat=ma,m=None):
            # Angles comptés depuis l'axe de la passerelle, puis vers le flanc.
            def tranche(t,T):
                J=np.linspace(a,b,max(2,math.ceil((b-a)/.085)+1))
                return [pt(signe*(demi-R*cos(w)),R*sin(w),t)for R,vals in ((h,J),(r,J[::-1]))for w in vals]
            mat.prisme(tranche(z,0),tranche(H,0),m or pierre())
        debut=.305;fin=3.99 if signe>0 else 2.386;count=4 if signe>0 else 3;pas=(fin-debut)/count
        # Noyau en retrait et joints très fins entre les pierres.
        arc(debut,fin,1.198,1.604,71.231,72.244,ma,M_PAVE)
        for rang in range(4):
            bornes=[debut]+[t for t in np.arange(debut+(.161 if rang%2 else .342),fin-.075,.346)]+[fin]
            for a,b in zip(bornes,bornes[1:]):
                arc(a+.002,b-.002,1.181,1.631+rng.random()*.009,71.247+rang*.25,71.489+rang*.25)
        for j in range(count):
            a=debut+j*pas;b=a+pas*.645
            if j==count-1:b+=.075
            for rang in range(2):
                milieu=(a+b)/2+(.065 if rang else -.065)
                for l,r in [(a,milieu-.002),(milieu+.002,b)]:
                    arc(l,r,1.176,1.637,72.237+.22*rang,72.454+.22*rang)
            arc(a-.015,b+.015,1.155,1.659,72.673,72.79+.018*signe,cap,M_TAILLE)
            arc(b+.016,a+pas-.004,1.170,1.647,72.228,72.284,cap,M_PT)
        # Raccorder les deux arcs au dos du linteau, sans jour dans la gorge.
        def raccord(liste,h,H,ma,m):
            ma.prisme([(x,y,h)for x,y in liste],[(x,y,H)for x,y in liste],m)
        raccord([xy(signe*a,b) for a,b in [(1.048,.11),(1.365,.38),(1.157,.52),(1.048,.541)]],71.242,72.276,ma,M_PT)
        if signe<0:
            pol=[(43.91,20.168),(44.293,19.847),(44.036,20.817),(43.633,20.813)]
        else:
            pol=[xy(3.34,-.921),xy(3.61,-1.211),xy(3.632,-1.432),xy(3.28,-1.42)]
        raccord(pol,71.22,72.222,ma,M_MOELLON)
        raccord(pol,72.215,72.30,cap,M_TAILLE)
    # Front central et appuis des deux merlons.
    cadre(mur,-1.06,1.06,.047,.594,71.084,72.246,M_PAVE)
    for rang in range(5):
        J=np.linspace(-1.01,1.01,5 if rang%2 else 4)
        for a,b in zip(J,J[1:]):cadre(mur,a+.004,b-.004,.558,.625+rng.uniform(-.005,.005),71.081+rang*.234,71.309+rang*.234,pierre())
    for a,b in [(-1.02,-.36),(.36,1.02)]:
        for z in [72.237,72.462]:cadre(mur,a,b,.065,.613,z,z+.222,pierre())
        cadre(cap,a-.024,b+.024,.036,.649,72.681,72.811,M_TAILLE)
    cadre(cap,-.363,.363,.042,.633,72.235,72.297,M_PT)
    # Dalles sur le tablier plein, lits de mortier apparents dans les joints.
    dalle=box(-3.47,-1.64,3.48,.14)
    for s in [-1,1]:dalle=dalle.union(Point(s*demi,0).buffer(1.40,quad_segs=32))
    for i in range(8):
        v=-1.65+.41*i;u=-4.42-(i%2)*.38
        while u<4.1:
            a=u;u+=rng.uniform(.64,.94)
            q=dalle.intersection(box(a+.005,v+.005,u-.005,v+.405))
            if q.area<.005:continue
            h=71.344+rng.uniform(-.004,.004)
            for g in triangles(q).geoms:
                sol.face([pt(x,y,h)for x,y in list(g.exterior.coords)[:-1]],M_TAILLE,vers=(0,0,1))
            P=list(q.exterior.coords)
            for (x,y),(X,Y) in zip(P,P[1:]):
                sol.face([pt(x,y,h),pt(X,Y,h),pt(X,Y,71.248),pt(x,y,71.248)],M_PT)
    for X in (-1.068,1.428):
        A0=np.array([.9963,.086]);A0/=np.linalg.norm(A0)
        cx,cy=np.array([48.06,19.36])-X*A0+.201*np.array([-A0[1],A0[0]])+DEPLACEMENT[:2]
        def anneau(r,h):
            return [(cx+r*cos(w),cy+r*sin(w),h)for w in np.arange(24)*pi/12]
        for r,h,R,H in [(.178,71.293,.165,71.388),(.086,71.381,.057,71.72),(.079,71.68,.079,71.737)]:
            fer.prisme(anneau(r,h),anneau(R,H),M_FER)
    # Deux pans relevés entre les têtes de mur. La souche mesurée est reconstruite plus bas.
    def ligne(u,k):
        return [pt(u,v,h+k)for v,h in [(-5.70,71.57),(-3.25,74.305),(-.89,71.51)]]
    def pan(ma,u,U,z,h,m):
        for j in (0,1):
            # Faces parallèles en coupe verticale, sans n-gone concave.
            def cote(a):
                return [ligne(a,z)[j],ligne(a,z)[j+1],ligne(a,h)[j+1],ligne(a,h)[j]]
            ma.prisme(cote(u),cote(U),m)
    for j in (0,1):
        def eave(u):
            p,q=ligne(u,-.067)[j:j+2]
            return [(*p[:2],71.223),(*q[:2],71.223),q,p]
        pig.prisme(eave(-4.49),eave(3.42),M_MOELLON)
    pan(toit,-4.53,3.343,-.075,.004,M_LAUZE)
    cadre(zinc,-4.54,3.34,-3.309,-3.186,74.222,74.359,M_PLOMB)
    for x0,x1 in [(-4.59,-4.48),(3.282,3.414)]:
        pan(zinc,x0,x1,-.036,.06,M_PLOMB)
    # Parapet de rive et deux cordons au retour de l'égout.
    cadre(pig,3.28,3.64,-5.91,-1.21,71.2,72.64,M_MOELLON)
    for a,b in zip(np.linspace(-5.95,-1.15,9),np.linspace(-5.95,-1.15,9)[1:]):
        cadre(cap,3.26,3.67,a+.004,b-.004,72.632,72.782,M_TAILLE)
    for v,h in [(-5.72,71.51),(-.89,71.47)]:cadre(zinc,-4.50,3.29,v-.056,v+.056,h-.10,h,M_PLOMB)
    # Le retour du rampant sud est plus haut que le plan principal.
    # Le ressaut et la souche sont visibles dans les deux bandes du vol.
    pig.boite((47.65,13.712),(1.505,0),(0,2.02),71.193,73.633,M_MOELLON)
    for l,r,a,b in [(47.594,48.396,73.677,74.185),(48.396,49.221,74.185,73.677)]:
        def rive(y):
            return [(l,y,73.622),(r,y,73.622),(r,y,b),(l,y,a)]
        toit.prisme(rive(13.656),rive(15.939),M_LAUZE)
    zinc.boite((48.334,13.629),(.124,0),(0,2.31),74.132,74.212,M_PLOMB)
    def cercle(r,h):
        return [(49.772+r*cos(t),14.345+r*sin(t),h)for t in np.arange(48)*pi/24]
    for r,R,z,h,m in [(.523,.475,71.3,74.29,M_MOELLON),(.503,.491,74.282,74.411,M_TAILLE),
                      (.466,.429,74.397,79.15,M_MOELLON),(.440,.507,79.148,79.239,M_TAILLE),
                      (.507,.508,79.225,79.356,M_PT),(.456,.412,79.354,79.542,M_TAILLE)]:
        chem.prisme(cercle(r,z),cercle(R,h),m)
    for t in np.arange(18)*pi/9:
        a=t+.004;b=t+pi/9-.004
        chem.prisme(*[[(49.772+r*cos(j),14.345+r*sin(j),h) for r,j in [(.275,a),(.427,a),(.427,b),(.275,b)]] for h in (79.535,79.612)],M_TAILLE)
    chem.prisme(cercle(.283,79.537),cercle(.283,79.548),M_FER)
    # Les lits se chevauchent de 17 mm. L'arête basse sort de la pente
    # pour que la lumière rasante révèle le pureau, même en vue de biais.
    for direction,ybas,zbas in ((1,-.89,71.51),(-1,-5.70,71.57)):
        longueur=math.hypot(ybas+3.25,74.305-zbas)
        pas=longueur/26
        pente=np.array([(-3.25-ybas)/longueur,(74.305-zbas)/longueur])
        normale=np.array([direction*pente[1],-direction*pente[0]])
        def position(u,d,l):
            y,h=np.array([ybas,zbas])+pente*d+normale*l
            return pt(u,y,h)
        for rang in range(26):
            u=-4.481-.115*(rang%2)
            while u<3.28:
                a=max(u,-4.481);u+=rng.uniform(.204,.249);b=min(u-.0026,3.28)
                if b-a<.015:continue
                d=rang*pas+rng.uniform(-.0025,.0025)
                t=min((rang+1)*pas+.017,longueur)
                ep=rng.uniform(.015,.020)
                def flanc_lauze(v):
                    return [position(v,d,ep-.0058),position(v,d,ep),position(v,t,.0073),position(v,t,.0015)]
                toit.prisme(flanc_lauze(a),flanc_lauze(b),M_LAUZE)
    # Encadrements des petites baies suivant le fond de tableau existant.
    # Les deux baies médianes conservent les barres de la V43.
    for l,z,h in [(.089,59.388,59.675),(.143,62.77,63.269),(.231,67.09,67.898),(.182,69.62,70.256)]:
        cadre(fer,-l,l,.1124,.115,z,h,M_VITRE)
        for x in [-l,0,l]:cadre(fer,x-.009,x+.009,.115,.134,z,h,M_FER)
        for dz in [z,h]:cadre(fer,-l-.012,l+.012,.115,.147,dz-.014,dz+.013,M_FER)
        for t in np.linspace(z,h,6)[1:-1]:
            cadre(fer,-l,l,.115,.128,t-.004,t+.004,M_FER)
        cadre(mur,-l-.089,l+.089,.112,.197,z-.093,z+.008,M_TAILLE)
        cadre(mur,-l-.104,l+.104,.104,.181,h-.011,h+.117,M_TAILLE)
    # Aux deux écoinçons le nez de marche de la V43 s'arrête avant la porte.
    # Le lit reste sous les pierres (53,606 et 53,45 m) et s'engage dans les piédroits.
    axe=np.array([.9963,.086]);axe/=np.linalg.norm(axe)
    nord=np.array([-axe[1],axe[0]])
    def appui(a,b,t,T,z,h,m):
        def q(k):
            return [(*(np.array([48.06,19.36])+axe*u+nord*v),k)for u,v in [(a,t),(b,t),(b,T),(a,T)]]
        lit.prisme(q(z),q(h),m)
    appui(-1.956,1.956,-.31,.815,52.648,53.432,M_MOELLON)
    appui(-1.947,1.947,-.236,.542,53.429,53.571,M_PAVE)
    for a,b in zip([-1.945,-1.12,-.402,.356,1.118],[-1.12,-.402,.356,1.118,1.945]):
        appui(a+.003,b-.003,-.19,.537,53.566,53.601,M_TAILLE)
    resultats=[]
    for ma in objets:
        ob=ma.objet(collection)
        if ma in (ou,est,mur,cap,sol,chem,retour):
            for j,mat in enumerate(ob.data.materials):
                if mat.name in (M_TAILLE,M_PT,M_COURONNE):
                    ob.data.materials[j]=bpy.data.materials['Châtelet  •  Assises et encorbellement']
            a=ob.data.attributes.new('MSM • assise','FLOAT','FACE')
            a.data.foreach_set('value',np.array([.997+.096*sin(53.3*f.center.z+3.1*f.center.x+f.center.y*2.3) for f in ob.data.polygons],'f'))
        if ma==toit:
            m=ob.data.materials[0].copy()
            m.name='V44 • Ardoises du Châtelet'
            ob.data.materials[0]=m
            nodes=m.node_tree.nodes;lier=m.node_tree.links.new
            bs=next(n for n in nodes if n.type=='BSDF_PRINCIPLED')
            couleur=bs.inputs['Base Color']
            a=nodes.new('ShaderNodeAttribute');a.attribute_name='MSM • schiste'
            n=nodes.new('ShaderNodeMixRGB');n.blend_type='MULTIPLY';n.inputs[0].default_value=1
            if couleur.is_linked:lier(couleur.links[0].from_socket,n.inputs[1])
            else:n.inputs[1].default_value=couleur.default_value
            lier(a.outputs['Color'],n.inputs[2]);lier(n.outputs[0],couleur)
            cc=ob.data.color_attributes.new(name='MSM • schiste',type='FLOAT_COLOR',domain='CORNER')
            tons=np.array([rng.uniform(.64,1.08) for _ in range((len(ma.f)+5)//6)])
            indices=np.repeat(np.arange(len(ma.f))//6,[len(f)for f in ma.f])
            t=tons[indices];cc.data.foreach_set('color',np.column_stack([.51*t,.694*t,.922*t,np.ones_like(t)]).astype('f').ravel())
        ob['releve']='IGN LiDAR HD · bandes 21 et 22 · IGN69'
        ob['interpretation']='Profil et deux pans mesurés. Détail des joints, des créneaux et des solins interprété. Voir Mont-V44.pdf.'
        resultats.append(dict(nom=ob.name,sommets=len(ma.v),faces=len(ma.f)))
    return resultats

