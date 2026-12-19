"""La pièce à vivre derrière la cour haute, maison 057.

Calage des jours, de la porte et du sol sur les maillages V60. L’aménagement
domestique est une évocation libre de l’habitat normand, sans attribution
historique ni relevé de l’intérieur privé.
"""
from math import sin, cos, pi, tau, sqrt, radians
from random import Random
import bmesh
import bpy
from mathutils import Matrix, Vector as V
from cours import Lot, X, Y, Z

D = V((.739476,.673183,0)).normalized()
E = Z.cross(D)
T = Matrix((D,E,Z)).transposed().to_4x4()
T.translation=(69.2876,-65.845,22.956)
INV=T.inverted()
L=4.248
P=4.687
H=3.125
S=.388
def monde(x,y,z):
    return tuple(T @ V((x,y,z)))

def palette():
    couleurs = {
        'Chaux':(.605,.524,.394), 'Plâtre':(.442,.375,.282),
        'Fumée':(.058,.043,.035),'Mortier':(.223,.19,.162),
        'Granit':(.321,.281,.232),'Grès':(.406,.364,.319),
        'Gris':(.226,.222,.209),'Craie':(.569,.5,.398),
        'Gresil':(.105,.075,.05),'Gresil2':(.139,.087,.047),
        'Chêne':(.276,.144,.058),'Chêne brun':(.159,.069,.026),
        'Noyer':(.112,.046,.017),'Paille':(.45,.279,.091),
        'Terre':(.342,.113,.051),'Brique':(.242,.056,.029),
        'Carmin':(.162,.021,.013),'Vert':(.037,.104,.095),
        'Laiton':(.59,.31,.075),'Cuivre':(.68,.256,.107),
        'Glace':(.584,.617,.592),'Étain':(.222,.217,.192),'Fer':(.038,.033,.027),
        'Porcelaine':(.836,.746,.557),'Gris bleu':(.22,.31,.351),
        'Cobalt':(.035,.107,.241),'Blanc':(.794,.712,.545),
        'Fil':(.567,.035,.021),'Rouge':(.588,.045,.012),'Jaune':(.59,.319,.027),
        'Lierre':(.064,.148,.043),'Sauge':(.144,.254,.087),
        'Ardoise':(.055,.069,.071),'Pages':(.589,.441,.26),
    }
    for i,f in enumerate((.622,.782,.899,1.024,1.138,1.375,1.51)):
        couleurs['Tuile'+str(i)]=(.304*f,.111*f,.05*f)
    mats={}
    for nom,rgb in couleurs.items():
        m=bpy.data.materials.new('V61 • Cour haute • '+nom)
        m.diffuse_color=(*rgb,1)
        m.use_nodes=True
        t=m.node_tree
        def node(type,x,y):
            n=t.nodes.new('ShaderNode'+type)
            n.location=(x,y)
            return n
        bs=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
        bs.inputs['Base Color'].default_value=(*rgb,1)
        bois=nom in ('Chêne','Chêne brun','Noyer','Vert','Gresil','Gresil2')
        metal=nom in ('Cuivre','Étain','Fer','Laiton')
        emaillage=nom in ('Cobalt','Gris bleu','Porcelaine','Rouge','Jaune')
        tissu=nom in ('Blanc','Fil')
        bs.inputs['Roughness'].default_value=.257 if emaillage else .364 if metal else .467 if bois else .756
        bs.inputs['Metallic'].default_value=.79 if metal else .0
        n=node('TexNoise',-860,146)
        n.inputs['Scale'].default_value=8.4 if bois else 64 if tissu else 12.6
        n.inputs['Detail'].default_value=5
        n.inputs['Roughness'].default_value=.667
        coord=node('TexCoord',-1360,55)
        vec=coord.outputs['Object']
        if bois or tissu:
            scale=node('VectorMath',-1090,40)
            scale.operation='MULTIPLY'
            scale.inputs[1].default_value=(.55,7.6,8.6) if bois else (1,5,7)
            t.links.new(vec,scale.inputs[0]);vec=scale.outputs[0]
        t.links.new(vec,n.inputs['Vector'])
        ramp=node('ValToRGB',-620,233)
        contr=.14 if emaillage else .24 if tissu else .66 if bois else .46
        for e,v,k in zip(ramp.color_ramp.elements,(.23,.77),(1-contr,1+contr)):
            e.position=v;e.color=(*[x*k for x in rgb],1)
        bump=node('Bump',-318,-10)
        bump.inputs['Strength'].default_value=.31 if bois else .28
        bump.inputs['Distance'].default_value=.00018 if metal or tissu or emaillage else .00125 if bois else .0033
        t.links.new(n.outputs[0],ramp.inputs[0]);t.links.new(n.outputs[0],bump.inputs['Height'])
        t.links.new(ramp.outputs[0],bs.inputs['Base Color']);t.links.new(bump.outputs[0],bs.inputs['Normal'])
        if nom=='Glace':
            bs.inputs['Metallic'].default_value=.976
            bs.inputs['Roughness'].default_value=.106
            bump.inputs['Distance'].default_value=.000057
        if tissu:
            out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL')
            out.location=(768,187)
            mix=node('MixShader',533,172);mix.inputs[0].default_value=.25
            tr=node('BsdfTranslucent',289,273)
            tr.inputs[0].default_value=(*rgb,1)
            t.links.new(bs.outputs[0],mix.inputs[1]);t.links.new(tr.outputs[0],mix.inputs[2])
            t.links.new(mix.outputs[0],out.inputs[0])
        mats[nom]=m
    clear=bpy.data.materials.new('V61 • Cour haute • Carreaux clairs')
    clear.diffuse_color=(.45,.51,.53,.14)
    clear.use_nodes=True
    t=clear.node_tree
    out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL')
    out.location=(665,32)
    tr=t.nodes.new('ShaderNodeBsdfTransparent');tr.location=(98,255)
    tr.inputs[0].default_value=(.94,.987,.995,1)
    mix=t.nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=.065;mix.location=(377,58)
    b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Metallic'].default_value=1
    b.inputs['Roughness'].default_value=.084
    t.links.new(tr.outputs[0],mix.inputs[1]);t.links.new(b.outputs[0],mix.inputs[2])
    t.links.new(mix.outputs[0],out.inputs[0])
    mats['Verre']=clear
    return mats

pierres=('Granit','Granit','Gris','Grès')
bois=('Chêne brun','Noyer','Chêne brun')

class G(Lot):
    def __init__(self,a,mats,nom,seed):
        super().__init__(a.coll,mats,nom,seed)
        self.nom='V61 • 057 • '+nom
    def box(self,mat,x,y,z,l,w,h,b=.0,angle=0):
        d=V((cos(angle),sin(angle),0))
        self.bloc(V((x,y,z)),d,Z.cross(d),l,w,h,mat,min(b,h*.39,w*.35,l*.35))
    def rod(self,m,p,q,r,r2=None,n=9):
        self.tige(V(p),V(q),r,m,fin=r2,n=n)
    def tour(self,m,p,profil,k=1,u=X,v=Y,n=20):
        centre=V(p);axe=u.cross(v)
        ray=[cos(j*tau/n)*u+sin(j*tau/n)*v for j in range(n)]
        self.section([[centre+k*(h*axe+r*d)for d in ray]for r,h in profil],m,True)
    def boule(self,m,x,y,z,r,h=None):
        h=h or r
        self.tour(m,(x,y,z),[(r*cos(j*.295),h*sin(j*.295))for j in range(-5,6)],n=12)
    def chaine(self,m,r,pts):
        for p,q in zip(pts,pts[1:]):self.rod(m,p,q,r,n=7)
    def anneau(self,m,p,r,t,u=X,v=Y,n=26):
        axe=u.cross(v)
        # Tore fermé sans bouchons internes.
        j0=len(self.p)
        for j in range(n):
            a=tau*j/n
            d=cos(a)*u+sin(a)*v
            for k in range(7):
                b=tau*k/7
                self.p.append(tuple(V(p)+(r+t*cos(b))*d+t*sin(b)*axe))
        for j in range(n):
            for k in range(7):
                a=j0+7*j;b=j0+7*((j+1)%n);l=(k+1)%7
                self.polis.append(len(self.f))
                self.f.append((a+k,b+k,b+l,a+l));self.k.append(m)
    def publier(self):
        o=self.former()
        o.matrix_world=T
        del o['V60_origine']
        o['Interprétation']='Pièce de vie hypothétique sur le seuil modélisé de la maison 057.'
        return len(self.f)


def entree(g):
    """Coupe cintrée derrière le parement à claveaux. Le vantail reste d'un seul tenant."""
    # Sol du seuil et tableaux entre la pierre existante et le nu de l'enduit.
    g.box('Granit',0,.218,-.047,1.231,.414,.095,.004)
    for s in (-1,1):
        for j in range(5):
            g.box(g.choix(pierres),s*.681,.199,.179+j*.358,.175,.387,.356,.002)
        g.box('Noyer',s*.60,S+.022,.889,.064,.04,1.778,.003)
    for i in range(18):
        def sommet(j):
            t=pi*j/18
            return .593*cos(t),1.79+.588*sin(t)
        a,b=sommet(i)
        d,e=sommet(i+1)
        z2=2.402
        # Prisme polygonal extrudé suivant l'épaisseur du mur.
        g.section([[(a,y,b),(d,y,e),(d,y,z2),(a,y,z2)]for y in (.008,S+.004)],
                  g.choix(pierres))
        g.rod('Noyer',(a,S+.018,b),(d,S+.018,e),.028)
    for z in (.409,1.34):
        g.box('Fer',-.563,S+.033,z,.125,.031,.056,.004)
        g.rod('Fer',(-.551,S+.065,z-.094),(-.551,S+.065,z+.094),.016)
        g.boule('Fer',-.551,S+.065,z+.104,.025)

def jour(g,x):
    # Les grilles et le bâti carmin extérieur sont ceux du village. Le dormant
    # et les retours de pierre traversent l'épaisseur de la paroi doublée.
    g.box('Grès',x,.218,1.015,1.424,.451,.087,.006)
    g.box('Chêne',x,.426,1.045,1.41,.124,.046,.003)
    g.box('Granit',x,.196,2.76,1.375,.386,.096,.004)
    for s in (-1,1):
        for i in range(6):
            g.box(g.choix(pierres),x+s*.658,.196,1.049+.277*(i+.5),
                  .134,.388,.275,.002)
        g.box('Chêne',x+s*.544,.016,1.881,.064,.04,1.623,.003)
    for z in (1.092,2.687):
        g.box('Chêne',x,.02,z,1.15,.048,.064,.004)
    g.box('Chêne',x,.013,1.884,.041,.052,1.569,.003)
    for z in (1.39,1.693,1.994,2.296):
        g.box('Chêne',x,.011,z,1.08,.029,.024,.002)
    g.face([(x-.568,.003,z) for z in (1.068,2.696)]+
           [(x+.568,.003,z) for z in (2.696,1.068)],'Verre')
    g.rod('Laiton',(x-.661,.444,2.768),(x+.661,.444,2.768),.0105)
    for s in (-1,1):
        g.rod('Laiton',(x+s*.612,.388,2.768),(x+s*.612,.445,2.768),.0126)
        g.boule('Laiton',x+s*.67,.445,2.768,.026)
        # Voile froncé aux ourlets rouille et embrasse de corde.
        k=6
        def plis(i,j):
            u=i/(k*6);t=j/28
            f=sin(t*pi*.89)
            largeur=.397-.233*f
            px=x+s*(.657-.038*sin(t*pi)-largeur*u)
            py=.444+.025*cos(2*pi*u*k-.21*t)+.086*f
            pz=2.738-1.602*t+.022*sin(2*pi*u*k)*t-.052*u*t
            return V((px,py,pz))
        for i in range(k*6):
            for j in range(28):
                g.face([plis(i,j),plis(i+1,j),plis(i+1,j+1),plis(i,j+1)],
                       'Fil' if j==26 else 'Blanc')
        for i in range(7):
            px=plis(6*i,0).x
            g.anneau('Laiton',(px,.445,2.755),.024,.003,Y,Z,n=11)
        g.chaine('Paille',.0082,[plis(i,16)+V((0,.026,.0))for i in range(k*6+1)])
        px=x+s*.57
        g.rod('Paille',(px,.555,1.81),(px,.53,1.648),.008,.005)
        g.rod('Paille',(px,.53,1.648),(px,.53,1.536),.016,.034)

def piece(g):
    """Pièce de rez-de-cour. Doublage intérieur joint aux percements existants."""
    # Paroi avant décomposée autour des 3 vraies baies.
    def fond(x0,x1,z0,z1):
        g.box('Chaux',(x1+x0)/2,(S+.001)/2,(z0+z1)/2,x1-x0,S-.001,z1-z0)
    for l,r in [(-L,-3.75),(-2.55,-.593),(.593,2.55),(3.75,L)]:
        fond(l,r,-.035,H)
    fond(-.593,.593,2.40,H)
    entree(g)
    for x in (-3.15,3.15):
        fond(x-.60,x+.60,-.035,1.043)
        fond(x-.60,x+.60,2.733,H)
        jour(g,x)
    # Murs d'appui à enduit clair.
    for s in (-1,1):
        g.box('Chaux',s*(L+.07),(P+S)/2,H/2,.14,P-S+.2,H+.12)
        g.box('Gresil2',s*(L-.016),(P+S)/2,.081,.032,P-S,.174,.004)
        g.box('Gresil2',s*(L+.592)/2,S+.021,.083,L-.592,.042,.174,.005)
    g.box('Chaux',0,P+.076,H/2,L*2,.152,H+.1)
    g.box('Gresil2',0,P-.021,.081,2*L,.042,.174,.004)
    # Tomettes hexagonales, rives sous les plinthes.
    g.box('Mortier',0,(P+S)/2,-.056,2*L,P-S,.104)
    r=.106
    m=r*sqrt(3)
    rot=[V((cos(tau*i/6),sin(tau*i/6),0)) for i in range(6)]
    for i in range(-27,28):
        for j in range(25):
            p=V((i*r*1.5,S+m*(j+.5*(i%2)),g.u(-.0018,.001)))
            if p.y>P+.06:continue
            k='Tuile'+str(g.r.randrange(7))
            g.section([[p+d*(r-.0015)-Z*.022 for d in rot],
                       [p+d*(r-.0015)-Z*.0013 for d in rot],
                       [p+d*(r-.0024) for d in rot]],k)
    # Plafond à solives, deux poutres et entraits en chêne.
    g.box('Plâtre',0,(P+S)/2,H+.034,2*L,P-S,.069)
    for i in range(21):
        x=(i-10)*.412
        g.box(g.choix(bois),x,(P+S)/2,H-.082,.105,P-S,.164,.003)
    for y in (1.776,3.563):
        g.box('Gresil2',0,y,H-.261,L*2,.172,.201,.006)
        g.box('Gresil',0,y,H-.363,L*2,.145,.024,.003)
        for s in (-1,1):
            for j in range(3):
                g.box('Chêne brun',s*(L-.074-.042*j),y,H-.652+.114*j,
                      .16+.084*j,.231,.115,.007)

def pots(g,x,y,z,k=1,mat='Gris bleu',cruche=True):
    # Poteries ouvertes, col et anse en terre ou cuivre.
    profil=[(.053,0),(.063,.012),(.05,.018),(.079,.053),(.085,.089),
            (.079,.136),(.054,.158),(.043,.17),(.045,.215),(.052,.221),
            (.053,.236),(.046,.238),(.041,.231),(.039,.218),(.042,.083)]
    g.tour(mat,(x,y,z),profil,k)
    g.anneau('Porcelaine',(x,y,z+.166*k),.049*k,.004*k)
    if cruche:
        p=[(x+k*(.054+.064*sin(t*pi/14)),y,z+k*(.199-.118*t/14))for t in range(15)]
        g.chaine(mat,.009*k,p)

def assiette(g,p,k=1,mat='Porcelaine',u=X,v=Y):
    axe=u.cross(v)
    g.tour(mat,p,[(.076,0),(.079,.005),(.117,.023),(.119,.027),
                  (.116,.03),(.088,.022),(.076,.013),(.062,.011)],k,u,v,n=28)
    g.anneau('Cobalt',V(p)+axe*(.028*k),.112*k,.0026*k,u,v)
    g.anneau('Gris bleu',V(p)+axe*(.016*k),.08*k,.0021*k,u,v)
    for i in range(12):
        a=i*tau/12
        q=V(p)+(.096*(u*cos(a)+v*sin(a))+.024*axe)*k
        g.rod('Cobalt',q-axe*.003,q+axe*.001,.0038*k)


def atre(g):
    """Foyer en granite, plaque de fonte, crémaillère et paire de landiers."""
    y=P
    g.box('Gris',0,y-.443,.044,2.106,.879,.11,.012)
    g.box('Ardoise',0,y-.326,.102,1.544,.576,.024,.004)
    for s in (-1,1):
        x=.846*s
        g.box('Grès',x,y-.269,.167,.377,.555,.164,.012)
        for i in range(4):
            g.box(g.choix(pierres),x,y-.249,.375+.257*i,.29,.483,.252,.003)
        for z,w,h in ((1.294,.319,.064),(1.382,.371,.11),(1.46,.417,.043)):
            g.box('Granit',x,y-.258,z,w,.497+w*.244,h,.007)
    # Briques patinées et plaque de fonte du contre-cœur.
    g.box('Fumée',0,y-.012,.78,1.427,.031,1.391)
    for i in range(17):
        x=-.704
        while x<.696:
            end=min(.704,x+g.u(.143,.233))
            if .704-end<.064:end=.704
            g.box(g.choix(('Gresil','Brique','Fumée')), (end+x)/2,y-.046,.153+i*.078,
                  end-x-.005,.046,.073,.003)
            x=end
    g.box('Fumée',0,y-.09,.508,.944,.044,.786,.027)
    for s in (-1,1):
        g.box('Fer',0,y-.122,.486+s*.311,.85,.021,.023,.004)
        g.box('Fer',s*.408,y-.122,.486,.022,.021,.645,.004)
    g.anneau('Fer',(0,y-.127,.58),.213,.009,X,Z)
    for i in range(8):
        a=tau*i/8
        g.rod('Fer',(.059*cos(a),y-.126,.58+.059*sin(a)),
              (.178*cos(a),y-.126,.58+.178*sin(a)),.015,.007)
    g.box('Chêne brun',0,y-.314,1.623,2.247,.647,.279,.019)
    g.box('Noyer',0,y-.343,1.774,2.309,.706,.045,.008)
    g.box('Chêne',0,y-.641,1.538,2.241,.023,.04,.004)
    g.box('Chêne',0,y-.641,1.713,2.241,.023,.034,.004)
    for x in (-.961,-.876,.876,.961):
        g.rod('Fer',(x,y-.62,1.623),(x,y-.669,1.623),.021)
    g.section([[(-r,y-d,z),(r,y-d,z),(r,y,z),(-r,y,z)]
               for r,d,z in ((.991,.447,1.789),(.747,.382,2.506),(.747,.382,H+.002))],
              'Plâtre')
    for s in (-1,1):
        g.rod('Fer',(s*.386,y-.51,.123),(s*.386,y-.51,.546),.021)
        g.rod('Fer',(s*.386,y-.51,.202),(s*.386,y-.173,.202),.018)
        for z in (.468,.532):
            g.boule('Laiton',s*.386,y-.51,z,.033)
        for t in (-1,1):
            g.rod('Fer',(s*.386,y-.51,.2),(s*.386+t*.099,y-.51,.117),.018)
    for i in range(4):
        h=.244+.105*(i//2);v=y-.268-.111*(i%2)
        g.rod('Noyer',(-.573,v-.033,h),(.529,v+.028,h),.064,.053,n=10)
        for j in (-1,1):
            xi=-.573 if j<0 else .529
            g.rod('Chêne',(xi,v+.031*j,h),(xi+.004*j,v+.031*j,h),.047)
    g.rod('Fer',(-.73,y-.33,1.401),(.73,y-.33,1.401),.017)
    for i in range(12):
        g.anneau('Fer',(.098,y-.33,1.382-i*.047),.029,.006,X if i%2 else Y,Z,11)
    g.tour('Cuivre',(.098,y-.33,.447),[(.119,0),(.173,.061),(.152,.192),(.16,.216),
                                             (.156,.232),(.141,.23),(.132,.19),(.11,.079)])
    g.chaine('Fer',.007,[(.098+.17*cos(j*pi/18),y-.33,.622+.245*sin(j*pi/18))for j in range(19)])
    # Pichets et vieux miroir de cheminée.
    pots(g,-.871,y-.577,1.796,1.287,'Gris bleu')
    pots(g,-.568,y-.566,1.796,.82,'Porcelaine')
    pots(g,.806,y-.584,1.796,1.08,'Cuivre')
    # Deux tasseaux assurent la liaison du cadre avec la hotte en retrait.
    for h in (1.84,2.405):g.box('Chêne brun',0,y-.448,h,.688,.168,.069,.004)
    g.box('Noyer',0,y-.551,2.143,.765,.056,.696,.01)
    g.box('Glace',0,y-.584,2.148,.647,.019,.572,.003)
    for s in (-1,1):
        g.box('Laiton',s*.33,y-.594,2.148,.019,.018,.593,.002)
        g.box('Laiton',0,y-.594,2.148+s*.291,.674,.018,.019,.002)
        for t in (-1,1):
            g.rod('Laiton',(s*.35,y-.578,2.148+t*.313),(s*.35,y-.598,2.148+t*.313),.016)
    # Panier de bûches à droite.
    x=1.552
    for i in range(10):
        h=.039+i*.029
        g.box('Paille',x,y-.376,h,.674+h*.441,.483+h*.391,.027,.007)
    g.box('Gresil',x,y-.376,.302,.691,.486,.026)
    for i in range(9):
        u=x+(i%3-1)*.164;h=.345+i//3*.101+g.u(-.027,.024)
        g.rod('Chêne brun',(u,y-.114,h),(u+.032,y-.634,h-.034),.081,.064)
        g.rod('Chêne',(u+.032,y-.635,h-.034),(u+.032,y-.642,h-.034),.055)

def panneau(g,x,y,z,w,h,c='Chêne brun'):
    g.box(c,x,y,z,w,.043,h,.008)
    g.box('Noyer',x,y-.026,z,w-.081,.022,h-.091,.007)
    g.box(c,x,y-.046,z,w-.113,.03,h-.137,.011)
    for s in (-1,1):
        g.box('Chêne',x+.5*s*(w-.083),y-.039,z,.015,.017,h-.096,.002)
        g.box('Chêne',x,y-.039,z+s*.5*(h-.103),w-.081,.017,.015,.002)

def buffet(g):
    x=-2.698;y=P-.304
    for s in (-1,1):
        for j in (-1,1):
            g.tour('Noyer',(x+1.053*s,y+.196*j,-.002),
                   [(.057,0),(.06,.042),(.079,.072),(.056,.131),(.059,.157)])
    g.box('Noyer',x,y,.526,2.354,.495,.75,.011)
    g.box('Chêne brun',x,y,.146,2.38,.548,.079,.009)
    for i in range(4):
        u=x+(i-1.5)*.562
        panneau(g,u,y-.256,.46,.546,.531)
        g.box('Chêne brun',u,y-.258,.835,.549,.053,.183,.011)
        for z in (.586,.836):
            p=u+((.197 if i%2==0 else -.197) if z<.8 else 0)
            g.rod('Laiton',(p,y-.265,z),(p,y-.363,z),.009)
            g.boule('Laiton',p,y-.357,z,.021)
        g.box('Gresil',u,y+.215,1.618,.558,.044,1.439)
    for s in (-1,1):
        g.box('Chêne brun',x+s*1.109,y+.103,1.659,.091,.29,1.427,.005)
        g.rod('Chêne', (x+s*1.101,y-.024,1.036),(x+s*1.101,y-.024,2.258),.041)
    for z,w,l,t in ((.957,2.467,.633,.062),(1.442,2.21,.287,.049),
                    (1.861,2.21,.287,.049),(2.264,2.405,.403,.103),(2.346,2.466,.441,.061)):
        g.box('Chêne brun',x,y+.239-l/2,z,w,l,t,.005)
        g.box('Chêne',x,y+.239-l,z,w+.004,.016,.014,.003)
    for j,z in enumerate((1.464,1.884)):
        for i in range(6):
            u=x+(i-2.5)*.322
            assiette(g,(u,y+.127,z+.143),1.204,'Porcelaine' if i%3!=1 else 'Gris bleu',
                     X,V((0,.108,.994)).normalized())
        g.rod('Laiton',(x-1.093,y-.057,z+.048),(x+1.093,y-.057,z+.048),.009)
    for i,k in enumerate((1.329,.941,.99,1.29)):
        pots(g,x-.921+i*.255,y-.057,.988,k,('Cobalt','Gris bleu','Porcelaine','Gris bleu')[i])
    for i in range(9):
        assiette(g,(x+.456,y-.064,.99+i*.021),.94)
    g.tour('Cuivre',(x+.827,y-.037,.987),[(.08,0),(.119,.031),(.122,.102),(.131,.118),
                (.132,.127),(.121,.133),(.117,.137),(.04,.151),(.018,.168)])
    for j in (-1,1):g.anneau('Étain',(x+.827+.137*j,y-.037,1.068),.028,.006,X,Z)
    g.boule('Laiton',x+.827,y-.037,1.168,.016)

def horloge(g):
    """Horloge de parquet au cadran émaillé et balancier en laiton."""
    x=3.612;y=P-.243
    for w,d,z,h in ((.535,.4,.065,.13),(.464,.352,.339,.449),(.526,.408,.593,.062),
                    (.388,.305,1.112,1.012),(.511,.393,1.642,.069),(.472,.348,1.895,.455),
                    (.518,.42,2.142,.074),(.559,.46,2.199,.057)):
        g.box('Noyer',x,y,z,w,d,h,.009)
    panneau(g,x,y-.173,.348,.405,.376)
    g.box('Ardoise',x,y-.154,1.128,.296,.021,.873)
    g.rod('Laiton',(x,y-.183,.879),(x,y-.183,1.575),.009)
    g.rod('Laiton',(x,y-.177,.853),(x,y-.203,.853),.11,.106,n=30)
    for i in (-1,1):
        g.box('Chêne brun',x+i*.173,y-.157,1.112,.045,.072,1,.006)
    g.rod('Porcelaine',(x,y-.177,1.897),(x,y-.197,1.897),.187,n=40)
    g.anneau('Laiton',(x,y-.193,1.897),.189,.012,X,Z,44)
    for j in range(60):
        t=j*tau/60
        r=.133 if j%5==0 else .155
        g.rod('Fer',(x+r*cos(t),y-.201,1.897+r*sin(t)),
              (x+.169*cos(t),y-.201,1.897+.169*sin(t)),.005 if j%5==0 else .002)
    for r,t in ((.106,2.58),(.147,.83)):
        g.rod('Fer',(x,y-.206,1.897),(x+r*cos(t),y-.206,1.897+r*sin(t)),.008,.003)
    g.boule('Cuivre',x,y-.218,1.897,.014)
    for i in (-1,0,1):
        g.tour('Laiton',(x+i*.201,y,2.223),[(.029,0),(.032,.023),(.011,.048),
                              (.031,.081),(.014,.113),(.005,.131)],1.23 if not i else .82)


def chaise(g,p,a):
    """Chaise paillée normande à trois traverses galbées et balustres tournés."""
    u=V((cos(a),sin(a),0))
    v=Z.cross(u)
    def q(x,y,z):
        return V(p)+x*u+y*v+z*Z
    for i in (-1,1):
        g.tour('Noyer',q(i*.182,-.18,0),[(.022,0),(.025,.019),(.017,.027),(.024,.088),
                (.019,.158),(.024,.19),(.024,.24),(.018,.28),(.03,.358),(.026,.421)])
        g.rod('Chêne brun',q(i*.182,.18,.001),q(i*.182,.18,.425),.021,.025)
        g.rod('Noyer',q(i*.182,.18,.422),q(i*.182,.245,.982),.025,.021)
        g.boule('Chêne',*q(i*.182,.245,.982),.029,.043)
        g.rod('Noyer',q(-.187,.177*i,.177),q(.187,.177*i,.177),.012)
        g.rod('Chêne brun',q(i*.182,-.18,.141),q(i*.182,.18,.141),.016)
        g.box('Chêne brun',*q(i*.185,0,.404),.039,.414,.059,.008,a)
        g.box('Chêne brun',*q(0,i*.185,.404),.337,.04,.059,.008,a)
    g.box('Paille',*q(0,0,.419),.365,.365,.038,.003,a)
    for i in range(23):
        r=.174-i*.0071;h=.439-.017*i/23
        for u0 in (-1,1):
            g.rod('Paille',q(-r,r*u0,h),q(r,r*u0,h),.0039,n=5)
            g.rod('Paille',q(r*u0,-r,h),q(r*u0,r,h),.0039,n=5)
    for z in (.588,.756,.91):
        g.box('Chêne brun',*q(0,.185+.106*(z-.418),z),.344,.027,.068,.006,a)
        for i in (-1,1):g.rod('Chêne',q(-.161,.17+.106*(z-.418),z+.024*i),
                                      q(.161,.17+.106*(z-.418),z+.024*i),.004)
    for j in range(-2,3):
        g.rod('Noyer',q(.056*j,.209,.618),q(.056*j,.222,.73),.009)

def table(g):
    x=2.19;y=2.34
    for i in (-1,1):
        u=x+i*.713
        g.box('Gresil2',u,y,.079,.174,.786,.162,.012)
        for s in (-1,1):
            g.tour('Chêne brun',(u,y+s*.201,.151),[(.067,0),(.069,.043),(.059,.061),
                    (.05,.121),(.036,.231),(.062,.311),(.053,.35),(.038,.373),(.069,.523)])
        g.box('Chêne brun',u,y,.665,.17,.841,.117,.007)
    g.box('Noyer',x,y,.267,1.672,.125,.106,.012)
    for j in (-1,1):
        g.box('Chêne',x+.809*j,y,.266,.021,.066,.195,.009)
        g.box('Noyer',x,y+.4*j,.682,1.895,.064,.088,.005)
    for j in range(-2,3):
        g.box('Chêne' if j in (0,1,-2) else 'Chêne brun',x,y+j*.19,.763,2.11,.189,.082,.006)
    # Chemin de table à liteaux rouges, légèrement gondolé aux deux retombées.
    def textile(i,t):
        if i<0:
            u=-1.059-.025*sin(-i*.5+t*2)
            z=.813+i*.032
        elif i>42:
            u=1.059+.009*sin(i*.8+t*4)
            z=.813-(i-42)*.029
        else:u=1.052*(i/21-1);z=.810+.0024*cos(1.27*i+2*t)
        return (x+u,y+t,z)
    l=[-.155,-.143,-.14,-.132,-.122,0,.122,.132,.14,.143,.155]
    for i in range(-9,52):
        for j in range(10):
            g.face([textile(i,l[j]),textile(i+1,l[j]),textile(i+1,l[j+1]),textile(i,l[j+1])],
                   'Fil' if j in (1,3,6,8) else 'Blanc')
    for i in (-1,1):
        for j in (-1,1):
            u=x+i*.519;v=y+j*.32
            chaise(g,(u+.079*i,v+j*.445,0),(.12*i+(.0 if j>0 else pi)))
            assiette(g,(u,v,.806),1.06)
            g.tour('Porcelaine',(u,v,.82),[(.041,0),(.048,.012),(.08,.041),(.089,.072),
                                           (.08,.072),(.066,.037),(.034,.01)])
            g.anneau('Cobalt',(u,v,.888),.084,.002)
            g.rod('Étain',(u+.173,v-.101,.811),(u+.173,v+.101,.811),.007,.004)
            g.boule('Étain',u+.173,v+.083,.817,.025,.007)
            # Cidre en petit gobelet d'étain.
            g.tour('Étain',(u-.225,v-j*.061,.807),[(.029,0),(.038,.075),(.039,.089),(.035,.09),(.03,.013)])
    pots(g,x-.617,y,.813,1.197,'Cobalt')
    g.tour('Gris bleu',(x+.26,y,.815),[(.07,0),(.139,.073),(.153,.09),(.147,.094),(.056,.014)])
    for j in range(6):
        g.boule(('Rouge','Jaune')[j%2],x+.26+.088*cos(j*pi/3),y+.088*sin(j*pi/3),.899,.046,.042)
    for i in range(3):
        u=x+.26+.048*cos(i*tau/3)
        v=y+.048*sin(i*tau/3)
        g.boule('Rouge' if i else 'Jaune',u,v,.961,.044,.041)
        g.rod('Gresil',(u,v,.994),(u+.01,v,1.009),.0025)
    pots(g,x+.712,y,.812,.729,'Porcelaine',False)

def coffre(g):
    x=-L+.346;y=2.285
    for s in (-1,1):
        for t in (-1,1):
            g.box('Noyer',x+.194*t,y+.744*s,.092,.079,.079,.188,.005)
        g.box('Chêne brun',x,y+s*.76,.419,.592,.084,.626,.009)
        g.box('Chêne',x,y+s*.76,.73,.631,.104,.048,.006)
    g.box('Gresil',x,y,.304,.516,1.45,.397,.01)
    g.box('Chêne brun',x,y,.505,.596,1.457,.054,.01)
    for i in (-1,0,1):
        g.box('Chêne brun',x+.261,y+i*.46,.304,.064,.43,.299,.018)
        g.box('Chêne',x+.296,y+i*.46,.304,.016,.375,.237,.006)
    for j in range(9):
        g.box('Chêne brun',x-.235,y+(j-4)*.157,.831,.064,.15,.618,.006)
    g.box('Noyer',x-.235,y,1.125,.088,1.639,.079,.006)
    for i in (-1,1):
        g.box('Blanc',x,y+.351*i,.572,.49,.632,.103,.035)
        for s in (-1,1):g.box('Fil',x,y+.351*i+.245*s,.624,.468,.018,.004)
    # Une tablette, ses équerres et les ouvrages rangés en bout de banc.
    y=3.661
    for t in (-1,1):
        g.rod('Fer',(-L,y+t*.29,.62),(-L+.29,y+t*.29,.948),.018)
    g.box('Chêne',-L+.18,y,.966,.36,.819,.064,.008)
    z=1.0
    for j in range(5):
        h=g.u(.038,.069)
        a=g.u(-.085,.085)
        u=-L+.194
        g.box('Pages',u,y+.11,z+h/2,.185,.226,h,.002,a)
        for s in (-1,1):
            g.box(('Noyer','Carmin','Vert')[j%3],u,y+.11,z+h/2+.5*h*s,.197,.238,.006,.001,a)
        g.box(('Noyer','Carmin','Vert')[j%3],u+.096*cos(a),y+.11+.096*sin(a),z+h/2,
              .014,.238,h+.005,.002,a)
        z+=h+.007
    pots(g,-L+.18,y-.192,1,.95,'Cuivre',False)

def lum(a,nom,p,energie,couleur,rayon=1,cible=None):
    d=bpy.data.lights.new('V61 • 057 • '+nom,type='AREA' if cible else 'POINT')
    d.color=couleur;d.energy=energie
    o=bpy.data.objects.new(d.name,d)
    a.coll.objects.link(o)
    o.location=monde(*p)
    o.visible_camera=o.visible_transmission=o.visible_glossy=False
    if cible:
        o.rotation_euler=(V(monde(*cible))-o.location).to_track_quat('-Z','Y').to_euler()
        d.shape='DISK';d.size=rayon
    else:d.shadow_soft_size=rayon
    return o

def lustre(g,a,x,y,z):
    n=0
    while z+.309+.061*n<H-.365:
        g.anneau('Fer',(x,y,z+.304+.061*n),.037,.005,X if n%2 else Y,Z,13)
        n+=1
    g.rod('Fer',(x,y,H-.39),(x,y,H-.353),.077)
    g.rod('Cuivre',(x,y,z+.22),(x,y,z+.302),.046)
    g.tour('Vert',(x,y,z),[(.292,0),(.308,.021),(.185,.118),(.125,.188),
                   (.072,.229),(.053,.231),(.048,.213),(.156,.092),(.269,.014)])
    g.anneau('Laiton',(x,y,z+.013),.301,.006,n=36)
    g.boule('Opaline',x,y,z+.018,.087,.089)
    lum(a,'Suspension',(x,y,z-.13),45,(1,.623,.312),.089)

def eclairage(g,a):
    m=bpy.data.materials.new('V61 • 057 • Opaline')
    m.use_nodes=True
    t=m.node_tree
    bs=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED')
    bs.inputs['Emission Color'].default_value=(1,.712,.407,1)
    bs.inputs['Emission Strength'].default_value=5.7
    g.mats['Opaline']=m
    lustre(g,a,2.198,1.776,2.106)
    lustre(g,a,-2.667,3.563,2.155)
    for x in (-3.15,0,3.15):
        lum(a,'Jour de la terrasse',(x,.622,1.826),127 if x else 91,(1,.912,.764),1.247,(x*.7,3.053,.813))
    lum(a,'Rebond de la chaux',(-.745,3.11,2.566),73,(1,.726,.512),2.41,(.434,1.624,.94))


def ouvrir(a):
    # Sondage V60, nu du mur à y=0. Le bâti et la grille sont conservés
    # tandis que le faux fond de chaque fenêtre cède la place au vrai vitrage.
    nom='Baies   ·   Maison.021'
    compte={}
    for n in (nom,'Vitrage et détails · '+nom):
        o=a.local(n)
        M=INV@o.matrix_world
        W=M.inverted()
        me=o.data
        bm=bmesh.new()
        bm.from_mesh(me)
        drop=[];ouvrant=set()
        for f in bm.faces:
            x,y,z=M@f.calc_center_median()
            if abs(y)>.244 or z>2.95:continue
            if n==nom:
                mat=me.materials[f.material_index].name
                if abs(x)<.614 and z<2.385 and ('Bois ancien' in mat or 'Fer' in mat):
                    ouvrant.update(f.verts)
                if 2.54<abs(x)<3.76 and 1.032<z<2.749 and ('Ombre' in mat or 'Voilages' in mat):
                    drop.append(f)
            elif 2.54<abs(x)<3.76 and 1.032<z<2.749:
                drop.append(f)
        compte[n]=[len(ouvrant),len(drop)]
        if n==nom:assert len(ouvrant)>50,(n,compte)
        angle=radians(108)
        for v in ouvrant:
            x,y,z=M@v.co
            u=x+.573
            t=y+.032
            v.co=W@V((-.553+u*cos(angle)-t*sin(angle),.451+u*sin(angle)+t*cos(angle),z+.016))
        if drop:bmesh.ops.delete(bm,geom=drop,context='FACES')
        bm.normal_update();bm.to_mesh(me);bm.free();me.update()
    pose=[(monde(0,0,1.201),D,E,(1.202,.405,2.41))]
    for x in (-3.15,3.15):
        pose.append((monde(x,0,1.895),D,E,(1.212,.424,1.723)))
    a.decoupes('057   Maison',pose)
    # Décaissement dans la seule emprise intérieure. Le terrain naturel
    # atteignait le plafond environ deux mètres derrière le perron.
    a.couper('Versants et grève du Mont',monde(0,P/2,1.55),D,E,(2*L+.134,P+.108,3.24))
    retraits={}
    for n in list(a.anciens):
        ob=a.obj(n)
        if ob is None or ob.type!='MESH' or len(ob.data.edges) or len(ob.data.polygons):continue
        if not n.startswith(('Estran • Jardins','Estran • Prairies','Broussailles',
                             'Graminées','Fougères','Lierre','Bas-côtés • brins')):continue
        M=INV@ob.matrix_world
        def dedans(pt):
            x,y,z=M@pt
            return abs(x)<L+.08 and .01<y<P+.061 and -.43<z<H+.19
        if not any(dedans(v.co)for v in ob.data.vertices):continue
        bad=a.local(n).data
        bm=bmesh.new();bm.from_mesh(bad)
        pts=[v for v in bm.verts if dedans(v.co)]
        retraits[n]=len(pts)
        bmesh.ops.delete(bm,geom=pts,context='VERTS')
        bm.to_mesh(bad);bm.free();bad.update()
    return compte,retraits

def construire(a):
    modifs,racines=ouvrir(a)
    mats=palette()
    detail={}
    for j,(titre,trait)in enumerate([('Seuil, jours et tomettes',piece),('Cheminée et crémaillère',atre),
             ('Vaisselier de chêne',buffet),('Horloge de parquet',horloge),
             ('Table de la salle commune',table),('Coffre et livres',coffre),
             ('Vestiaire et cuivres',vestiaire),('Opalines',lambda g:eclairage(g,a))]):
        g=G(a,mats,titre,5720+j)
        trait(g)
        detail[titre]=g.publier()
    tr=next(r for r in a.parcours if r['id']=='CO1')
    tr['points'].extend([list(monde(*pt)) for pt in
           [(0,-.206,-.008),(0,.174,.002),(0,.53,.001),(0,1.16,0),(.047,1.884,0),
            (.05,2.48,0),(-.052,2.748,0),(-.341,2.944,0),(-.803,3.047,0),
            (-1.389,3.067,0),(-2.012,3.026,0),(-2.372,2.813,0),(-2.572,2.478,0),
            (-2.66,2.012,0),(-2.764,1.445,0)]])
    a.vue('MH1','Depuis la terrasse, la cheminée',monde(-.24,-2.372,1.606),
          monde(.404,3.779,1.661),28,.13,.004,'matin')
    a.vue('MH2','Le couvert et le vaisselier',monde(3.892,1.020,1.618),
          monde(-.402,3.441,1.156),20,.28,.018,'matin')
    a.vue('MH3','Le retour vers la cour haute',monde(1.009,3.733,1.529),
          monde(-.104,.312,1.235),19,.308,.019,'matin')
    a.coll['Statut']='Évocation d’un séjour, sans relevé intérieur de la maison.'
    return dict(seuil=monde(0,0,0),contour=[monde(x,y,.0)for x,y in [(-L,S),(L,S),(L,P),(-L,P)]],
          source='Appuis, porte cintrée et deux fenêtres du modèle 057 sur la terrasse CO1/CO2 V60.',
          statut='Reconstitution hypothétique du séjour normand. Distribution, mobilier et décor interprétés.',
          surface_utile_rectangulaire_m2=round(2*L*(P-S),3),hauteur_m=H,
          dormant='Bâti et grilles du modèle conservés, vantail existant pivoté de 108 degrés vers le séjour.',
          baies=modifs,racines_retires=racines,faces=detail)


def vestiaire(g):
    """Patères tournées, canotier tressé et banc bas sous la patère."""
    u=1.534
    g.box('Noyer',u,S+.033,1.719,1.347,.078,.162,.009)
    g.box('Chêne',u,S+.071,1.774,1.365,.027,.027,.005)
    for i in range(-2,3):
        x=u+.269*i
        g.rod('Chêne', (x,S+.047,1.712),(x,S+.184,1.768),.014,.019)
        g.boule('Chêne brun',x,S+.178,1.768,.029)
    x=u+.269
    p=V((x,S+.15,1.68))
    k=V((0,.16,-.987)).normalized()
    g.tour('Paille',p,[(.233,0),(.231,.017),(.127,.019),(.112,.026),
                       (.105,.116),(.093,.123),(.014,.126)],1,X,k,n=36)
    for r in (.133,.154,.175,.196,.221):
        g.anneau('Paille',p+k.cross(-X)*.017,r,.0028,X,k,36)
    g.tour('Carmin',p,[(.114,.027),(.112,.057),(.108,.058)],1,X,k,n=36)
    # Petit banc d'entrée et souliers de bois.
    y=S+.217
    g.box('Chêne',u,y,.401,1.216,.359,.048,.008)
    for i in (-1,1):
        g.box('Noyer',u+.49*i,y,.198,.069,.293,.39,.006)
    g.box('Chêne brun',u,y,.236,1.143,.052,.095,.005)
    for j in (-1,1):
        b=u-.243+j*.064
        g.boule('Noyer',b,y+.04,.048,.055,.049)
        for i in range(5):g.boule('Chêne',b,y+.062-.04*i,.048,.057,.044)
        g.boule('Gresil',b,y+.036,.089,.046,.014)
    # Batterie de cuivre sur la cimaise à droite du foyer.
    x=2.227
    g.box('Chêne brun',x,P-.035,1.912,1.821,.066,.13,.009)
    for i,r in enumerate((.161,.192,.171,.135)):
        u=x+(i-1.5)*.402
        g.rod('Fer',(u,P-.055,1.921),(u,P-.151,1.921),.01)
        g.anneau('Laiton',(u,P-.122,1.906),.026,.006,X,Z)
        g.rod('Fer',(u,P-.116,1.886),(u,P-.119,1.629),.015,.024)
        g.tour('Cuivre',(u,P-.114,1.673-r),[(r,0),(r,.021),(r*.904,.082),
                 (r*.842,.086),(.02,.087)],1,X,Z,n=30)
        g.anneau('Cuivre',(u,P-.203,1.673-r),r*.747,.003,X,Z)

