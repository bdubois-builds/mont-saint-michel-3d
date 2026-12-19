"""Maison 041, cellier de la cour en contrebas.

Accès repris de la V60. L’origine du repère est le milieu de l'appui en pierre,
côté cour. Le pan couvre le pignon dans le modèle. Son fruit dicte l'inclinaison
du lambris. Le travail des pommes, les outils et la pièce sont une évocation
domestique, sans attribution historique au bâtiment.
"""
import math
from math import pi, tau, sin, cos, sqrt
import bpy
import bmesh
from mathutils import Vector as V, Matrix
import cours

X,Y,Z=cours.X,cours.Y,cours.Z
D=V((.622696,-.782464,0)).normalized()
U=Z.cross(D)
O=V((76.4281,-73.3616,13.541+.012*(1.014-.043)+.055))+3.245*D
M=Matrix((D,U,Z)).transposed().to_4x4()
M.translation=O
def repere(x,y,z):
    return tuple(O+x*D+y*U+z*Z)

def matiere(k,c,brut=.72,metal=0,echelle=(1,1,1),taille=11,relief=.002,feu=0):
    m=bpy.data.materials.new('V61 • Office • '+k)
    m.diffuse_color=(*c,1)
    m.use_nodes=True
    t=m.node_tree
    def nd(n,x,y):
        noeud=t.nodes.new('ShaderNode'+n);noeud.location=(x,y)
        return noeud
    p=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Roughness'].default_value=brut
    p.inputs['Metallic'].default_value=metal
    if feu:
        p.inputs['Emission Color'].default_value=(*c,1)
        p.inputs['Emission Strength'].default_value=feu
    coord=nd('TexCoord',-1280,40)
    multi=nd('VectorMath',-1040,40)
    multi.operation='MULTIPLY'
    multi.inputs[1].default_value=echelle
    t.links.new(coord.outputs['Object'],multi.inputs[0])
    n=nd('TexNoise',-808,60)
    t.links.new(multi.outputs['Vector'],n.inputs['Vector'])
    n.inputs['Scale'].default_value=taille
    n.inputs['Roughness'].default_value=.62
    n.inputs['Detail'].default_value=5.
    n.inputs['Distortion'].default_value=.18
    ram=nd('ValToRGB',-560,140)
    for e,v,a in zip(ram.color_ramp.elements,(.264,.75),(.46,1.69)):
        e.position=v
        e.color=(*[f*a for f in c],1)
    t.links.new(n.outputs[0],ram.inputs[0])
    t.links.new(ram.outputs[0],p.inputs['Base Color'])
    b=nd('Bump',-466,-134)
    b.inputs['Strength'].default_value=.33
    b.inputs['Distance'].default_value=relief
    t.links.new(n.outputs[0],b.inputs['Height'])
    t.links.new(b.outputs[0],p.inputs['Normal'])
    return m

def palette():
    q={}
    for k,c in {'Chaux':(.365,.319,.259),'Sable':(.286,.226,.158),
                'Mortier':(.151,.137,.116),'Gris':(.252,.222,.197),
                'Roux':(.329,.238,.177),'Cendre':(.186,.168,.148),
                'Silex':(.129,.121,.117),'Gneiss':(.223,.199,.165),
                'Argile':(.232,.082,.038),'Suie':(.027,.015,.012)}.items():
        q[k]=matiere(k,c,taille=8.2,relief=.0051)
    for ax,v in [('X',(.68,11,11)),('Y',(11,.68,11)),('Z',(11,11,.68))]:
        for i,c in enumerate([(.124,.064,.031),(.198,.102,.044),(.243,.139,.071),(.093,.041,.019)]):
            k=ax+str(i);q[k]=matiere(k,c,.561,0,v,4.66,.00155)
    for k,c in {'Cuivre':(.511,.21,.079),'Fer':(.065,.054,.046),'Laiton':(.535,.292,.089),
                'Étain':(.174,.164,.15)}.items():
        q[k]=matiere(k,c,.368,.71,taille=20,relief=.00077)
    for k,c in {'Bouteille':(.023,.069,.037),'Miel':(.368,.162,.044),
                'Glaçure':(.053,.108,.104),'Crème':(.623,.497,.338),
                'Pépin':(.457,.056,.012),'Reinette':(.359,.392,.079),
                'Rougie':(.599,.172,.024),'Rouge':(.272,.012,.008)}.items():
        q[k]=matiere(k,c,.309 if k not in POMMES else .44,taille=24,relief=.00051)
    for k,c in {'Osier':(.341,.173,.065),'Bourdaine':(.269,.132,.044),
                'Chanvre':(.49,.335,.167),'Lin':(.526,.419,.267),'Sauge':(.077,.119,.038),
                'Laurier':(.132,.171,.046),'Saule':(.107,.081,.039)}.items():
        q[k]=matiere(k,c,.73,taille=73,relief=.00048)
    q['Feu']=matiere('Feu',(.94,.416,.093),feu=6)
    return q

POMMES=('Pépin','Reinette','Rougie','Rouge')
PIERRE=('Gris','Gris','Cendre','Gneiss','Roux','Gneiss','Sable')

class Partie(cours.Lot):
    def __init__(self,c,mats,nom,seed):
        super().__init__(c,mats,nom,seed)
        self.nom='V61 • Cellier • '+nom

    def publier(self):
        o=self.former()
        o.matrix_world=M
        del o['V60_origine']
        o['V61']='Cellier proposé sous le rampant de la maison 041'
        return len(o.data.polygons)

    def planche(self,p,b,h,mat,chanfrein=0):
        self.bloc(V(p),X,Y,b[0],b[1],h,mat,chanfrein)

    def madrier(self,p,q,largeur,ep,mat,normal=Z):
        p,q=V(p),V(q)
        a=(q-p).normalized()
        b=normal.cross(a).normalized()
        d=a.cross(b)
        self.section([[u+b*largeur*x*.5+d*ep*y*.5 for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))] for u in (p,q)],mat)

    def anneau(self,p,R,r,mat,A=X,B=Y,n=32,a=0,b=tau):
        pts=[p+R*(A*cos(a+(b-a)*i/n)+B*sin(a+(b-a)*i/n)) for i in range(n+1)]
        for i in range(n):
            self.tige(pts[i],pts[i+1],r,mat,n=8)

    def tour(self,p,profil,mat,n=24):
        self.section([[p+h*Z+r*(cos(tau*i/n)*X+sin(tau*i/n)*Y)for i in range(n)] for h,r in profil],mat,True)


def douelles(g,p,r,l,axe=Y):
    """Tonneau cintré, quatre cercles de feuillard et deux fonds en planches."""
    if axe==Y:
        A,B=X,-Z;bois='Y'
    else:
        A,B=X,Y;bois='Z'
    def rayon(a):return cos(a)*A+sin(a)*B
    def place(a,t,R):
        return p+rayon(a)*(R-.131*t*t)*r+axe*l*t*.5
    n=28
    for i in range(n):
        a,b=tau*i/n+.0017,tau*(i+1)/n-.0017
        s=g.choix((0,1,1,2))
        g.section([[place(c,t,m) for c,m in ((a,1),(b,1),(b,.96),(a,.96))]
                   for t in (-1.,-.98,-.73,-.51,-.29,-.04,.27,.54,.79,.99,1)],bois+str(s))
    for h in (-.907,-.439,.439,.907):
        # Un cerclage ouvert laisse voir le bois du fond, sans disque de fer.
        profil=((-.045,.997),(-.045,1.008),(-.036,1.013),(.036,1.013),(.045,1.008),(.045,.997))
        for i in range(56):
            anneau=[[place(tau*j/56,h+t,r1)for t,r1 in profil]for j in (i,i+1)]
            for k in range(len(profil)-1):
                g.face([anneau[0][k],anneau[1][k],anneau[1][k+1],anneau[0][k+1]],'Fer')
        for j in range(5):
            a=tau*j/5+.21
            u=place(a,h,1.009)
            g.tige(u,u+rayon(a)*r*.012,.012*r,'Étain',n=8)
    for sig in (-1,1):
        v=p+axe*(l*.454*sig)
        g.tige(v-.01*axe,v+.01*axe,r*.844,'X0',n=54)
        for i in range(9):
            h0,h1=(i/9-.5)*1.658+.002,((i+1)/9-.5)*1.658-.002
            W=lambda h:r*sqrt(.84**2-h*h)
            g.section([[v+axe*sig*d+w*W(h)*A+r*h*B for h,w in ((h0,-1),(h0,1),(h1,1),(h1,-1))][::sig]
                       for d in (.007,.012)],'X'+str(g.choix((0,1,1,2))))
        g.anneau(v+.013*sig*axe,r*.802,.009*r,'Y0',A,B,54)
    return p-axe*(l*.454+.012)

def tireuse(g):
    # Deux patins entaillés portent le fût. Une écuelle recueille la goutte du robinet.
    p=V((.437,3.544,1.017))
    for x in (-.291,.291):
        g.planche(p+V((x,0,-.866)),(.129,1.14),.311,'Z0',.007)
        g.planche(p+V((x,0,-.623)),(.165,1.19),.221,'Y0',.006)
        for j in (-1,1):
            g.tige(p+V((x,j*.561,-.61)),p+V((x,j*.604,-.61)),.022,'Fer',n=10)
    for y in (-.402,.402):
        g.planche(p+V((0,y,-.71)),(.917,.088),.16,'X2',.004)
        for s in (-1,1):
            g.madrier((p.x+s*.237,p.y+y,.471),(p.x+s*.475,p.y+y,.603),.119,.104,'X1')
    v=douelles(g,p,.565,1.105)
    g.tige(p+.543*Z,p+.588*Z,.041,'Z3',n=20)
    # Robinet à boisseau et clef plate.
    q=v-.298*Z
    for h,k,s in [(0,.067,'Y0'),(.021,.054,'Fer'),(.03,.041,'Laiton')]:
        g.tige(q-h*Y,q-(h+.023)*Y,k,s,n=24)
    g.tige(q-.047*Y,q-.175*Y,.0235,'Laiton',n=22)
    g.tige(q-.135*Y-.039*Z,q-.135*Y+.047*Z,.034,'Laiton',.028,22)
    g.tige(q-.135*Y+.038*Z,q-.135*Y+.097*Z,.0095,'Laiton',n=14)
    g.planche(q-.135*Y+.093*Z,(.078,.012),.029,'Laiton',.005)
    g.tige(q-.175*Y,q-.20*Y-.047*Z,.0235,'Laiton',.019,18)
    g.tige(q-.20*Y-.04*Z,q-.20*Y-.08*Z,.019,'Laiton',.021,18)
    g.tige(q-.20*Y-.08*Z,q-.20*Y-.082*Z,.015,'Suie',n=22)
    # Couronne en laiton autour de la marque de tonnellerie.
    g.anneau(v-.009*Y+.136*Z,.116,.0055,'Y0',X,Z,38)
    g.anneau(v-.009*Y+.136*Z,.102,.0027,'Y0',X,Z,38)
    for j in (0,1,2):
        a=tau*j/3
        u=cos(a)*X+sin(a)*Z
        g.tige(v-.011*Y+.136*Z,v-.011*Y+.136*Z+u*.062,.01,'Y0',.003,n=6)
    # Second fût debout, à l'abri de la pente du toit.
    douelles(g,V((1.591,3.689,.508)),.436,1.016,Z)

def pichet(g,p,h,mat='Glaçure',anse=True):
    # Cruche renflée posée sur son pied, panse vernissée, bec et ourlet.
    profil=[(0,.217),(.024,.225),(.069,.221),(.14,.274),(.28,.317),(.42,.328),
            (.55,.315),(.65,.285),(.748,.219),(.815,.154),(.84,.131),(.93,.13),
            (.96,.144),(.973,.155),(.997,.146),(1,.128),(.984,.114),(.942,.114),(.866,.111)]
    g.tour(p,[(z*h,r*h) for z,r in profil],mat,36)
    g.tige(p+.867*h*Z,p+.869*h*Z,.11*h,'Suie',n=30)
    for h0,r in [(.127,.264),(.756,.213),(.813,.156)]:
        g.anneau(p+Z*h*h0,h*r,.006*h,'Crème' if mat!='Crème' else 'Glaçure')
    if anse:
        d=X*cos(.643)+Y*sin(.643)
        # Grande anse en terre avec raccords aplatis.
        courbe=[(.119,.9),(.215,.934),(.305,.912),(.363,.864),(.397,.786),
                (.399,.715),(.377,.652),(.326,.597),(.298,.582)]
        for i in range(1,len(courbe)):
            A=lambda k:p+h*(d*courbe[k][0]+Z*courbe[k][1])
            v=(A(i)-A(i-1)).normalized()
            g.tige(A(i-1)-v*.006*h,A(i)+v*.006*h,.031*h,mat,n=12)

def bol(g,p,r,m):
    g.tour(p,[(h*r,v*r)for h,v in ((0,.48),(.095,.47),(.127,.60),(.20,.722),(.325,.852),
                (.481,.954),(.579,1),(.607,.976),(.617,.926),(.485,.898),(.349,.829),(.235,.699),(.173,.535))],m,28)
    g.anneau(p+.585*r*Z,.971*r,.016*r,'Glaçure' if m!='Glaçure' else 'Crème')
    g.anneau(p+.534*r*Z,.985*r,.009*r,'Glaçure' if m!='Glaçure' else 'Crème')

def bouteille(g,p,h):
    g.tour(p,[(v*h,r*h)for v,r in ((0,.128),(.041,.139),(.635,.139),(.68,.135),
                (.723,.116),(.767,.071),(.786,.051),(.932,.045),(.946,.057),(.995,.056),(1,.041))],
           'Bouteille')
    g.tige(p+.994*h*Z,p+1.026*h*Z,.039*h,'Chanvre',n=16)

def pomme(g,p,r):
    c=g.choix(POMMES)
    n=13;a=g.u(0,tau)
    rows=[]
    for h,R in ((-.823,.064),(-.877,.437),(-.679,.736),(-.26,.947),(.188,1),
                (.56,.946),(.796,.793),(.891,.446),(.826,.244),(.645,.054)):
        ring=[]
        for i in range(n):
            t=tau*i/n+a;u=cos(5*t+a)
            ring.append(p+r*(Z*(h+.026*u*h*h)+R*(cos(t)*X+sin(t)*Y)*(1+.036*u)))
        rows.append(ring)
    g.section(rows,c,True)
    haut=p+Z*r*.694
    g.tige(haut,haut+Z*r*.45+X*r*.065,.048*r,'Saule',n=6)
    if g.u(0,1)>.62:
        cours.feuille(g,haut+Z*r*.258,r*(cos(a)*X+sin(a)*Y)*.968+Z*r*.149,'Sauge',.208)

def panier(g,p,r,anse=True):
    # Les montants de l'osier passent alternativement devant et derrière la trame.
    N=26
    def U(i):return cos(tau*i/N)*X+sin(tau*i/N)*Y
    def F(h):return r*(.728+.35*h+.044*sin(pi*h))
    g.tige(p,p+.053*r*Z,.74*r,'Osier',n=30)
    for i in range(N):
        g.tige(p+.715*r*U(i),p+F(.635)*U(i)+.625*r*Z,.024*r,'Bourdaine',n=6)
    for j in range(10):
        h=.059*(j+1)
        pts=[p+Z*h*r+U(i/2)*(F(h)+r*.029*cos(pi*(i/2+j)))for i in range(N*2+1)]
        for i in range(len(pts)-1):g.tige(pts[i],pts[i+1],.028*r,'Osier' if j%3 else 'Bourdaine',n=5)
    g.anneau(p+.622*r*Z,F(.62),.046*r,'Bourdaine',n=40)
    if anse:
        d=X*.557+Y*.83
        for s in (-1,1):g.anneau(p+Z*r*.626+s*d.cross(Z)*r*.018,F(.62),r*.032,'Osier',d,Z,27,0,pi)
    fruit=.197*r
    for e,h,total in ((.631,.358,10),(.397,.581,6),(.746,.718,11),(.252,.9,4)):
        for i in range(total):
            a=(i/total+h)*tau
            pomme(g,p+r*(e*cos(a)*X+e*sin(a)*Y+h*Z),fruit*g.u(.88,1.12))
    pomme(g,p+r*1.088*Z,.181*r)


GAUCHE=-.482
DROITE=2.363
FOND=4.326
PAROI=.268
def sous_face(x):
    return 3.164-.812*x

def deposer(a):
    # Le panneau, le guichet et les pentures sont des îlots du même maillage
    # que le palier. On déplace ensemble leurs seuls sommets, dans l'embrasure.
    old='V60 • Cour en contrebas • deux niveaux et onze marches'
    ob=a.local(old)
    rel=M.inverted()@ob.matrix_world
    inv=rel.inverted()
    ma=ob.data
    rangs={j for j,m in enumerate(ob.material_slots)
           if m.material and m.material.name.split(' • ')[-1].split('.')[0] in ('Suie','Fer','Zinc','Vert wagon')}
    ile={i for f in ma.polygons if f.material_index in rangs for i in f.vertices}
    n=0
    for i in ile:
        v=ma.vertices[i];x,y,z=rel@v.co
        if -.448<x<.431 and -.151<y<.021 and -.015<z<2.048:
            v.co=inv@V((-.401-(y+.04),PAROI+.051+(x+.394),z+.008))
            n+=1
    ma.update()
    assert n>120,'Le battant vert est introuvable'
    # Porte et soupirail traversent le même pan. Le rampant de couverture,
    # les rives voisines et le reste de la paroi extérieure sont conservés.
    a.decoupes('041   Maison',[(repere(0,0,1.019),D,U,(.816,.18,2.056)),
                               (repere(0,0,2.444),D,U,(.617,.17,.405))])
    a.couper('Versants et grève du Mont',repere(.934,2.341,2.246),D,U,(2.938,4.078,4.828))
    retraits={}
    for nom in a.anciens:
        if not nom.startswith(('Estran • Jardins','Estran • Prairies','Broussailles',
                                 'Graminées','Fougères','Lierre','Bas-côtés • brins')):
            continue
        o=a.obj(nom)
        if not o or o.type!='MESH' or o.data.polygons or o.data.edges:continue
        mat=M.inverted()@o.matrix_world
        def dedans(q):
            x,y,z=mat@q
            return -.547<x<2.429 and .02<y<4.401 and -.312<z<4.744
        if not any(dedans(v.co) for v in o.data.vertices):continue
        mesh=a.local(nom).data
        bm=bmesh.new();bm.from_mesh(mesh)
        points=[v for v in bm.verts if dedans(v.co)]
        retraits[nom]=len(points)
        bmesh.ops.delete(bm,geom=points,context='VERTS')
        bm.to_mesh(mesh);bm.free();mesh.update()
    return n,retraits

def envelope(g):
    # Sol de tommettes à joints très fins, aux cotes du seuil réutilisé.
    g.planche((.945,2.286,-.108),(2.907,4.294),.15,'Mortier')
    g.planche((0,.147,-.053),(.821,.263),.105,'Gneiss',.003)
    for j in range(24):
        pas=(FOND-PAROI+.02)/24
        y=PAROI+pas*(j+.5)
        x=GAUCHE-.012
        while x<DROITE-.01:
            w=min(.189 if j%2==0 or x>GAUCHE else .109, DROITE+.01-x)
            if w<.014:break
            g.planche((x+w*.5,y,-.021+g.u(-.001,.001)),(w-.0034,pas-.0034),.042,
                      g.choix(('Argile','Argile','Argile','Argile','Roux')), .003)
            x+=w
    # Un remplissage complet scelle le pignon côté cour. Les dalles de
    # granit des jambages se prolongent dans l'épaisseur de la maçonnerie.
    def pane(x0,x1,y0,y1,z0,z1,nom):
        ztop=lambda x:min(sous_face(x)+.043,z1)
        g.section([[V((x,y,z)) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))]
                     for z in [z0]]+
                  [[V((x,y,ztop(x)))for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))]],nom)
    pane(GAUCHE-.037,-.393,.0005,PAROI,-.06,4,'Chaux')
    pane(.393,DROITE+.019,.0005,PAROI,-.06,4,'Chaux')
    pane(-.394,.394,.0005,PAROI,2.034,2.26,'Chaux')
    pane(-.394,-.295,.0005,PAROI,2.24,2.641,'Chaux')
    pane(.295,.394,.0005,PAROI,2.24,2.641,'Chaux')
    pane(-.394,.394,.0005,PAROI,2.628,4,'Chaux')
    for s in (-1,1):
        for i in range(8):
            g.planche((.43*s,.134,.12675+i*.255),(.085,.266),.25,g.choix(PIERRE),.005)
        g.planche((s*.40,.276,1.031),(.066,.051),2.068,'Z0',.004)
        g.planche((s*.316,-.022,2.447),(.07,.062),.429,'Gris',.004)
    for h in (2.227,2.669):
        g.planche((0,-.026,h),(.778,.071),.074,'Gris',.005)
    for h in (2.284,2.609):
        g.planche((0,.061,h),(.592,.092),.059,'X3',.003)
    for x in (-.27,.27):
        g.planche((x,.061,2.447),(.05,.092),.31,'Z3',.004)
    for i in range(5):
        x=(i-2)*.103
        g.tige(V((x,.009,2.252)),V((x,.009,2.632)),.009,'Fer',n=10)
    g.planche((0,.009,2.439),(.572,.017),.021,'Fer')
    g.planche((0,.276,2.079),(.891,.086),.096,'X0',.004)
    for h in (.298,1.745):
        g.planche((-.403,.288,h),(.094,.068),.16,'Fer',.006)
    # La partie basse des murs conserve sa pierre apparente.
    for s,x in [(-1,GAUCHE),(1,DROITE)]:
        g.planche((x+s*.027,(FOND+PAROI)*.5,sous_face(x)*.5),(.061,FOND-PAROI+.021),sous_face(x)+.1,'Mortier')
        z=0
        while z<sous_face(x)+.004:
            y=PAROI
            h=min(sous_face(x)+.035-z,g.u(.114,.267))
            while y<FOND-.01:
                pas=min(FOND-y+.005,g.u(.233,.559))
                if FOND-y-pas<.1:pas=FOND-y+.004
                if pas<.018:break
                g.planche((x-s*.009,y+pas*.5,z+h*.5),(g.u(.041,.071),pas-.008),h-.007,g.choix(PIERRE),min(.008,h*.16))
                y+=pas
            z+=h
    pane(GAUCHE,DROITE,FOND,FOND+.081,-.061,4,'Chaux')
    for j in range(6):
        x=GAUCHE
        while x<DROITE-.003:
            l=min(g.u(.29,.55),DROITE-x)
            if DROITE-x-l<.09:l=DROITE-x
            g.planche((x+.5*l,FOND-.012,.095+.19*j),(l-.006,.052),.184,g.choix(PIERRE),.006)
            x+=l
    g.planche((.923,FOND-.049,1.157),(2.822,.078),.098,'X0',.006)
    for x in (-.171,.814,1.796):
        hl=sous_face(x)-1.22
        g.planche((x,FOND-.023,1.202+hl*.5),(.109,.073),hl+.075,'Z1',.004)
    # Rampant sous le toit à 39 degrés. Bois de plafond et soutènement.
    def pente(x,y=0,dz=0):return (x,y,sous_face(x)+dz)
    g.madrier(pente(GAUCHE-.05,2.212,.065),pente(DROITE+.061,2.212,.065),4.455,.054,'Suie')
    pas=(DROITE-GAUCHE+.041)/19
    for j in range(19):
        x=GAUCHE-.022+(j+.5)*pas
        g.madrier((x,.088,sous_face(x)),(x,FOND+.087,sous_face(x)),pas*1.288-.002,.038,
                  'Y'+str(g.choix((0,1,2))),V((.812,0,1)))
    for y in (.31,1.22,2.166,3.211,4.183):
        g.madrier(pente(GAUCHE-.017,y,-.115),pente(DROITE+.011,y,-.115),.141,.168,'X0')
    for x in (GAUCHE+.118,1.219,DROITE-.134):
        g.planche((x,2.305,sous_face(x)-.323),(.15,4.135),.219,'Y3',.006)

def mobilier(g):
    # Table de tri contre le mur bas. Paniers de pommes et petit outillage.
    for x in (1.429,2.072):
        for y in (.728,2.443):
            g.planche((x,y,.395),(.101,.101),.794,'Z1',.005)
        g.planche((x,1.589,.199),(.064,1.767),.068,'Y0',.004)
        g.planche((x,1.589,.717),(.069,1.778),.134,'Y0',.004)
        for y in (.728,2.443):
            g.tige(V((x-.061,y,.71)),V((x+.061,y,.71)),.012,'Fer',n=10)
    for i in range(8):
        g.planche((1.75,.739+i*.242,.276),(.703,.221),.051,'X1',.003)
    for i in range(5):
        g.planche((1.37+i*.184,1.585,.832),(.181,2.03),.081,'Y'+str(g.choix((0,1,2))),.005)
    support=.8725
    panier(g,V((1.663,1.558,support)),.233)
    bol(g,V((1.616,2.223,support)),.166,'Crème')
    for x,y in ((1.48,1.197),(1.561,1.146),(1.711,1.107),(1.583,1.924),(1.703,1.963)):
        r=g.u(.034,.051)
        pomme(g,V((x,y,support+r*.853)),r)
    g.planche((1.631,.903,.892),(.399,.275),.039,'X2',.009)
    g.planche((1.586,.921,.916),(.191,.029),.009,'Étain',.003)
    g.planche((1.742,.918,.918),(.147,.036),.018,'Y0',.004)
    pichet(g,V((1.99,2.358,support)),.316,'Miel')
    pichet(g,V((1.976,2.039,support)),.205,'Crème',False)
    for i in range(5):
        bouteille(g,V((1.754,.846+.174*i,.303)),g.u(.278,.372))
    for j in range(3):
        for k in range(3):
            bol(g,V((1.654,1.772+j*.243,.302+k*.039)),.114,'Crème' if k%2 else 'Miel')
    # Bol sous la cannelle de la barrique.
    bol(g,V((.437,2.822,0)),.185,'Glaçure')
    # Étagères et crochets sur le mur de refend.
    for y in (1.466,2.457,3.402):
        g.planche((-.409,y,1.379),(.073,.069),1.593,'Z3',.003)
    for h in (.797,1.254,1.781):
        g.planche((-.296,2.418,h-.021),(.288,2.358),.042,'Y1',.003)
        for y in (1.466,2.457,3.402):
            g.madrier((-.426,y,h-.262),(-.184,y,h-.042),.045,.046,'X0')
        if h==1.254:
            for j in range(7):
                bouteille(g,V((-.299,1.37+j*.129,h)),.277+.026*(j%3))
            for j in range(4):
                pichet(g,V((-.287,2.547+j*.26,h)),g.u(.222,.342),'Glaçure' if j%2 else 'Crème')
        elif h==.797:
            for j in range(6):
                bol(g,V((-.297,1.458,h+.041*j)),.124,'Crème' if j%2 else 'Glaçure')
            for j in range(5):
                pichet(g,V((-.284,1.873+j*.387,h)),g.u(.248,.349),'Miel' if j%2 else 'Crème')
        else:
            for j in range(4):
                pichet(g,V((-.294,1.501+j*.336,h)),g.u(.281,.39),'Crème' if j%2 else 'Glaçure')
            for y in (2.749,3.057,3.348):
                for j in range(4):
                    bol(g,V((-.297,y,h+.039*j)),.109,'Argile')
    pichet(g,V((1.622,3.772,.981)),.385,'Glaçure')
    bouteille(g,V((1.438,3.606,.981)),.299)
    # Poignée de seau rabattue, anses et spatules de buis.
    P=V((1.715,2.844,.003))
    g.tour(P,[(0,.146),(.271,.17),(.286,.174),(.286,.157),(.051,.141)],'Z1')
    for i in (.058,.241):
        g.anneau(P+i*Z,.15+.086*i,.012,'Fer')
    g.anneau(P+.242*Z,.175,.005,'Fer',Y,X*.87+Z*.493,27,0,pi)
    for j in range(4):
        q=P+Z*.079+X*(j-1.5)*.044
        v=V((.22*(j-1.5),.24*sin(j*3.9),1))
        g.tige(q,q+v*.374,.013,'Z2',n=8)
        g.tige(q+v*.357,q+v*.456,.014,'Z2',.024,10)


def lampe(g):
    """Suspension de cuivre ajourée sur la troisième ferme."""
    P=V((.635,2.166,2.052))
    g.tour(P,[(0,.048),(.009,.093),(.017,.103),(.023,.103),(.032,.083)],'Cuivre')
    g.tour(P,[(.221,.099),(.231,.104),(.237,.096),(.287,.044),(.299,.042),(.319,.027)],'Cuivre')
    for i in range(5):
        v=.09*(X*cos(i*tau/5)+Y*sin(i*tau/5))
        g.tige(P+v+Z*.012,P+v+Z*.232,.004,'Fer')
    for z in (.034,.129,.212):g.anneau(P+Z*z,.091,.003,'Laiton',n=21)
    g.tour(P,[(.029,.027),(.047,.024),(.062,.014)],'Laiton')
    g.tour(P,[(.061,.013),(.071,.023),(.093,.031),(.113,.034),(.14,.028),(.174,.006)],'Feu')
    g.anneau(P+Z*.335,.025,.005,'Fer',X,Z,16)
    g.tige(P+Z*.345,P+Z*.411,.006,'Fer')

def lumieres(a):
    def source(nom,p,q,power,c,taille):
        l=bpy.data.lights.new('V61 • Office • '+nom,'AREA' if q else 'POINT')
        l.energy=power
        l.color=c
        ob=bpy.data.objects.new(l.name,l)
        ob.location=repere(*p)
        if q:
            l.shape='DISK'
            l.size=taille
            ob.rotation_euler=(V(repere(*q))-ob.location).to_track_quat('-Z','Y').to_euler()
        else:l.shadow_soft_size=taille
        a.coll.objects.link(ob)
    source('Jour de la cour',(0,.223,1.59),(.927,2.89,1.22),33,(.838,.894,1),.64)
    source('Retour de chaux',(-.25,1.14,2.15),(1.33,2.91,.97),61,(1,.764,.528),.88)
    source('Retour du fond',(.28,3.69,2.21),(.62,1,1),31,(1,.811,.623),.81)
    source('Suspension',(.635,2.128,2.182),None,42,(1,.568,.28),.081)

def construire(a):
    n,retraits=deposer(a)
    mats=palette()
    compte={}
    for seed,(nom,dessiner) in enumerate([
        ('Murs et charpente',envelope),('Tonneaux et tireuse',tireuse),
        ('Tri des pommes et vaisselle',mobilier),('Suspension en cuivre',lampe),('Linge et laurier',patere)]):
        g=Partie(a.coll,mats,nom,61041+seed)
        dessiner(g)
        compte[nom]=g.publier()
    lumieres(a)
    r=next(t for t in a.parcours if t['id']=='CO3')
    r['largeur']=.60
    def sol(y):
        if y<=-3.64:return 11.581-.009*(-y-1.014)-O.z
        if y<=-.908:return 11.581-.009*(3.64-1.014)+(1.96+.009*(3.64-1.014))*(y+3.64)/2.732-O.z
        return 13.541+.012*(1.014+y)-O.z if y<-.1 else 0
    r['points']=[list(repere(x,y,sol(y))) for x,y in [
        (-.555,-3.874),(-.555,-3.64),(-.555,-1.84),(-.414,-1.365),(-.27,-1.014),(-.18,-.78),
        (-.145,-.57),(-.105,-.36),(-.052,-.185),(-.020,-.072),(0,0),(.02,.17),(.046,.42),(.085,.68),
        (.16,1.01),(.28,1.35),(.46,1.71),(.533,2.09),(.539,2.326)]]
    a.vue('OF1','La cour et le soupirail',repere(.029,-.402,1.428),repere(.443,2.472,1.097),19.5,.21,0,'nacre')
    a.vue('OF2','Le cellier à cidre',repere(.221,.632,1.365),repere(.891,2.736,1.14),16.2,-.11,0,'nacre')
    a.vue('OF3','Les pommes et la porte sur cour',repere(.96,2.513,1.309),repere(.697,.192,1.194),17.4,-.08,0,'nacre')
    return dict(seuil=repere(0,0,0),contour=[repere(x,y,0) for x,y in
        ((GAUCHE,PAROI),(DROITE,PAROI),(DROITE,FOND),(GAUCHE,FOND))],
        trajet='CO3',maison='041',surfaces=compte,battant_sommets=n,semis_retires=retraits,
        statut="Le percement, le cellier à cidre et son mobilier sont une interprétation de la cour V60 sous le toit existant.")


def patere(g):
    # Linges de service en lin écru, bouquet de laurier et corde de chanvre
    # suspendus le long du trumeau à la droite du vantail.
    g.planche((.91,.291,1.588),(.834,.056),.108,'X0',.009)
    for j in range(4):
        x=.583+.211*j
        p=V((x,.318,1.586))
        q=p+.115*Y+Z*.031
        g.tige(p,q,.016,'Z1',.013,10)
        g.tige(q-.015*Y,q+.008*Y,.023,'Z2',n=12)
        g.tige(p-X*.064,p-X*.064+Y*.005,.008,'Fer',n=8)
        p=q-Y*.035-Z*.003
        if j==0:
            # Quatre spires légèrement déformées sur le premier crochet.
            for k in range(4):
                precedent=None
                for i in range(41):
                    t=tau*i/40
                    u=p+.068*sin(t)*X-.132*(1-cos(t))*Z+.026*cos(t)*Z
                    u+=Y*(.025*sin(t+k*.667)-.009*k)+X*.006*sin(k+t)
                    if i:g.tige(precedent,u,.005,'Chanvre',n=7)
                    precedent=u
        elif j==1:
            g.anneau(p-.015*Z,.039,.003,'Chanvre',X,Z,20)
            base=p-.081*Z
            g.tige(base,p-.05*Z,.007,'Chanvre')
            for k in range(10):
                phi=k*2.39
                rayon=X*cos(phi)+Y*.44*sin(phi)
                t=rayon*g.u(.02,.096)-g.u(.192,.318)*Z
                g.tige(base-t*.16,base+t,.002,'Saule',.0008)
                for j1 in range(10):
                    a=j1*2.39+k
                    feuille=X*cos(a)+Y*.667*sin(a)
                    cours.feuille(g,base+t*(.246+j1*.078),
                                  feuille*g.u(.035,.076)-g.u(.021,.069)*Z,
                                  g.choix(('Sauge','Sauge','Laurier')),.233)
            g.tige(base-.028*Z,base,.014,'Chanvre',.012,16)
        elif j==2:
            g.anneau(p-.017*Z,.043,.003,'Lin',X,Z,16)
            # Torchon plissé, deux fils rouges dans la trame au bas.
            def point(i,j):
                u=i/18;v=j/40
                t=15.23*u+v*1.2
                return p+X*((u-.5)*(.326*sqrt(v)+.013)-.025*sin(6*v))+Y*(.026*cos(t)+.013*sin(v*5))-Z*(.059+v*.603-.017*sin(t+v)*v)
            for j1 in range(40):
                for i in range(18):
                    g.face([point(i,j1),point(i+1,j1),point(i+1,j1+1),point(i,j1+1)],
                           'Pépin' if j1 in (33,36) else 'Lin')

