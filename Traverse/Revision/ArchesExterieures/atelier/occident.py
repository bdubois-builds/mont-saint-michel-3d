"""Merveille ouest. Arcs, assises et supports, en mètres dans l'axe du cloître."""
from math import atan2, cos, sin, pi, sqrt
from random import Random
import bpy
import bmesh
from mathutils import Vector

BASE = 'Merveille ouest • Chevaliers et arcades sur la mer'
MARQUE = 'msm_occident_67'
ORIGINE = Vector((-14., 26.96, 0.))
H = Vector((.102, -.994, 0.)).normalized()
V = Vector((0., 0., 1.))
N = H.cross(V)
# Axe, départ des sommiers, demi-portée, montée, seuil, profondeur.
HAUT = [(-.675+2.361334*i, 80.359, .790, .827, 78.888, 14.012)
        if i else (-.675, 80.233, .796, 1.078, 78.37, 14.012) for i in (-1,0,1)]
BAS = (-3.936, 75.34, 2.021, 2.439, 73.67, 14.031)


def cercle(r, h):
    recul = (h*h-r*r)/(2*r)
    return recul, recul+r, atan2(h, recul)


def monde(x, z, d):
    return ORIGINE + H*x + V*z + N*d


class Appareil:
    def __init__(self):
        self.sommets = []
        self.faces = []
        self.grain = []
        self.alea = Random(1877067)
        self.pierres = 0

    def volume(self, sections):
        anneaux = []
        for section in sections:
            debut = len(self.sommets)
            self.sommets.extend(section)
            anneaux.append(list(range(debut,len(self.sommets))))
        self.faces.extend((anneaux[0][::-1],anneaux[-1]))
        for a,b in zip(anneaux,anneaux[1:]):
            for j in range(len(a)):
                self.faces.append((a[j-1],a[j],b[j],b[j-1]))
        motif = (self.alea.random()*3.,self.alea.random()*3.)
        self.grain.extend([motif]*(len(self.faces)-len(self.grain)))
        self.pierres += 1

    def assise(self, a,b,c,e, z,h, fond, face, chanfrein=.006):
        # Trapèze dont les deux lits peuvent suivre un extrados ou un glacis.
        def plan(d, t):
            da,db = (c-a)*t/(h-z), (e-b)*t/(h-z)
            return [monde(x,y,d) for x,y in ((a+da+t,z+t),(b+db-t,z+t),
                                              (e-db-t,h-t),(c-da+t,h-t))]
        self.volume([plan(fond,0),plan(face-chanfrein,0),plan(face,chanfrein)])

    def creer(self, support, nom):
        me = bpy.data.meshes.new(nom)
        me.from_pydata(self.sommets,[],self.faces)
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
        assert min(p.calc_area() for p in bm.faces) > 1.e-9
        bm.to_mesh(me)
        bm.free()
        me.update()
        mat = support.data.materials['Croisée • granite gris brun et lichens']
        me.materials.append(mat)
        w,h = mat['msm_motif_metres']
        uv = me.uv_layers.new(name='Coupe du granit')
        for p, (dx,dy) in zip(me.polygons,self.grain):
            # Projection métrique selon les axes de la façade, y compris les
            # retours de joints et les lits d’attente des claveaux.
            i = max(range(3),key=lambda k:abs(p.normal.dot((H,N,V)[k])))
            u,v = ((N,V),(H,V),(H,N))[i]
            for j in p.loop_indices:
                q = me.vertices[me.loops[j].vertex_index].co - ORIGINE
                uv.data[j].uv = (q.dot(u)/w+dx, q.dot(v)/h+dy)
        me['msm_uv_normalises'] = True
        me.update()
        ob = bpy.data.objects.new(nom,me)
        support.users_collection[0].objects.link(ob)
        ob[MARQUE] = True
        return dict(pierres=self.pierres, faces=len(me.polygons))


def voussure(g, baie, petite):
    x,z,r,h,_,d = baie
    # Encadrement supérieur à trois rouleaux séparés de gorges. Le grand
    # arc vitré de la salle des Chevaliers conserve un large bandeau plat.
    if petite:
        profil = ((.004,-.099),(.004,.036),(.011,.054),(.028,.071),
                  (.047,.073),(.061,.065),(.078,.047),(.085,.023),
                  (.105,.023),(.116,.044),(.132,.061),(.157,.072),
                  (.177,.070),(.198,.054),(.210,.031),(.226,.031),
                  (.239,.051),(.259,.067),(.284,.073),(.302,.068),
                  (.321,.054),(.328,.028),(.354,.028),(.36,.018),(.36,-.175))
    else:
        profil = ((.006,-.105),(.006,.026),(.025,.049),(.055,.053),
                  (.077,.038),(.090,.022),(.177,.022),(.197,.036),
                  (.222,.055),(.251,.055),(.282,.032),(.329,.030),
                  (.346,.012),(.346,-.186))
    n = 8 if petite else 12
    for signe in (-1,1):
        for k in range(n):
            def section(t,retrait):
                pts = []
                for dr,dp in profil:
                    a,rayon,angle = cercle(r+dr,h+dr)
                    u = angle*t
                    pts.append(monde(x+signe*(rayon*cos(u)-a),z+rayon*sin(u),
                                     d+dp+decalage-(retrait if dp>0 else 0.)))
                return pts
            decalage = g.alea.uniform(-.002,.004)
            joint = .0023 if petite else .00085
            arris = .0036 if petite else .0016
            debut,fin = k/n+joint,(k+1)/n-joint
            g.volume([section(debut,.006),section(debut+arris,0),
                      section((debut+fin)/2,0),section(fin-arris,0),section(fin,.006)])


def supports(g, baie):
    x,z,r,_,bas,d = baie
    # Les deux colonnettes font déjà partie du parement. Profiler leurs
    # bases et leurs corbeilles sans toucher aux fûts ni à l'ouverture.
    for s in (-1,1):
        for offset in (.069,.236):
            axe = x+s*(r+offset)
            def tourner(profil):
                # Le retour latéral laisse 3 mm de garde au clair de baie.
                g.volume([[monde(axe+min(rayon,offset-.003,.083)*cos(a*pi/12),
                                  niveau,d+.034+rayon*sin(a*pi/12))
                           for a in range(24)] for niveau,rayon in profil])
            tourner([(bas+t,w) for t,w in
                     ((.003,.083),(.018,.089),(.036,.090),(.049,.087),
                      (.066,.090),(.077,.091),(.087,.087),(.145,.087),
                      (.153,.077),(.167,.071),(.178,.072),(.190,.060))])
            tourner([(z+t,w) for t,w in
                     ((-.200,.055),(-.192,.064),(-.186,.073),(-.176,.074),
                      (-.169,.068),(-.165,.072),(-.149,.087),(-.109,.088),
                      (-.086,.094),(-.071,.103),(-.058,.104),(-.052,.098))])
        a,b = sorted((x+s*(r+.003),x+s*(r+.345)))
        g.assise(a,b,a,b,z-.055,z+.003,d-.076,d+.148,.008)
        # Solin sous les colonnettes.
        g.assise(a,b,a,b,bas-.053,bas+.012,d-.103,d+.139,.007)


def piedroits(g):
    # Le côté nord de la grande baie est déjà engagé dans le contrefort.
    # Les cinq assises du côté sud reprennent les lits présents en profondeur.
    x,z,r,_,seuil,d = BAS
    for i in range(5):
        a = x+r+.006
        b = x+r+.344+.051*(i%2)
        debut = seuil+i*(z-seuil)/5
        fin = seuil+(i+1)*(z-seuil)/5
        g.assise(a,b,a,b,debut+.004,fin-.004,d-.113,
                 d+g.alea.uniform(.042,.049),.016)
    # Appui sous la verrière. Le vitrage et les cames restent en retrait.
    for i in range(7):
        a = -6.062+i*.646
        b = a+.64
        g.assise(a,b,a,b,seuil-.126,seuil-.008,d-.183,d+.069,.009)


def parement(g):
    # Le nu de la façade est à 13,869. La rangée intermédiaire conserve
    # l’appui plus bas du passage central. L'extrados recouvre les joints.
    def largeur(baie,z):
        _,z0,r,h,_,_ = baie
        a,rayon,_ = cercle(r+.325,h+.325)
        return max(0.,sqrt(max(0.,rayon*rayon-max(0.,z-z0)**2))-a)
    niveaux = [78.351,78.615,78.89,79.21,79.51,79.82,80.108,80.36,
               80.644,80.936,81.164,81.365,81.526,81.688,82.013,
               82.342,82.648,82.982,83.327,83.656,83.975,84.301,84.648]
    for z,h in zip(niveaux,niveaux[1:]):
        debuts = [(-8.04,-8.04)]
        fins = []
        for baie in HAUT:
            x,origine,_,montee,_,_ = baie
            if z>=origine+montee+.325:
                continue
            p,q = largeur(baie,z),largeur(baie,h)
            fins.append((x-p,x-q))
            debuts.append((x+p,x+q))
        fins.append((6.362,6.362))
        for (a,c),(b,e) in zip(debuts,fins):
            # Maintenir la taille des pierres près des joues et décaler les
            # joints montants d'un lit à l'autre.
            count = max(1,round(min(b-a,e-c)/g.alea.uniform(.58,.864)))
            poids = [g.alea.uniform(.72,1.24) for _ in range(count)]
            fin = 0.
            for t in poids:
                debut = fin
                fin += t/sum(poids)
                i,j = a+(b-a)*debut+.003,a+(b-a)*fin-.003
                k,l = c+(e-c)*debut+.003,c+(e-c)*fin-.003
                g.assise(i,j,k,l,z+.003,h-.003,13.839,
                         g.alea.uniform(13.913,13.926),.004)
    for x,_,r,_,bas,_ in (HAUT[0],HAUT[2]):
        for i in range(3):
            a = x-r-.322+i*(r+.322)*2/3
            b = a+(r+.322)*2/3-.006
            g.assise(a,b,a,b,78.354,bas-.107,13.84,
                     g.alea.uniform(13.917,13.926),.005)


def appliquer():
    support = bpy.context.scene.objects[BASE]
    if support.get(MARQUE):
        return {'deja_applique': True}
    resultat = {}
    for nom in ('Triplet sur la baie','Grande verrière des Chevaliers','Assises du cloître'):
        g = Appareil()
        if nom.startswith('Triplet'):
            for baie in HAUT:
                voussure(g,baie,True)
                supports(g,baie)
        elif nom.startswith('Grande'):
            voussure(g,BAS,False)
            piedroits(g)
        else:
            parement(g)
        resultat[nom] = g.creer(support,'Merveille occidentale • '+nom)
    support[MARQUE] = True
    bpy.context.view_layer.update()
    return resultat
