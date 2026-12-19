"""Palier du logis. Voir Grande Rue 122 (armure) et 123, 126 (écus).
Les cotes et les détails hors champ sont interprétés dans le repère de V60.
Les volumes du porche, les marches et tout l'intérieur restent ceux de V60.
"""
from math import pi, sin, cos
from random import Random

import bpy
import bmesh
from mathutils import Vector as V, Matrix

TAU = 2*pi


def mat(nom, sombre, clair, grain, metal=.0, rug=.65, relief=.00055):
    m = bpy.data.materials.new('V61 • '+nom)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    bs = n.get('Principled BSDF')
    bs.location = (220, 100)
    n.get('Material Output').location = (530, 100)
    bs.inputs['Metallic'].default_value = metal
    bs.inputs['Roughness'].default_value = rug
    coord = n.new('ShaderNodeTexCoord')
    coord.location = (-810, 10)
    def bruit(freq, y):
        a = n.new('ShaderNodeTexNoise')
        a.location = (-560, y)
        a.inputs['Scale'].default_value = freq
        a.inputs['Detail'].default_value = 5
        a.inputs['Roughness'].default_value = .65
        l.new(coord.outputs['Object'], a.inputs['Vector'])
        return a.outputs['Fac']
    patine = n.new('ShaderNodeValToRGB')
    patine.location = (-260, 260)
    for e, d, rgb in zip(patine.color_ramp.elements, (.31,.68), (sombre,clair)):
        e.position, e.color = d, (*rgb, 1)
    l.new(bruit(grain, 270), patine.inputs['Fac'])
    l.new(patine.outputs['Color'], bs.inputs['Base Color'])
    bump = n.new('ShaderNodeBump')
    bump.location = (-170, -90)
    bump.inputs['Strength'].default_value = .38
    bump.inputs['Distance'].default_value = relief
    l.new(bruit(218, -100), bump.inputs['Height'])
    l.new(bump.outputs['Normal'], bs.inputs['Normal'])
    return m


class Piece:
    """Panneaux, viroles et petits reliefs dans un même repère métrique."""
    def __init__(self):
        self.verts, self.faces, self.mats, self.lisse = [], [], [], []

    def points(self, pts):
        i = len(self.verts)
        self.verts.extend(V(p) for p in pts)
        return list(range(i,len(self.verts)))

    def face(self, m, ids, doux=True):
        self.faces.append(ids)
        self.mats.append(m)
        self.lisse.append(doux)

    def entre(self, m, a, b, fermer=True, doux=True):
        for j in range(0 if fermer else 1,len(a)):
            self.face(m,[a[j-1],a[j],b[j],b[j-1]],doux)

    def forme(self, m, rangs, doux=True):
        """Section fermée, deux fonds plats."""
        for i,pts in enumerate(rangs):
            r = self.points(pts)
            if not i:
                self.face(m,r[::-1],False)
            else:
                self.entre(m,prev,r,doux=doux)
            prev=r
        self.face(m,r,False)

    def fil(self, m, pts, rayon, n=8):
        pts = list(map(V,pts))
        u = (pts[1]-pts[0]).orthogonal().normalized()
        def cercle(i,p):
            nonlocal u
            t = (pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
            v = t.cross(u).normalized()
            u = v.cross(t)
            return [p+rayon*(u*cos(TAU*k/n)+v*sin(TAU*k/n)) for k in range(n)]
        self.forme(m,(cercle(i,p) for i,p in enumerate(pts)))

    def bosse(self, m, p, a, b, h, n=12):
        x,y,z=p
        self.forme(m,([(x+a*cos(t)*cos(TAU*i/n),y+b*cos(t)*sin(TAU*i/n),z+h*sin(t))
                        for i in range(n)] for t in (-1.42,-.96,-.48,0,.48,.96,1.42)))

    def panneau(self, m, fn, nu, nv, ep, bord=None, r=.003):
        """Deux peaux jointes sur leur périmètre. Épaisseur dans l'axe local."""
        faces=[]
        for cote in (0,ep):
            rows=[]
            for j in range(nv+1):
                row=self.points(fn(i/nu,j/nv,cote) for i in range(nu+1))
                if rows:
                    self.entre(m,rows[-1],row,False)
                rows.append(row)
            faces.append(rows[0][:-1]+[row[-1] for row in rows[:-1]]
                         +rows[-1][:0:-1]+[row[0] for row in rows[:0:-1]])
        self.entre(m,*faces,doux=False)
        if bord:
            self.fil(bord, [self.verts[k] for k in faces[0]+faces[0][:1]], r)

    def poser(self, coll, nom, repere, chanfrein=0):
        mesh = bpy.data.meshes.new('V61 • Logis • '+nom)
        mesh.from_pydata(self.verts, [], self.faces)
        ids = list(dict.fromkeys(self.mats))
        for m in ids:
            mesh.materials.append(m)
        mesh.polygons.foreach_set('material_index',[ids.index(m) for m in self.mats])
        mesh.polygons.foreach_set('use_smooth',self.lisse)
        assert not mesh.validate(), nom
        bm = bmesh.new()
        bm.from_mesh(mesh)
        assert all(e.is_manifold for e in bm.edges), nom
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        o = bpy.data.objects.new(mesh.name,mesh)
        coll.objects.link(o)
        o.matrix_world = repere
        if chanfrein:
            b = o.modifiers.new('Usure des angles','BEVEL')
            b.width, b.segments, b.harden_normals = chanfrein, 2, True
        return len(mesh.polygons)


def garde(coll,repere,fer,noir,usure):
    """Visière en étrave, plastron battu, épaules asymétriques et pans de maille."""
    k = Piece()
    cuir = mat('Courroies',(.012,.006,.004),(.085,.032,.017),14)
    maille = mat('Maille étamée',(.024,.027,.028),(.152,.171,.168),92,.71,.55,.0009)
    # Maillons alternés en relief sur la jupe. Pas de texture externe.
    n,l = maille.node_tree.nodes, maille.node_tree.links
    # Deux ondes croisées font lire les rangées de mailles à courte distance.
    vague=n.new('ShaderNodeTexWave')
    vague.location=(-545,-520)
    vague.wave_type='BANDS'
    vague.bands_direction='Z'
    vague.wave_profile='SIN'
    vague.inputs['Scale'].default_value=35
    vague.inputs['Distortion'].default_value=1.2
    l.new(next(t for t in n if t.type=='TEX_COORD').outputs['Object'], vague.inputs[0])
    chaine=n.new('ShaderNodeTexWave')
    chaine.location=(-545,-930)
    chaine.bands_direction='DIAGONAL'
    chaine.inputs['Scale'].default_value=61
    chaine.inputs['Distortion'].default_value=1.1
    l.new(next(t for t in n if t.type=='TEX_COORD').outputs['Object'], chaine.inputs[0])
    trame=n.new('ShaderNodeMath')
    trame.operation='MULTIPLY'
    trame.location=(-320,-770)
    l.new(vague.outputs[0],trame.inputs[0])
    l.new(chaine.outputs[0],trame.inputs[1])
    b=n.new('ShaderNodeBump')
    b.location=(-165,-430)
    b.inputs['Distance'].default_value=.0015
    b.inputs['Strength'].default_value=.62
    l.new(trame.outputs[0],b.inputs['Height'])
    l.new(b.outputs['Normal'],n.get('Bump').inputs['Normal'])

    def rive(m,p,r=.008):
        k.bosse(m,p,r,r*.77,r,8)
    def tole(m, sections, n=32, bourrelet=False):
        def anneau(z,x,y,a,b,pointe=0):
            return [(x+a*sin(t),y-b*cos(t)-pointe*max(0,1-abs(t)/1.16)**2,z)
                    for t in (TAU*i/n-pi for i in range(n))]
        rangs = [anneau(*v) for v in sections]
        k.forme(m,rangs)
        if bourrelet:
            k.fil(usure,rangs[0]+rangs[0][:1],.0035)
    # Cuirasse galbée et arête martelée.
    tole(fer,[(1.025,0,.013,.184,.127,.006),(1.095,0,.012,.192,.133,.014),
              (1.24,0,.019,.236,.16,.023),(1.316,0,.021,.24,.16,.026),
              (1.413,0,.023,.208,.126,.015),(1.458,0,.022,.161,.104,.006),
              (1.49,0,.022,.094,.085)],48,True)
    tole(noir,[(1.42,0,.018,.112,.094),(1.65,-.012,.009,.096,.089)])
    tole(fer,[(1.478,0,.02,.146,.134),(1.507,-.003,.018,.113,.105),
              (1.6,-.01,.01,.107,.104)],32,True)
    # Calotte sous le ventail et crête rabattue.
    tole(fer,[(1.565,-.01,.009,.101,.095),(1.624,-.014,.004,.123,.114),
              (1.711,-.019,0,.131,.127),(1.748,-.02,.001,.117,.114),
              (1.798,-.021,.006,.062,.071),(1.811,-.022,.008,.022,.029)],40)
    k.fil(usure,[(-.021,y,z) for y,z in [(.127,1.69),(.111,1.754),(.064,1.811),(.01,1.844),
              (-.052,1.807),(-.11,1.754),(-.144,1.733)]],.008)
    # L'ouverture au-dessus et les trois rangées d'évents donnent sur un fond noir.
    tole(noir,[(1.567,-.011,-.006,.107,.111,.028),
               (1.672,-.016,-.005,.124,.127,.045),(1.728,-.02,-.003,.123,.128,.032)])
    def ventail(u,v,d=0):
        t=(u-.5)*3.25
        return (-.012-.008*v+(.113+.024*v-d)*sin(t),
                .003-(.125+.013*v-d)*cos(t)-(.034+.049*v)*(1-abs(2*u-1))**2,
                1.571+.139*v+(.035*v-.015)*abs(2*u-1)**1.45)
    # Une bague de huit panneaux pour chaque trou traversant.
    cache={}
    def ajours(s):
        def indice(u,v,d):
            cle=(round(u*s,6),round(v,6),d)
            if cle not in cache:
                cache[cle]=k.points([ventail(.5+s*u/16,v/5,d)])[0]
            return cache[cle]
        for j in range(5):
            for i in range(8):
                trous = j in (1,2,3) and i in (0,1,2,3) and i+j!=1
                for d in (0,.004):
                    a=[indice(i+u,j+v,d) for u,v in
                       [(1,.5),(1,1),(.5,1),(0,1),(0,.5),(0,0),(.5,0),(1,0)]]
                    if trous:
                        b=[indice(i+.5+.205*cos(t*pi/4),j+.5+.17*sin(t*pi/4),d)
                           for t in range(8)]
                        k.entre(fer,a,b)
                        if d:
                            k.entre(noir,b,b0,doux=False)
                        b0=b
                    else:
                        centre=indice(i+.5,j+.5,d)
                        for z in range(0,8,2):
                            k.face(fer,[centre,a[z],a[z+1],a[(z+2)%8]])
                    if d:
                        for p,limite in enumerate((i==7,j==4,False,j==0)):
                            if limite:
                                for z in (2*p-1,2*p):
                                    k.face(fer,[a[z],a[(z+1)%8],a0[(z+1)%8],a0[z]],False)
                    a0=a
    for s in (-1,1):
        ajours(s)
        rive(usure,(-.02+s*.136,.003,1.712),.012)
    k.fil(usure,[ventail(.5,i/16) for i in range(17)],.003)
    k.fil(usure,[ventail(i/32,1) for i in range(33)],.0032)
    def front(u,v,d):
        t=(u-.5)*3.25
        bord=V(ventail(u,1))+V((0,.007,.019*sin(pi*u)))
        base=V((-.02+.112*sin(t),-.109*cos(t),1.75))
        return bord.lerp(base,v)+V((0,0,-d))
    k.panneau(fer,front,32,4,.004)
    k.fil(usure,[front(i/32,0,0) for i in range(33)],.004)
    # Taille et ceinture.
    tole(cuir,[(.901,0,0,.22,.15),(.999,0,.005,.201,.134),(1.058,0,.012,.178,.12)])
    tole(fer,[(.97,0,0,.214,.159),(1.049,0,.008,.196,.152,.012)],40,True)
    for j in range(11):
        t=(j-5)*.28
        rive(usure,(.206*sin(t),.003-.156*cos(t)-.0055*max(0,1-abs(t)/1.16)**2,1.006),.006)
    k.fil(noir,[(-.032,-.167,.955),(-.032,-.17,.987),(.04,-.17,.987),(.04,-.169,.955),
                (-.032,-.167,.955)],.005)
    k.fil(usure,[(.016,-.173,.967),(-.032,-.171,.966)],.003)
    k.fil(cuir,[(-.032,-.17,.961),(-.032,-.134,.961)],.008)
    # Jupe et frange, remontées sous les tassettes.
    def jupe(t,v):
        a=.283-.105*v+(.012*sin(9*t+v)+.007*cos(16*t))*(1-v)
        return (a*sin(t),.013-.79*a*cos(t),.436+.565*v+(.014*cos(6*t)+.007*sin(10*t))*(1-v))
    tole_j = [[jupe(TAU*i/120,v/9) for i in range(120)] for v in range(10)]
    k.forme(maille,tole_j)
    k.fil(noir,tole_j[0]+tole_j[0][:1],.003)
    rng=Random(122)
    for x,y,z in tole_j[0]:
        k.fil(maille,[(x,y,z),(x*.985,y*.99,z-rng.uniform(.032,.061))],.0033,5)
    for s in (-1,1):
        # Tassettes arrondies et rosettes d'attache.
        def pan(u,v,d=0):
            t=.091+.132*(1-v)+1.45*u
            a=.263-.039*v-d
            return (s*a*sin(t),-.006-.785*a*cos(t),.696+.272*v+.071*(2*u-1)**6*(1-v))
        k.panneau(fer,pan,18,8,.006,usure)
        for u in (.08,.57,.89):
            rive(noir,pan(u,.936),.008)
        rive(usure,pan(.277,.545),.017)
        # Épaulière, brassard, cubitière et gantelet.
        x=.254*s
        y=-.023 if s==1 else .032
        yy=-.11 if s==1 else -.069
        k.fil(noir,[(x,.016,1.368),(s*.293,y,1.071),(s*.276,yy,.846)],.037,16)
        for j in range(3):
            z=1.128+j*.061
            c=s*(.291-j*.008)
            tole(fer,[(z,c,0,.076,.089),(z+.019,c,0,.072,.085),
                      (z+.10,c-s*.012,.014,.07,.08)],24,True)
        tole(fer,[(1.282,x,.019,.105,.129),(1.34,x,.018,.105,.127),
                  (1.412,x-.024*s,.018,.085,.103),(1.457,x-.039*s,.018,.036,.059)],28,True)
        def spaliere(u,v,d=0):
            t=2.4*u-1.04
            h=1.277+.159*v+.026*(2*u-1)**2
            a=.113*(1-.48*v**3)-d
            return (x+s*(a*sin(t)-.042*v),.015-1.27*a*cos(t),h)
        k.panneau(fer,spaliere,14,8,.004,usure)
        for j in range(3):
            rive(usure,spaliere(.07,.2+.29*j),.009)
        k.bosse(fer,(s*.294,y,1.078),.08,.087,.081,20)
        k.bosse(fer,(s*.315,y-.064,1.079),.076,.038,.065,20)
        k.fil(usure,[(s*.315+.073*cos(i*pi/15),y-.075,1.079+.061*sin(i*pi/15))
                     for i in range(31)],.003)
        rive(usure,(s*.315,y-.101,1.079))
        tole(fer,[(.835,s*.275,yy,.05,.055),(.961,s*.29,(y+yy)/2,.066,.078),
                  (1.057,s*.293,y,.068,.068)],24,True)
        tole(fer,[(.765,x,yy-.03,.057,.051),(.821,x+.018*s,yy-.013,.051,.052),
                  (.901,x+.022*s,yy+.013,.073,.071)],24,True)
        for j in range(4):
            c=x+s*(j-1.5)*.023
            z=.772+.006*abs(1-j)
            k.fil(cuir,[(c,yy-.049,z+.018),(c,yy-.09,z-.027),(c,yy-.077,z-.053)],.012)
            for i in range(3):
                k.bosse(fer,(c,yy-.091-.007*sin(i*1.5),z-i*.018),.012,.014,.015,8)
        k.fil(fer,[(x-s*.036,yy-.05,.821),(x-s*.059,yy-.075,.771),
                   (x-s*.044,yy-.094,.752)],.018)
        # La vue en contre-plongée masque la partie sous la maille.
        x=.113*s
        tole(noir,[(.087,x,0,.045,.053),(.497,x,0,.062,.073)])
        tole(fer,[(.102,x,-.012,.068,.088),(.165,x,-.004,.056,.068),
                  (.315,x,0,.077,.086,.016),(.407,x,0,.078,.085,.011)],24,True)
        tole(cuir,[(.024,x,-.045,.074,.135),(.062,x,-.044,.075,.134),
                   (.12,x,-.029,.058,.085)],24)
        for j in range(4):
            k.bosse(fer,(x,-.137+.035*j,.061+.014*j),.078,.064,.026+.006*j)
    tole(noir,[(0,0,-.015,.297,.231),(.024,0,-.015,.297,.231)],44,True)
    # Légers écarts des tôles hors des rouleaux de forge.
    for p in k.verts:
        p.y+=.0012*sin(66*p.z+13*p.x)*sin(44*p.x-12*p.y)
    return k.poser(coll,'Le garde de la volée',repere)


def dossier(coll,R,noir,usure):
    bois=mat('Dossier de chêne',(.026,.018,.011),(.14,.105,.071),6.4)
    gris=mat('Chêne grisé',(.041,.035,.025),(.184,.154,.116),9)
    k=Piece()
    def planche(m,poly,x0,x1):
        k.forme(m,[[(x,y-1.461,z) for y,z in poly] for x in (x0,x1)],False)
    h=1.697
    for j in range(14):
        z=j*h/14-.01
        planche(bois if j%4 else gris,[(-.481,z),(.481,z),(.481,z+.113),(-.481,z+.113)],-.825,-.77)
    for s in (-1,1):
        y=.486*s
        planche(gris,[(y-.029,-.01),(y+.029,-.01),(y+.029,h+.027),(y-.029,h+.027)],-.826,-.747)
        for j in (0,4,8,13):
            k.bosse(noir,(-.747,y-1.461,(j+.5)*h/14),.006,.01,.01,8)
    def arc(t):
        return h+.024+.149*(1-(t/.509)**2)
    xs=[.509*i/16 for i in range(-16,17)]
    planche(gris,[(x,arc(x)) for x in xs]+[(x,arc(x)+.048) for x in xs[::-1]],-.829,-.743)
    planche(bois,[(-.478,h-.01),(.478,h-.01),(.478,arc(.478)+.003)]
            +[(x,arc(x)+.003) for x in xs[-3:1:-1]]+[(-.478,arc(.478)+.003)],-.825,-.769)
    for y in (-1.943,-.979):
        k.bosse(usure,(-.743,y,h+.061),.008,.011,.011,10)
    return k.poser(coll,'Le dossier cintré',R,.0025)


def oriflamme(coll,R,noir,usure):
    k=Piece()
    a=V((-.243,.046,2.942))
    b=V((-.243,-1.068,3.106))
    t=(b-a).normalized()
    k.fil(noir,[a,b],.014,16)
    k.fil(noir,[(-.243,.044,2.664),a.lerp(b,.333)],.011)
    # Platine murale, bagues et pommeau.
    k.fil(noir,[(-.243,-.016,2.619),(-.243,-.016,2.988)],.032)
    for h in (2.649,2.968):
        k.fil(noir,[(-.243,.054,h),(-.243,-.052,h)],.021)
        k.bosse(usure,(-.243,-.052,h),.012,.01,.012)
    k.fil(usure,[b-t*.025,b+t*.001],.02)
    k.bosse(noir,b+t*.011,.027,.028,.028)
    rouge=mat('Drap garance',(.21,.008,.006),(.53,.023,.009),17,0,.72,.00028)
    or_=mat('Drap jaune',(.56,.255,.01),(.889,.556,.047),19,0,.68,.0003)
    pourtour=mat('Ourlet du drap',(.188,.034,.009),(.58,.24,.025),12)
    for m in (rouge,or_):
        bs=m.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Sheen Weight'].default_value=.21
        bs.inputs['Subsurface Weight'].default_value=.04
        bs.inputs['Subsurface Scale'].default_value=.0009
    def tissu(u,v,d=0):
        # Retenue au seul bord supérieur. Les deux pointes se vrillent séparément.
        ancrage=a.lerp(b,.368+.561*u)
        onde=sin(3.8*pi*u+2.1*v-.8*sin(5*v))
        q=.03+1.603*v+.248*abs(2*u-1)*v**9
        x=ancrage.x+(.032+.044*v)*onde*min(1,12*v)+.091*v*sin(5.6*v+1.73*u)+d
        y=ancrage.y+.075*v*sin(4*v-.9)+.15*v**3*(1-u)+.015*v*cos(5*pi*u+2*v)
        z=ancrage.z-q-.016*sin(pi*u)*sin(2*v)+.023*v*onde
        return V((x,y,z))
    # Maillage continu de part et d'autre des coutures.
    nr,nc=54,36
    lisiere=[]
    for d in (0,-.001):
        rows=[]
        for j in range(nr+1):
            row=k.points(tissu(i/nc,j/nr,d) for i in range(nc+1))
            if j:
                for i in range(nc):
                    k.face(or_ if 9<=i<27 else rouge,[rows[-1][i],rows[-1][i+1],row[i+1],row[i]])
            rows.append(row)
        lisiere.append(rows[0][:-1]+[row[-1] for row in rows[:-1]]
                       +rows[-1][:0:-1]+[row[0] for row in rows[:0:-1]])
    k.entre(pourtour,*lisiere,doux=False)
    for u in (0,.25,.75,1):
        k.fil(pourtour,[tissu(u,j/nr) for j in range(nr+1)],.0024 if u in (0,1) else .0014,6)
    for v in (0,1):
        k.fil(pourtour,[tissu(i/nc,v) for i in range(nc+1)],.0027)
    for i in range(9):
        u=i/8
        p=tissu(u,0)
        haut=a.lerp(b,.368+.561*u)
        pts=[p+V((-.003,0,-.005))]
        for j in range(13):
            theta=j*pi/12
            pts.append(haut+V((-.019*cos(theta),0,.019*sin(theta))))
        k.fil(or_ if .25<u<.75 else rouge,pts+[p+V((.003,0,-.005))],.0042)
    return k.poser(coll,'Oriflamme et potence',R)


def blason(coll,R):
    """Bas-relief en pierre selon la vue 123. Tracé manuel dans le cadre de la vue."""
    pierre=mat('Pierre blonde de l’écu',(.34,.259,.187),(.68,.579,.451),15)
    patine=mat('Relief patiné',(.161,.135,.099),(.527,.455,.343),11)
    granite=mat('Cadre de l’écu',(.079,.061,.052),(.301,.273,.241),17)
    k=Piece()
    e=.00083
    def pos(u,v,p):
        return (.05+(u-448)*e,-.051-p,5.868+(445-v)*e)
    def relief(m,poly,bas,haut,s=1):
        k.forme(m,[[pos(448+s*(u-448),v,p) for u,v in poly] for p in (bas,haut)],False)
    def dalle(m,u,v,x,y,p,q):
        relief(m,[(u,v),(x,v),(x,y),(u,y)],p,q)
    dalle(granite,96,142,800,756,-.086,.014)
    dalle(pierre,158,207,738,694,.012,.021)
    for u in (96,739):
        dalle(granite,u,204,u+61,697,.012,.039)
    for v in (142,696):
        dalle(granite,96,v,800,v+61,.012,.039)
    contour=[(626,284),(625,417),(615,477),(592,517),(552,554),(505,583),(448,604)]
    relief(pierre,contour+[(896-x,y)for x,y in contour[-2::-1]],.019,.044)
    for s in (-1,1):
        # Aigle bicéphale, becs, griffes et rémiges étagées sur le champ.
        relief(pierre,[(447,349),(474,351),(489,385),(534,371),(576,302),(597,296),
                   (595,380),(578,411),(530,446),(493,461),(465,485),(446,475)],.042,.057,s)
        relief(patine,[(447,361),(461,295),(481,282),(499,298),(515,300),(521,308),
               (494,307),(485,313),(516,317),(506,325),(484,328),(483,355),
               (498,386),(449,414)],.043,.067,s)
        k.bosse(pierre,pos(448+s*37,301,.065),.004,.006,.004)
        for j in range(5):
            u=600-19*j
            v=347+13*j
            w=520-9*j
            relief(pierre,[(u,v),(u-4,v+57-6*j),(u-20,w-19),(u-40,w),
                           (u-29,w-21),(u-24,v+11)],.043,.059+.002*j,s)
        for j in range(3):
            u=588-21*j
            v=329+19*j
            relief(pierre,[(u,v),(u-3,v+36),(u-27,v+57),(u-20,v+34)],.052,.069,s)
        relief(pierre,[(470,430),(494,429),(507,469),(520,516),(496,497),
               (498,515),(480,506),(455,526),(465,498),(451,504)],.042,.067,s)
        k.fil(pierre,[pos(448+s*x,z,.059) for x,z in [(42,483),(56,534),(50,540)]],.005)
        for j in (-1,0,1):
            k.fil(pierre,[pos(448+s*x,z,.055)for x,z in [(56,531),(56+12*j,538),(56+17*j,549)]],.005)
    relief(pierre,[(447,469),(481,553),(466,550),(448,589),(428,550),(410,553)],.043,.061)
    relief(patine,[(278,264),(562,514),(548,535),(278,291)],.042,.081)
    # Hermine et fleur de lys sous les deux flancs de l'écu.
    relief(pierre,[(230,559),(247,616),(267,655),(249,648),(243,661),(232,654),
           (218,662),(211,648),(192,655),(212,612)],.019,.042)
    for u in (205,229,253):
        k.bosse(pierre,pos(u,549 if u==229 else 568,.034),.011 if u==229 else .021,.015,.009)
    relief(pierre,[(649,524),(664,558),(649,617),(662,660),(647,652),(631,661),
           (642,617),(632,558)],.019,.041)
    for s in (-1,1):
        relief(pierre,[(648+s*x,v) for x,v in [(5,617),(12,580),(29,566),(48,564),
               (61,575),(52,593),(43,582),(28,584),(20,592),(11,617)]],.019,.04)
    dalle(pierre,631,610,663,622,.021,.045)
    return k.poser(coll,'Écu sculpté au-dessus de la logette',R,.0018)


def oiseaux(coll,R):
    """L'écu au droit de la porte est peint (126). Les petits motifs restent indicatifs."""
    or_=mat('Dorure ternie',(.128,.074,.033),(.475,.328,.143),23,.37)
    bleu=mat('Écu du portail',(.008,.018,.032),(.036,.076,.111),12)
    clair=mat('Étain blanc',(.305,.264,.198),(.656,.607,.496),21)
    gueules=mat('Rouge terni',(.055,.006,.009),(.263,.026,.023),31)
    k=Piece()
    def pos(u,v,p):
        return (2.073+u,-.014-p,2.272+v)
    def motif(m,contour,bas,haut,s=1):
        k.forme(m,[[pos(s*x,z,p) for x,z in contour] for p in (bas,haut)],False)
    def ecu(m,w,p,q):
        flanc=[(-.224,.241),(-.224,-.027),(-.216,-.092),(-.184,-.143),(-.139,-.18),
               (-.076,-.216),(0,-.247)]
        motif(m,[(x*w,z*w) for x,z in flanc+[(-x,z) for x,z in flanc[-2::-1]]],p,q)
    ecu(or_,1,-.047,.025)
    ecu(bleu,.926,.024,.032)
    # Bordure dorée et champ inférieur clair.
    bas=[(-.208,-.063),(-.197,-.089),(-.171,-.129),(-.125,-.166),(-.069,-.199),
         (0,-.229)]
    motif(clair,bas+[(-x,z) for x,z in bas[-2::-1]],.031,.035)
    motif(or_,[(-.208,.177),(-.208,.225),(.208,.225),(.208,.177)],.031,.035)
    # Paire d'oiseaux blancs et triangle à disques visibles dans la contre-plongée.
    for s in (-1,1):
        motif(clair,[(.014,-.054),(.093,.011),(.136,.053),(.157,.045),(.175,.021),
                     (.177,-.006),(.154,-.033),(.097,-.044),(.051,-.047)],.031,.044,s)
        k.fil(clair,[pos(s*x,z,.039) for x,z in [(.154,.016),(.145,.048),(.122,.089),
                    (.12,.123),(.131,.141),(.15,.144),(.164,.137)]],.012)
        k.bosse(clair,pos(.157*s,.137,.039),.018,.012,.014)
        k.bosse(bleu,pos(.158*s,.141,.051),.003,.003,.003)
        motif(or_,[(.168,.138),(.193,.122),(.172,.124)],.033,.047,s)
        for x in (.085,.124):
            k.fil(or_,[pos(s*x,-.035,.038),pos(s*(x+.011),-.071,.037)],.004)
    for i in range(4):
        for j in range(4-i):
            x=(j-.5*(3-i))*.046
            z=.135-i*.046
            k.bosse(or_,pos(x,z,.031),.019,.011,.021)
    for i in (-1,0,1):
        k.bosse(gueules,pos(.071*i,-.136,.035),.026,.008,.041)
    motif(gueules,[(-.095,-.143),(.095,-.143),(.081,-.175),(0,-.21),(-.079,-.175)],.034,.039)
    return k.poser(coll,'Écu peint du portail',R,.0014)


def construire(a):
    p=V((89.4352,19.8491,28.229))
    q=V((90.7315,25.3381,28.229))
    X=(q-p).normalized()
    R=Matrix((X,(-X.y,X.x,0),(0,0,1))).transposed().to_4x4()
    R.translation=(q+p)*.5
    # Élimine les anciens décors groupés dans le même maillage que la porte.
    o=a.local('V60 • Logis • Fer et polychromie')
    bm=bmesh.new()
    bm.from_mesh(o.data)
    inv=R.inverted() @ o.matrix_world
    def ancienne_zone(v):
        x,y,z=inv@v.co
        if -.31<x<-.18 and -1.14<y<.09 and .94<z<3.3:
            return 'étoffe'
        if x<-.71:
            return 'dossier'
        if x>1.78 and z>1.94 or z>5.5:
            return 'écu'
        return 'porte'
    groupes={nom:[v for v in bm.verts if ancienne_zone(v)==nom]
             for nom in ('étoffe','dossier','écu','porte')}
    tailles={nom:len(g) for nom,g in groupes.items()}
    assert tailles['étoffe']==784 and tailles['dossier']==128 and tailles['écu']==184,tailles
    assert tailles['porte']==9*(8+24)+2*24+21*24,tailles
    bmesh.ops.delete(bm,geom=groupes['étoffe']+groupes['dossier']+groupes['écu'],context='VERTS')
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    a.retirer('V60 • Logis • L’armure du palier')
    fer=mat('Tôle brunie',(.033,.019,.018),(.126,.049,.033),33,.67,.575,.0011)
    noir=mat('Ferrure noircie',(.013,.011,.012),(.048,.039,.035),19,.58,.61)
    usure=mat('Arête frottée',(.049,.028,.021),(.165,.114,.077),26,.75,.46)
    T=R @ Matrix.Translation((-.469,-1.586,-.01)) @ Matrix.Rotation(pi/2,4,'Z')
    return dict(sources=['village-grande-rue_122.jpg','village-grande-rue_123.jpg',
                         'village-grande-rue_126.jpg'],
                interprete='Volumes, échelle et parties hors champ, dont les jambes. Petits motifs peints simplifiés.',
                sommets_v60=tailles,
                garde=garde(a.coll,T,fer,noir,usure),
                dossier=dossier(a.coll,R,noir,usure),
                oriflamme=oriflamme(a.coll,R,noir,usure),
                ecu=blason(a.coll,R),
                portail=oiseaux(a.coll,R))
