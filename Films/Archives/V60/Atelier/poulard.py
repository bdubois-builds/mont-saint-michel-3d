"""La Mère Poulard. La cour du Boulevard, les vitrines et la salle basse.

P099 donne la porte à deux battants, les impostes, le fer et les allèges.
La distribution reste une hypothèse. Elle suit ici les deux murs mitoyens
de la parcelle 003 et les pavés de w317549747 dans le village V59.
"""
import bpy
from math import cos, sin, pi, sqrt
from mathutils import Vector as V, Matrix
from auberge import Maison, X, Y, Z

U=V((8.506,-1.745,0)).normalized()
W=Z.cross(U)
ORIGINE=V((32.05,-109.73,8.460))

def monde(x,y,z):
    return tuple(ORIGINE+x*U+y*W+z*Z)

def gauche(y):
    return .06-.18*y

def droite(y):
    return 8.6-.46*y


def vider(a):
    """Le mur de la maison porte déjà le bandeau et la galerie d'étage."""
    def coupe(nom,x0,x1,y0,y1,z0,z1):
        a.couper(nom,monde((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),
                 U.xy,W.xy,(x1-x0,y1-y0,z1-z0))

    a.retirer('Cour du Boulevard   ·   devanture rouge 01')
    for nom in ('003   Hôtel principal des Établissements Poulard',
                'Moellons • 003   Hôtel principal des Établissements Poulard'):
        coupe(nom,.122,8.527,-.08,.15,-.031,2.936)
    # Trois anciennes fenêtres aveugles derrière le commerce. Conserver
    # dans le quatrième objet l'enseigne suspendue au-dessus du porte-menu.
    for nom,h in (('Baies   ·   Hôtel principal des Établissements Poulard',2.675),
                  ('Couverture · Baies   ·   Hôtel principal des Établissements',2.5),
                  ('Vitrage et détails · Baies   ·   Hôtel principal des Établ',2.455)):
        coupe(nom,.1,8.62,-.36,.14,.412,h)
    coupe('Sur les rives • mousses, herbes et feuilles',.11,8.56,-.142,.12,-.275,.15)

    # Le MNT grimpe au travers du passe et des tables. Décaisser seulement
    # l'épaisseur habitable, entre les parements et sous le plafond.
    trap=[(gauche(y)-.056,y) if s<0 else (droite(y)+.056,y)
          for s,y in ((-1,.007),(1,.007),(1,7.788),(-1,7.788))]
    a.prisme('Versants et grève du Mont',[monde(x,y,0)[:2] for x,y in trap],8.34,11.94)


class Salle(Maison):
    """Réemployer le mobilier en tenant compte du resserrement vers le rocher."""
    # Six hauteurs conservées et arrivée sur un palier de 54 cm.
    depart=5.724
    giron=.257
    mode='libre'
    pose=((5.994,1.358,1.785),(4.984,3.717,1.734),(4.421,6.531,.904))

    def place_mur(self,p):
        x,y,z=p
        if self.mode=='murs':
            x=gauche(y)+(x+4)*(droite(y)-gauche(y))/8.7
        elif self.mode=='foyer':
            # Rotation rigide. Le parement tangent au foyer avance de 18 cm/m.
            y=.984183*y+.177153*(x+4)-.183
            x=gauche(y)+1.016071*(x+4)
        elif self.mode=='passe':
            x=gauche(y)+.827*(x+4)
        elif self.mode=='palier':
            if x>4.25:
                x=droite(y)+x-4.7
            else:
                x=gauche(y)+2.836+.889*(x+.58)
        elif self.mode=='service':
            x+=2.752
            y+=.623
        return (x,y,z)

    def mesh(self,m,pts,faces,br=0,lisse=False):
        super().mesh(m,[self.place_mur(p) for p in pts],faces,br,lisse)

    def lumiere(self,nom,xyz,watts,r,cible=None,rgb=(1.,.58,.23)):
        if self.mode=='murs':
            # Les sources de studio de V59 sont dehors, devant la porte.
            return
        dest=self.place_mur(cible) if cible is not None else None
        super().lumiere(nom,self.place_mur(xyz),watts,r,dest,rgb)

    def tube(self,m,a,b,r,n=12,r2=None):
        if self.mode=='murs': # poignée de la porte autonome
            return
        if self.mode=='palier' and a[1]>5.9 and abs(abs(a[0]-.213)-.888)<1e-5:
            x=.177+(.58 if a[0]>0 else -.58)
            y0=self.depart+.5*self.giron
            y1=y0+5*self.giron
            if m=='Laiton':
                super().tube(m,(x,y0,1.02),(x,y1,1.76),r,n)
                super().tube(m,(x,y1,1.76),(x,7.483,1.76),r,n)
                return
            if m=='Fer':
                k=round((a[1]-6.019)/.297)
                y=y0+k*self.giron
                super().tube(m,(x,y,(k+1)*.148),(x,y,1.02+k*.148),r,n)
                if k==5:
                    super().tube(m,(x,7.431,.888),(x,7.431,1.76),r,n)
                return
        super().tube(m,a,b,r,n,r2)

    def box(self,m,x,y,z,w,d,h,b=.003,a=0):
        if self.mode=='murs':
            # Écarter l'ancien fond de cour, les faux piliers, le dormant
            # et le battant autonome. Les poutres, dalles et lambris restent.
            if y<0 or (y<.95 and (m in ('P1','P2','P3','Verre','Laiton') or
                       (m=='Rouge' and x<4) or (m=='Noyer0' and z<.9))):
                if m!='Mortier':
                    return
            # Le calepinage d'origine dépassait les joues. Éviter les
            # carreaux saillants à l'extérieur des murs.
            if m.startswith('D'):
                l=max(-4.055,x-w/2)
                r=min(4.755,x+w/2)
                if r-l<.01:return
                x,w=.5*(l+r),r-l
            if m=='Mortier':
                y,d,z,h=3.85,7.70,-.099,.184
        if self.mode=='palier' and abs(x-.211)<1e-5 and y>=6 and z<1:
            k=round((y-6.019)/.297)
            y0=self.depart+k*self.giron
            y1=y0+self.giron if k<5 else 7.55
            debut=y0 if m=='Noyer0' else y0+.016
            fin=y1+.019 if m=='Noyer0' else y1+.016
            y,d=(debut+fin)/2,fin-debut
        super().box(m,x,y,z,w,d,h,b,a)

    def cadre(self,x,y,z,w,h,angle=0,mode=0):
        if self.mode=='palier' and y>7 and x>1.5:
            # La petite travée du fond n'accueille que trois portraits par rangée.
            j=round((x-1.966)/.556)
            if j>2:return
            self.mode='libre'
            super().cadre(3.777+.44*j,y,z,.382,h*.84,angle,mode)
            self.mode='palier'
            return
        super().cadre(x,y,z,w,h,angle,mode)

    def cuivre(self,p,r,axe,manche=0,bassine=False,mat='Cuivre'):
        if self.mode!='passe':
            return super().cuivre(p,r,axe,manche,bassine,mat)
        # Replacer les récipients sur les crochets sans ovaliser les fonds.
        pt=self.place_mur(p)
        self.mode='libre'
        super().cuivre(pt,.919*r,axe,manche,bassine,mat)
        self.mode='passe'

    def table(self,x,y,w):
        self.mode='libre'
        j=0 if y<2 else 1 if y<5 else 2
        x,y,w=self.pose[j]
        if j<2:
            super().table(x,y,w)
        else:
            # Dernière travée sous les portraits. Deux couverts face à face.
            self.box('Noyer0',x,y,.733,w,.933,.073,.007)
            for s in (-1,1):
                self.place(x,y-.258*s,s)
                self.chaise(x,y-.679*s,pi*(1-s)/2)
                for t in (-1,1):
                    self.box('Noyer2',x+.38*t,y+.388*s,.352,.071,.071,.704)
            self.nappe(x,y,w+.016,.937)
            self.tour('Faïence',(x+.27,y,.776),[(.003,0),(.043,0),(.053,.07),(.019,.14),(.013,.149)])
            for i in (-1,0,1):
                p=(x+.27+.041*i,y+.017*i,1.023+.032*cos(3*i))
                self.tube('Sapin',(x+.27,y,.907),p,.002,6)
                self.sphere('Velours',p,.024,.031,9)
        self.mode='service'

    def lustre(self,x,y,h,diam):
        self.mode='libre'
        if x<0:
            x,y=2.27,2.58
        else:
            j=0 if y<2 else 1 if y<5 else 2
            x,y,_=self.pose[j]
            if j==2:diam=.68
        super().lustre(x,y,h,diam)
        self.mode='service'

    def salle(self):
        self.mode='murs'
        self.murs()
        self.mode='foyer'
        self.cheminee()
        self.mode='passe'
        self.cuisine()
        self.mode='palier'
        self.arche()
        self.mode='service'
        self.brasserie()
        self.mode='libre'

    def verre_mince(self):
        """Vitrines en verre simple. Les reflets augmentent en vue rasante."""
        a=bpy.data.materials.new('Auberge • Verre de la cour')
        a.use_nodes=True
        self.palette['Vitrine']=a
        t=a.node_tree
        t.nodes.clear()
        def ajouter(typ,x,y):
            q=t.nodes.new('ShaderNode'+typ)
            q.location=(x,y)
            return q
        sortie=ajouter('OutputMaterial',450,0)
        melange=ajouter('MixShader',180,0)
        angle=ajouter('Fresnel',-285,190)
        angle.inputs['IOR'].default_value=1.405
        reflets=ajouter('BsdfAnisotropic',-280,-260)
        reflets.inputs['Roughness'].default_value=.089
        verre=ajouter('BsdfTransparent',-280,0)
        verre.inputs[0].default_value=(.943,.97,.967,1)
        for i,q in enumerate((angle,verre,reflets)):
            t.links.new(q.outputs[0],melange.inputs[i])
        t.links.new(melange.outputs[0],sortie.inputs['Surface'])

    def enroulement(self,x,y,z,r,s=1,m='Rouge'):
        p=None
        for k in range(40):
            f=k/39
            a=2*pi*1.34*f
            q=(x+r*(1-.91*f)*s*cos(a),y,z+r*(1-.91*f)*sin(a))
            if p:self.tube(m,p,q,r*.097,7)
            p=q

    def vitrage(self,x0,x1,z0,z1,d=-.248):
        """Une seule face, sans fond opaque derrière le carreau."""
        self.mesh('Vitrine',[(x0,d,z0),(x1,d,z0),(x1,d,z1),(x0,d,z1)],
                  [(0,1,2,3)])

    def allège(self,x,w):
        b=self.box
        b('Rouge',x,-.224,.176,w,.104,.349)
        for z,h,p in ((.022,.039,.135),(.288,.031,.143),(.326,.046,.163),
                      (.834,.047,.162),(.868,.022,.19)):
            b('Rouge',x,-.226,z,w,p,h)
        b('Noyer0',x,-.118,.342,w,.21,.026)
        b('Noyer0',x,-.133,.872,w,.268,.034)
        # Panneaux de la devanture. Deux volutes en relief par allège.
        for e in (-1,1):
            self.enroulement(x+e*w*.247,-.29,.161,.102,-e)
            self.tube('Rouge',(x,-.294,.118),(x+e*w*.147,-.294,.169),.009)
        self.sphere('Rouge',(x,-.294,.136),.031,.038,12)
        self.vitrage(x-w/2,x+w/2,.344,.821)
        self.vitrage(x-w/2,x+w/2,.867,1.934)

    def imposte(self,x,w,baie):
        b=self.box
        z0=2.138 if baie else 1.987
        h=2.768-z0
        b('Rouge',x,-.226,z0-.034,w,.143,.071)
        self.vitrage(x-w/2,x+w/2,z0,2.773)
        b('Rouge',x,-.247,z0+h/2,.025,.056,h)
        for k in (1,2) if not baie else (1,):
            b('Rouge',x,-.247,z0+k*h/(3 if not baie else 2),w,.056,.026,.002)
        b('Rouge',x,-.227,2.794,w,.142,.066)

    def battants(self,centre,demi):
        # Les deux vantaux sont ouverts vers la cour, contre les vitrines.
        # La traverse reste à 2,07 m. Les poignées regardent le visiteur.
        b=self.box
        for e in (-1,1):
            x=centre+e*(demi-.019)
            y=-.227
            run=demi-.018
            for dy in (0,run-.051):
                b('Rouge',x,y-dy,1.025,.058,.058,2.031)
            b('Rouge',x,y-.5*run,.152,.053,run-.042,.284)
            b('Rouge',x,y-.5*run,2.003,.053,run-.043,.078)
            b('Laiton',x,y-.5*run,.041,.055,run-.054,.037,.001)
            v0=y-run+.074
            v1=y-.026
            self.mesh('Vitrine',[(x,v1,.291),(x,v0,.291),
                                   (x,v0,1.979),(x,v1,1.979)],[(0,1,2,3)])
            for z in (.204,1.925):
                r=V((x+.042*e,y+.023,z))
                self.tube('Laiton',r-.042*Z,r+.042*Z,.011)
            for s in (-1,1):
                r=V((x+s*.074,y-run+.051,1.036))
                self.tube('Fer',r-.18*Z,r+.18*Z,.012)
                for t in (-1,1):
                    c=r+t*.174*Z
                    self.tube('Fer',c,c-s*.05*X,.011,9)
                    self.sphere('Laiton',c,.015,n=9)

    def baie(self,l,r):
        b=self.box
        x=.5*(l+r)
        w=r-l
        # Une seule pierre de seuil du pavé au premier rang du carrelage.
        b('P2',x,-.24675,-.098,w,.4965,.196,.004)
        b('P1',x,-.222,-.274,w,.45,.181,.003)
        b('P4',x,-.451,-.165,w,.014,.011,.001)
        b('Bois0',x,-.087,3.088,w,.36,.57,.004)
        b('Rouge',x,-.306,3.031,w,.033,.421)
        for z,d,h in ((2.83,.269,.041),(2.868,.323,.034),(2.974,.291,.037),
                      (3.129,.284,.041),(3.169,.33,.044)):
            b('Rouge',x,-.233,z,w,d,h)
        n=round(w/.215)
        for j in range(n):
            b('Rouge',l+(j+.5)*w/n,-.34,3.056,.068,.058,.114)
        for u in (l+.031,r-.031):
            b('Rouge',u,-.225,1.413,.065,.164,2.829)
            b('Rouge',u,-.309,1.396,.034,.022,2.759)
        if x<4 or x>6:
            b('Rouge',x,-.223,1.412,.072,.158,2.821)
            for u in (l+w*.25+.014,r-w*.25-.014):
                self.allège(u,.5*w-.096)
                self.imposte(u,.5*w-.096,False)
        else:
            for u in (x-.597,x+.597):
                b('Rouge',u,-.223,1.412,.079,.17,2.821)
                b('Rouge',u,-.318,1.411,.041,.03,2.817)
            dx=w/2-.696
            for u in (l+.061+.5*dx,r-.061-.5*dx):
                self.allège(u,dx)
                self.imposte(u,dx,False)
            self.imposte(x,1.121,True)
            self.battants(x,.56)
            # Lame de laiton encastrée dans le granit, au droit des pivots.
            b('Laiton',x,-.226,.0015,1.113,.041,.004,.001)

    def jardinieres(self):
        # Bac bas devant l'office et retombées de lierre sous la galerie.
        b=self.box
        for x,y,z,w,s in [(1.35,-.525,.791,1.468,.82),
                          (4.17,-.689,4.23,1.183,1.),
                          (6.021,-.689,4.23,1.184,1.),
                          (7.868,-.689,4.23,1.184,1.)]:
            for dy in (-.098,.098):
                b('Rouge',x,y+dy,z-.096,w,.037,.187)
                b('Rouge',x,y+dy,z-.015,w+.028,.056,.036)
            for e in (-1,1):
                b('Rouge',x+e*(w/2-.01),y,z-.096,.026,.207,.188)
                xx=x+e*w*.323
                b('Fer',xx,y+.038,z-.211,.037,.344,.046)
                self.tube('Fer',(xx,y-.058,z-.222),(xx,y+.198,z-.378),.016)
            b('D2',x,y,z-.031,w-.017,.177,.052)
            # Les feuilles sont de petits limbes pliés en cinq pointes.
            for i in range(31):
                t=V((x+self.u(-.46,.46)*w,y+self.u(-.054,.046),z-.021))
                n=self.choix([4,5,7,9,11])
                direction=self.u(-1.,1.)
                for j in range(n):
                    q=t+V((.027*direction+self.u(-.022,.021),-.042 if j<4 else -.007,
                           .061 if j<2 else -.048))*s
                    self.tube('Sapin',t,q,.003,5)
                    t=q
                    u=V((self.u(-1,1),self.u(-.93,.22),self.u(-.43,.46))).normalized()*.071*s
                    v=V((1,0,0)) if abs(u.z)>.054 else u.cross(Z).normalized()
                    v=v*.033*s
                    p=(t,t+.54*u+v,t+u-.009*Z,t+.58*u-v,t+.59*u+.016*Z)
                    self.mesh(self.choix(['Anis','Sapin','Sapin']),p,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)])
                if i%6==1:
                    self.sphere('Velours',t+.057*Z,.028,.024,8)

    def applique(self,x,y,z):
        # Lanterne suspendue au bout d'un fer cintré.
        c=V((x,y,z))
        self.box('Fer',x,y+.348,z+.257,.066,.052,.305)
        self.tube('Fer',c+.36*Y+.292*Z,c+.292*Z,.013)
        self.tube('Fer',c+.36*Y+.156*Z,c+.146*Y+.292*Z,.009)
        self.tube('Fer',c+.299*Z,c+.157*Z,.013)
        for a,r,h in [('Fer',.122,.119),('Fer',.086,-.114),('Laiton',.108,.121)]:
            self.box(a,x,y,z+h,2*r,2*r,.022)
        for s in (-1,1):
            for t in (-1,1):
                self.tube('Fer',c+V((s*.071,t*.071,-.113)),c+V((s*.101,t*.101,.12)),.007)
        self.tour('Fer',c,[(.159,.128),(.052,.196),(.023,.209)],4)
        self.sphere('Opaline',c,.064,.096)
        self.lumiere('Applique • cour du Boulevard',c-.091*Y,4.8,.113)

    def devanture(self):
        self.verre_mince()
        self.groupe='Piles à joints creux et devanture de la cour'
        b=self.box
        for l,r in ((.4,2.30),(3.42,6.06),(6.50,8.29)):
            self.baie(l,r)
        for l,r in ((0,.4),(2.3,3.42),(6.06,6.5),(8.29,8.68)):
            x=(l+r)/2
            w=r-l
            b('Mortier',x,-.128,1.412,w,.489,3.57)
            for j in range(9):
                b(self.choix(('P1','P2','P3')),x,-.179,.19+.351*j,w,.521,.345,.003)
            b('P1',x,-.193,-.016,w+.033,.548,.363,.005)
            b('P2',x,-.189,-.229,w+.02,.52,.148)
            b('P2',x,-.18,3.198,w+.067,.578,.095,.005)
            b('P1',x,-.18,3.273,w+.088,.611,.056)
        self.groupe='Ferronneries et jardin des vitrines'
        self.applique(2.422,-.807,2.106)
        self.applique(6.278,-.807,2.218)
        self.jardinieres()
        # L'apport diffus de la cour est maintenant du côté intérieur de
        # la vitrine. Aucune source dirigée sur les pavés de la voie.
        for x in (1.427,4.738,7.316):
            self.lumiere('Jour • de la cour à la salle',(x,.097,1.855),
                          126,1.643,(x-.635,2.802,.866),(.847,.915,1.))


def construire(a):
    vider(a)
    salle=Salle(a.coll)
    avant=set(a.coll.objects)
    salle.salle()
    salle.devanture()
    salle.fin()
    mat=Matrix((U,W,Z)).transposed().to_4x4()
    mat.translation=ORIGINE
    for o in set(a.coll.objects)-avant:
        o.matrix_world=mat@o.matrix_basis
    a.coll['Reconstitution']='P099 et P104. Porte ouverte, mobilier et distribution hypothétiques. Emprise du 003, galerie et enseigne conservées.'
    a.coll['Seuil']=monde(4.74,-.495,0)
    a.coll['Axe']='w317549747'
    a.coll['Origine']='Traverse/Construction/Rue/zones/entree/rue-entree.json'
    # Le premier sommet appartient au Boulevard de l'Avancée dans V59.
    pts=[(36.096,-113.797,8.3085)]
    pts.extend(monde(x,y,z) for x,y,z in (
        (4.74,-1.33,-.136),(4.74,-.515,-.135),(4.74,-.473,0),
        (4.74,.54,0),(3.89,1.748,0),(3.19,3.191,0),(3.087,3.824,0),
        (2.716,4.577,0),(2.544,5.602,0)))
    # Six hauteurs jusqu’au palier. Les nez forment les repères du parcours.
    palier=[pts[-1]]
    for k in range(6):
        v=salle.depart+k*salle.giron
        u=3.57-.18*v
        z=.148*k+(.0155 if k else 0.)
        palier.extend((monde(u,v-.02,z),monde(u,v+.02,.148*(k+1)+.0155)))
    palier.append(monde(2.266,7.218,.9035))
    a.trajet('PO',pts+palier[1:],largeur=.60,hauteur=1.90)
    # Dégagement entre la porte et les premiers montants du garde-corps.
    a.trajet('PO-C', [monde(x,y,0) for x,y in (
        (4.74,.54),(3.693,.714),(2.78,.823),(1.863,.861))])
    for i,titre,eye,look,mm,ev,shift in [
        (1,'La devanture sur la cour du Boulevard',(3.954,-5.44,1.438),(4.27,0,1.841),19.8,.86,.018),
        (2,'Les deux battants de la Mère Poulard',(4.557,-3.016,1.292),(4.708,.177,1.052),18.6,.76,-.016),
        (3,'Du seuil à la batterie de cuisine',(4.21,.522,1.529),(1.409,2.991,1.446),20,.45,0),
        (4,'La cour vue depuis le passe',(2.745,4.404,1.553),(4.43,.2,1.234),19,.32,.016)]:
        a.vue('PO'+str(i),titre,monde(*eye),monde(*look),mm,ev,shift,light='matin')

    return dict(
        emprise='003   Hôtel principal des Établissements Poulard',
        ouverture=monde(4.74,-.226,0),seuil=monde(4.74,-.495,0),
        origine='w317549747',palier=palier,source=['P099','P101','P104'],
        largeur_utile_salle_m=[round(droite(y)-gauche(y),3) for y in (0,7.7)],
        couches_retirees=['devanture opaque','fenêtres du volume primitif',
                         'terrain sous la salle','dallage et façade de visite'],
        mobilier='Trois tables de quatre, quatre et deux couverts.',
        hypotheses='Les deux battants sont ouverts. La distribution intérieure et les cotes de seuil sont interprétées.')
