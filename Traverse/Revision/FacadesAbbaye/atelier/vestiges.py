"""Reprise des retours et têtes de mur de la terrasse occidentale. Unités en mètres."""
from math import pi, sin, cos, hypot
from random import Random
from collections import Counter
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

SOURCE = 'Tribunes et bâtiments monastiques'
ARCS = 'Terrasse ouest • claveaux et retours des arcades étagées'
NOM = 'Terrasse ouest • vestiges et petits jours'

# Repères des parements issus des coupes sur le relevé. +v rentre dans le mur.
BAS = (-46.5,-27.32,-.265)
HAUT = (-44.,-25.50,-.11)
JOURS = (-43.24714,-25.74378,.2591668)
PORTE = (-48.56038,-25.80218,.1839303)
FOND = (-48.65,-24.79,.26)
AILE = (-53.83,-26.8,-.26)
RETOUR = (-39.005,-27.054,-3.88)
PIED = (-40.16,-29.,-.265)


def point(rep,u,v,z):
    x,y,p = rep
    s = hypot(1,p)
    return Vector((x+(u-p*v)/s,y+(v+p*u)/s,z))


class Taille:
    def __init__(self):
        self.g = Random(604)
        self.vertices = []
        self.faces = []
        self.tons = []
        self.decal = []
        self.pieces = []
        self.origines = []

    def bloc(self,nom,coupe,h,dep,largeur,sub=1,ton=1.):
        """Balayer une section chanfreinée, les deux lits sont biseautés."""
        self.pieces.append(nom)
        self.origines.append(len(self.vertices))
        teinte = self.g.uniform(.55,1.14)*ton
        uv = (self.g.random(),self.g.random())
        e = self.g.uniform(.009,.018)
        chan = min(.12,e/largeur)
        lignes = [0,chan]+[i/sub for i in range(1,sub)]+[1-chan,1]
        def face(indices):
            self.faces.append(indices)
            self.tons.append(teinte)
            self.decal.append(uv)
        for j,t in enumerate(lignes):
            d = .75*e if j in (0,len(lignes)-1) else 0
            # Le chanfrein ne débouche pas sur un angle vif à l'about.
            f = e*.84
            a,b,c,r = d,h-d,d,dep-d
            i = len(self.vertices)
            profil = ((a+f,c),(b-f,c),(b,c+f),(b,r-f),
                      (b-f,r),(a+f,r),(a,r-f),(a,c+f))
            for k,v in profil:
                self.vertices.append(coupe(t,k,v))
            if j == 0:
                face(tuple(range(i+7,i-1,-1)))
            else:
                for u in range(8):
                    l = i+u
                    m = i+(u+1)%8
                    face((l-8,m-8,m,l))
        face(tuple(range(i,i+8)))

    def lit(self,nom,rep,x0,x1,devant,z,h,dep,n,pente=0.,fruit=0.,ton=1.):
        # Les irrégularités en coupe évitent un alignement traversant des joints.
        limites = [x0]+[x0+(x1-x0)*(i+self.g.uniform(-.2,.2))/n for i in range(1,n)]+[x1]
        for a,b in zip(limites,limites[1:]):
            recul = self.g.uniform(-.011,.011)
            ecart = self.g.uniform(-.005,.005)
            def coupe(t,k,v):
                x = a+.005+(b-a-.01)*t
                pos = devant(x) if callable(devant) else devant
                niv = z(x) if callable(z) else z
                return point(rep,x,pos+v+recul+k*fruit,niv+k+ecart+pente*v)
            self.bloc(nom,coupe,h,dep,b-a,ton=ton)

    def ouverture(self,rep,c,r,bas,naissance,haut,w,d,profil,n,assises,appui):
        """Les demi-ellipses prolongent les deux piédroits à la verticale."""
        for sens in (-1,1):
            for i in range(assises):
                z0 = bas+(naissance-bas)*i/assises
                dz = (naissance-bas)/assises
                ep = w+self.g.uniform(0,.045)
                recul = self.g.uniform(-.008,.008)
                def coupe(t,k,v):
                    x = c+sens*(r+k)
                    z = z0+.004+t*(dz-.008)
                    return point(rep,x,profil(x,z)+v+recul,z)
                self.bloc('piédroits',coupe,ep,d,dz)
        h = haut-naissance
        for j in range(n):
            recul = self.g.uniform(-.009,.009)
            def courbe(t,k,v):
                a = (j+.02+.96*t)*pi/n
                x = c+(r+k)*cos(a)
                z = naissance+(h+k)*sin(a)
                return point(rep,x,profil(x,z)+v+recul,z)
            self.bloc('claveaux',courbe,w,d,pi*(h+r)/(2*n),sub=4)
        if appui:
            self.lit('appuis',rep,c-r-w-.025,c+r+w+.025,
                     lambda x:profil(x,bas)-.046,bas-.18,.174,d+.11,2,pente=.033)

    def construire(self):
        # Façade haute en retrait et débouché bas de la première travée.
        self.ouverture(PORTE,0,.499,69.50,70.987,71.462,.191,.472,
                       lambda x,z:-.045-.105*x+.112*(z-70.93),9,6,False)
        # Raccord du ressaut supérieur sous la petite arrière-voussure.
        self.lit('têtes de mur',PORTE,-.714,.728,.174,71.989,.201,.584,3)
        self.lit('têtes de mur',PORTE,-.675,.68,.197,72.194,.222,.712,2,pente=.046)
        # Deux jours étroits de hauteurs différentes sur un pan tourné vers le sud-est.
        self.ouverture(JOURS,-.667,.327,70.275,71.065,71.302,.149,.519,
                       lambda x,z:-.063-.136*x+.032*(z-70.85),7,4,True)
        self.ouverture(JOURS,.814,.282,70.50,71.137,71.334,.158,.476,
                       lambda x,z:-.126-.058*x+.025*(z-70.9),7,3,True)
        self.lit('têtes de mur',JOURS,-1.22,1.418,lambda x:-.064-.109*x,
                 71.543,.23,.473,5,fruit=.14)
        self.lit('têtes de mur',JOURS,-1.20,1.425,lambda x:-.016-.095*x,
                 71.784,.241,.656,4,fruit=.26)
        self.lit('têtes de mur',JOURS,-1.14,1.45,lambda x:.011-.07*x,
                 72.033,.227,.75,5,pente=.068,fruit=.24)
        # Baies faiblement creusées des flancs. Les fonds ne sont pas remplacés.
        self.ouverture(AILE,.052,.491,72.32,73.944,74.337,.163,.227,
                       lambda x,z:-.139+.129*x,9,6,True)
        self.ouverture(PIED,.217,.515,63.122,64.427,64.702,.166,.241,
                       lambda x,z:.035+.017*x,9,5,False)
        self.ouverture(RETOUR,-.603,.843,71.10,73.392,73.745,.184,.461,
                       lambda x,z:.037,11,8,False)
        # Muret central désaxé. Le couronnement s'arrête au ressaut du contrefort.
        self.lit('têtes de mur',HAUT,-3.89,-2.46,-.84,71.06,.245,.677,3,fruit=.22)
        self.lit('têtes de mur',HAUT,-3.93,-2.56,-.75,71.316,.141,.794,2,pente=.035)
        self.lit('têtes de mur',HAUT,-2.15,-.777,lambda x:-1.45+.58*(x+2.15),
                 71.196,.227,.74,3,pente=.058)
        self.lit('têtes de mur',HAUT,-2.179,-.75,lambda x:-1.44+.58*(x+2.15),
                 71.014,.166,.566,2,pente=.03)
        self.lit('têtes de mur',HAUT,-2.118,-.784,lambda x:-1.51+.52*(x+2.15),
                 70.766,.239,.545,3)
        self.lit('têtes de mur',HAUT,-3.872,-2.67,-.89,70.846,.203,.524,2,fruit=.14)
        # L'arase au-dessus des grands cintres suit la pente du relevé.
        # Les rangs arrière s'interrompent au pied de la pile.
        self.lit('parement',BAS,-3.824,5.995,-.217,68.998,.223,.358,18,fruit=-.124)
        self.lit('couvertines',BAS,-3.845,5.48,-.305,69.233,.289,.756,15,pente=.084)
        for i,g,d,n in [(0,-3.,5.64,14),(1,-3.1,-1.72,2),(1,-.8,5.63,10),
                        (2,-2.94,-1.55,2),(2,.52,5.57,8),
                        (3,-2.87,-1.74,2),(3,1.405,5.54,7),
                        (4,-2.89,-1.79,2),(4,1.72,5.42,6),
                        (5,2.78,4.78,3)]:
            y = .462+.378*i
            def z(x):
                return 69.341+.137*y-.0173*max(-2,min(3,x))-.024*max(0,-x-1.25)-(.058 if i>=3 else .034)*max(0,min(1,-x-1))
            self.lit('dalles',BAS,g,d,y,z,.177,.367,n,pente=.138,ton=.86)
        # Glacis à droite du soubassement. Les lits suivent les deux ruptures
        # principales du relevé sans transformer le rampant en escalier.
        for x0,x1,z0,z1,avant,dep,h,n in [
                (5.49,6.46,69.512,69.891,-.283,.54,.267,3),
                (6.47,7.54,69.891,71.713,-.355,.729,.454,5),
                (7.55,7.98,71.713,72.082,-.418,.795,.405,2),
                (7.99,8.865,72.082,72.208,-.422,.907,.358,3)]:
            def cote(x):
                return z0+(x-x0)*(z1-z0)/(x1-x0)-h
            self.lit('glacis',BAS,x0,x1,avant,cote,h,dep,n,pente=.237,ton=.92)

        # Retours sous les deux petites baies du deuxième plan. Le ressaut
        # de droite est plus profond. Trois lits épousent sa pente.
        self.lit('appuis',FOND,-.866,.571,-.535,72.315,.177,.68,3,pente=.11)
        self.lit('appuis',FOND,4.544,6.333,-2.174,72.136,.226,.578,4,pente=.27)
        self.lit('appuis',FOND,4.607,6.316,-1.736,72.338,.208,.576,3,pente=.25)
        self.lit('appuis',FOND,4.624,6.236,-1.297,72.534,.228,.755,3,pente=.115)

        # Deux parements en retrait raccordent la rupture de pente au mur.
        self.lit('glacis',BAS,5.488,6.462,-.218,
                 lambda x:68.978+(x-5.49)*.391,.264,.461,3,pente=.18)
        self.lit('glacis',BAS,6.477,6.926,-.281,
                 lambda x:68.972+(x-6.47)*1.703,.45,.57,2,pente=.19)
        self.lit('glacis',BAS,7.551,7.987,-.355,
                 lambda x:70.867+(x-7.55)*.859,.416,.55,2,pente=.213)

    def sonder(self):
        """Vérifier les rectangles centraux, en excluant les bords des embrasures."""
        arbre = BVHTree.FromPolygons(self.vertices,self.faces)
        resultats = {}
        for nom,rep,x,z0,z1,w in [
                ('fond ouest',FOND,-.145,72.68,74.5,.611),
                ('fond est',FOND,5.414,72.91,74.62,.68),
                ('retour',RETOUR,-.603,71.4,73.45,.75),
                ('passage',PORTE,0.,69.79,71.15,.38),
                ('jour ouest',JOURS,-.667,70.41,71.06,.254),
                ('jour est',JOURS,.814,70.58,71.19,.202),
                ('aile ouest',AILE,.052,72.4,74.,.41),
                ('baie basse',PIED,.217,63.31,64.56,.362)]:
            direction = Vector((-rep[2],1.,0.)).normalized()
            nx = round(2*w/.025)
            nz = round((z1-z0)/.025)
            for i in range(nx):
                for j in range(nz):
                    u = x-w+2*w*(i+.5)/nx
                    z = z0+(z1-z0)*(j+.5)/nz
                    assert arbre.ray_cast(point(rep,u,-5,z),direction,10)[0] is None,nom
            resultats[nom]=nx*nz
        return resultats

    def creer(self,s):
        me = bpy.data.meshes.new(NOM)
        me.from_pydata(self.vertices,[],self.faces)
        me.update()
        assert not me.validate()
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        assert all(e.is_contiguous and e.is_manifold for e in bm.edges)
        assert min(f.calc_area() for f in bm.faces)>1e-7
        bm.to_mesh(me)
        bm.free()
        me.update()
        me.materials.append(s.objects[ARCS].data.materials['Terrasse ouest • granit des claveaux'])
        var = me.attributes.new('Teinte','FLOAT','FACE')
        var.data.foreach_set('value',self.tons)
        # Projection en mètres dans le plan de chaque pan. Une origine de
        # texture par pierre, indépendante des autres pierres d'une assise.
        uv = me.uv_layers.new(name='Vestiges • taille métrique',do_init=False)
        axe = Vector((0,0,1))
        coins = iter(self.origines)
        suivant = next(coins)
        for f,delta in zip(me.polygons,self.decal):
            if f.vertices[0] >= suivant:
                origine = me.vertices[suivant].co.copy()
                suivant = next(coins,len(self.vertices))
            norm = f.normal
            u = norm.cross(axe if abs(norm.z)<.9 else Vector((0,1,0))).normalized()
            v = norm.cross(u)
            for j in f.loop_indices:
                p = me.vertices[me.loops[j].vertex_index].co-origine
                uv.data[j].uv = (p.dot(u)+delta[0],p.dot(v)+delta[1])
        me.update()
        libres = self.sonder()
        o = bpy.data.objects.new(NOM,me)
        s.objects[ARCS].users_collection[0].objects.link(o)
        return dict(objet=NOM,blocs=len(self.pieces),detail=dict(Counter(self.pieces)),
                    sommets=len(me.vertices),faces=len(me.polygons),sondes_libres=libres)


def appliquer():
    sc=bpy.context.scene
    if NOM in sc.objects:
        return dict(deja_applique=True)
    g=Taille()
    g.construire()
    return g.creer(sc)
