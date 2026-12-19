"""Le logis Tiphaine. Le palier dessert la chambre et son cabinet dans la même scène.

Calage du modèle uniquement. Le contour patrimonial PA00110497 et l'escalier
sont repérés par les chemins OpenStreetMap 41665649 et 50505949, © les
contributeurs d'OpenStreetMap, ODbL 1.0. Les marches, le porche, l'armure
et le blason s'inspirent des vues 122, 123 et 126 (Traverse, Grande Rue).
Les cotes et la communication intérieure sont une hypothèse de visite.
"""
from math import sin, cos, pi, atan2
from random import Random
import bpy
import bmesh
from mathutils import Vector, Matrix
import logis


class Pierres:
    def __init__(self, coll, repere):
        self.coll, self.repere = coll, repere
        self.groupes = {}
        self.choix = Random(1491)
        self.mats = {}
        for o in coll.objects:
            if o.type == 'MESH':
                for mat in o.data.materials:
                    self.mats[mat.name.split(' • ')[1].split('.')[0]] = mat

    def roche(self):
        return 'Granit '+str(self.choix.choice((0, 2, 3, 3, 4, 1)))

    def bloc(self, mat, p, dim):
        x, y, z = p
        a, b, h = (d/2 for d in dim)
        self.prisme(mat, [(x-a,z-h), (x+a,z-h), (x+a,z+h), (x-a,z+h)], y-b, y+b)

    def prisme(self, mat, points, y0, y1):
        self.pont(mat, [(x,y0,z) for x,z in points], [(x,y1,z) for x,z in points])

    def pont(self, mat, a, b):
        n = len(a)
        faces = [tuple(reversed(range(n))), tuple(range(n, 2*n))]
        faces += [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
        self.forme(mat, a+b, faces)

    def forme(self, mat, points, faces):
        p, f, m = self.groupes.setdefault(self.nom, ([], [], []))
        f.extend([i+len(p) for i in face] for face in faces)
        p.extend(self.repere @ Vector(v) for v in points)
        m.extend([mat]*len(faces))

    def barre(self, mat, a, b, rayon):
        rot = (Vector(b)-Vector(a)).to_track_quat('Z','Y')
        anneau = [rot @ Vector((rayon*cos(i*pi/6),rayon*sin(i*pi/6),0)) for i in range(12)]
        self.pont(mat, [Vector(a)+u for u in anneau], [Vector(b)+u for u in anneau])

    def poser(self):
        for nom, (p,f,m) in self.groupes.items():
            mesh = bpy.data.meshes.new('V60 • Logis • '+nom)
            mesh.from_pydata(p, [], f)
            mats = list(dict.fromkeys(m))
            for mat in mats:
                mesh.materials.append(self.mats[mat])
            mesh.polygons.foreach_set('material_index', [mats.index(mat) for mat in m])
            mesh.validate()
            bm = bmesh.new()
            bm.from_mesh(mesh)
            bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
            bm.to_mesh(mesh)
            bm.free()
            mesh.update()
            o = bpy.data.objects.new(mesh.name,mesh)
            self.coll.objects.link(o)
            b = o.modifiers.new('Arêtes rodées', 'BEVEL')
            b.width = .003 if nom.startswith('Fer') else .008
            b.segments = 2
            b.limit_method = 'ANGLE'
            b.harden_normals = True


def garde(coll, repere, p):
    # Remploi du patron de l'armure intérieure, présenté face à la volée.
    modele = next(o for o in coll.objects if 'Heaumes' in o.name)
    mesh = modele.data.copy()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.x < -1.8],context='VERTS')
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    for i,m in enumerate(mesh.materials):
        if 'Fer poli' in m.name:
            fer = m.copy()
            fer.name = 'V60 • Tôle à patine ferrugineuse'
            for n in fer.node_tree.nodes:
                if n.type == 'VALTORGB':
                    for e,c in zip(n.color_ramp.elements,[(.048,.021,.014,1),(.214,.088,.038,1)]):
                        e.color = c
                if n.type == 'BSDF_PRINCIPLED':
                    n.inputs['Roughness'].default_value = .72
                    n.inputs['Metallic'].default_value = .52
            mesh.materials[i] = fer
    o = bpy.data.objects.new('V60 • Logis • L’armure du palier',mesh)
    coll.objects.link(o)
    o.matrix_world = (repere @ Matrix.Translation(p) @ Matrix.Rotation(pi/2,4,'Z')
                      @ Matrix.Translation((1.104,-4.454,0)))


def ecu(k, x,y,z):
    """Petit écu en relief, dessin simplifié d'après la vue de face."""
    k.nom = 'Fer et polychromie'
    contour = [(-.22,.23),(.22,.23),(.22,.025),(.166,-.107),(.087,-.192),(0,-.248),
               (-.087,-.192),(-.166,-.107),(-.22,.025)]
    def motif(m, xy, d):
        k.prisme(m, [(x+u,z+v) for u,v in xy], y-d, y-d+.012)
    motif('Granit 3', [(u*1.12,v*1.12) for u,v in contour],.025)
    motif('Lin', contour, .035)
    motif('Velours', [(-.22,.188),(-.22,.23),(-.177,.23),(.2,-.025),(.17,-.095)], .053)
    aile = [(0,.11),(.062,.057),(.161,.148),(.146,.053),(.099,-.012),
            (.11,-.093),(.044,-.06),(.073,-.122),(0,-.166)]
    motif('Fer noir',aile+[(-u,v) for u,v in aile[-2:0:-1]],.044)
    motif('Fer noir', [(-.05,.163),(.029,.15),(.034,.075),(.012,.026),(-.023,.094),
                       (-.039,.117),(-.089,.111)],.044)


def porche(k, u):
    # Appareillage et archivolte en vraie profondeur. La pierre des
    # piédroits fait le lien entre la face de 41 et la face intérieure.
    k.nom = 'Le cintre et ses tableaux'
    r, e, h = .604, .201, 1.785
    for sens in (-1,1):
        for j in range(8):
            w=e+(.052 if j%2 else .006)
            k.bloc(k.roche(), (u+sens*(r+w/2), .135,(j+.5)*h/8), (w,.516,h/8-.004))
        k.bloc('Granit 4',(u+sens*(r+.11),.123,h-.034),(.26,.586,.071))
        k.bloc('Granit 3',(u+sens*(r+.11),.123,.108),(.26,.568,.204))
    for j in range(17):
        t0,t1 = j*pi/17,(j+1)*pi/17
        def pol(t,d):
            return u+cos(t)*d,h+sin(t)*d
        a,b = pol(t0,r+e),pol(t1,r+e)
        face = [pol(t0+.002,r),pol(t1-.002,r),b,a]
        k.prisme('Granit 1' if j==8 else k.roche(),face,-.164 if j==8 else -.137,.398)
        k.prisme('Granit 3',[a,b,(b[0],2.616),(a[0],2.616)],.009,.362)
        k.prisme('Mortier',[pol(t0,r+.033),pol(t1,r+.033),b,a],-.121,.378)
    # Volet de chêne contre le jambage, côté intérieur, sans barre en travers.
    k.nom = 'Fer et polychromie'
    for i in range(9):
        x = u-.568-.033*i
        y = .46+.109*i
        k.bloc('Chêne' if i%2 else 'Chêne ciré',(x,y,.979),(.076,.111,1.952))
        k.barre('Fer noir',(x+.037,y-.026,.34),(x+.046,y-.026,.34),.015)
    for z in (.34,1.48):
        k.barre('Fer noir',(u-.516,.413,z),(u-.816,1.379,z),.025)
    x,y,z = u-.766,1.292,.962
    for i in range(20):
        def boucle(t):
            return x,y+.063*cos(t),z+.063*sin(t)
        k.barre('Fer noir',boucle(pi*i/10),boucle(pi*(i+1)/10),.009)
    k.barre('Fer noir',(x-.055,y,z+.061),(x+.012,y,z+.061),.012)

    k.nom = 'Granits du palier'
    # Le bord biais reprend l'angle du pavage. L'altitude du nez de
    # marche suit le côté haut des pavés pour éviter le scintillement.
    def bord(x):
        return -1.849+.3242*x
    def assise(mat,l,r,fond,bas,haut):
        k.pont(mat,[(l,bord(l),bas),(r,bord(r),bas),(r,fond,bas),(l,fond,bas)],
                   [(l,bord(l),haut),(r,bord(r),haut),(r,fond,haut),(l,fond,haut)])
    l,r = -.94,1.987
    assise('Mortier',l,r,.035,-.89,-.073)
    for i in range(7):
        p=l+i*(r-l)/7
        q=p+(r-l)/7-.004
        assise(k.roche(),p,q,-.747,-.093,-.01)
    for j in range(2):
        for i in range(6):
            k.bloc(k.roche(),(l+(i+.5)*(r-l)/6,-.552+j*.377,-.058),((r-l)/6-.004,.386,.098))
    k.bloc('Granit 3',(u,.157,-.034),(1.307,.528,.083))
    k.bloc('Mortier',(u,.157,-.142),(1.297,.517,.156))
    # Retour du talus, décroissance des assises et pierre de couronnement.
    for j in range(-1,10):
        for i in range(3):
            k.bloc(k.roche(),(-.961,-.352-i*.686,.095+j*.202),(.257,.682,.199))
    k.bloc('Granit 3',(-.965,-1.052,2.043),(.354,2.103,.112))
    for j in range(-1,2):
        for i in range(2):
            k.bloc(k.roche(),(1.992,-.274-i*.517,.115+j*.218),(.254,.514,.214))
    k.bloc('Granit 3',(1.996,-.526,.488),(.338,1.073,.108))
    k.nom = 'Fer et polychromie'
    garde(k.coll,k.repere,(-.422,-1.475,-.007))
    for j in range(13):
        k.bloc('Chêne',(-.797,-1.461,.083+j*.141),(.067,.991,.131))
    for j in (-1,1):
        k.bloc('Boiserie',(-.788,-1.461+j*.47,.918),(.075,.053,1.861))
    k.bloc('Chêne',(-.791,-1.461,1.847),(.082,1.02,.079))
    ecu(k,2.073,-.016,2.272)
    # Oriflamme vue dans la montée. Le pli est déterministe.
    k.barre('Fer noir',(-.243,.046,2.942),(-.243,-1.068,3.106),.017)
    k.barre('Fer noir',(-.243,.044,2.664),(-.243,-.54,3.02),.012)
    for i in range(8):
        for j in range(23):
            def tissu(i,j):
                return (-.243+.03*sin(.57*j+.46*i), -.416-.071*i+.034*sin(.46*j),
                        3.003+.011*i-.072*j-(.061*abs(i-4) if j==23 else 0))
            k.forme('Velours' if i in (0,1,6,7) else 'Brocart',
                    [tissu(i,j),tissu(i+1,j),tissu(i+1,j+1),tissu(i,j+1)],[(0,1,2,3)])


def balcon(k):
    # La console et la petite balustrade se lisent en contre-plongée
    # sur la vue 126. Reprendre l'axe de la croisée de l'étage supérieur.
    k.nom='La logette à trois jours'
    u,sol=.05,3.406
    for s in (-1,1):
        x=u+s*.612
        profil=[(.036,sol-.696),(-.146,sol-.68),(-.172,sol-.52),
                (-.248,sol-.451),(-.415,sol-.402),(-.489,sol-.341),
                (-.536,sol-.239),(-.558,sol-.125),(.036,sol-.125)]
        k.pont('Granit 4',[(x-.118,y,z) for y,z in profil],[(x+.118,y,z) for y,z in profil])
        k.bloc('Granit 3',(x,-.276,sol-.196),(.258,.631,.103))
    k.bloc('Granit 2',(u,-.296,sol-.078),(1.652,.739,.156))
    k.bloc('Granit 1',(u,-.311,sol-.106),(1.698,.754,.049))
    # Trois arches ajourées, et non des rainures peintes.
    portee=.454
    r=.165
    for j in range(4):
        x=u+(j-1.5)*portee
        for z,h,w in [(0,.067,.159),(.067,.033,.132),(.10,.413,.124),(.513,.047,.142)]:
            k.bloc('Granit 3' if j in (0,3) else 'Granit 2',
                    (x,-.548,sol+z+h/2),(w,.181,h))
    for j in (-1,0,1):
        x=u+j*portee
        for i in range(11):
            def arc(t):
                return x+r*cos(t),sol+.55+r*sin(t)
            p,q=arc(pi*i/11),arc(pi*(i+1)/11)
            k.prisme('Granit 2',[p,q,(q[0],sol+.784),(p[0],sol+.784)],-.641,-.455)
    for s in (-1,1):
        k.bloc('Granit 3',(u+s*.681,-.305,sol+.387),(.145,.653,.786))
        k.bloc('Granit 1',(u+s*.681,-.305,sol+.821),(.19,.712,.091))
    k.bloc('Granit 1',(u,-.552,sol+.821),(1.591,.216,.091))
    # L'étage haut n'est pas restitué. Le battant s'inscrit dans une
    # véritable feuillure fermée et protège la face intérieure du volume.
    for s in (-1,1):
        for j in range(7):
            k.bloc(k.roche(),(u+s*.498,.214,sol+(j+.5)*.272),(.192,.50,.269))
    k.bloc('Granit 4',(u,.196,sol+1.996),(1.238,.54,.186))
    k.bloc('Boiserie',(u,.453,sol+.952),(.872,.094,1.945))
    for j in range(8):
        k.bloc('Chêne',(u+(j-3.5)*.103,.411,sol+.961),(.099,.033,1.898))
    for dz in (.283,1.424):
        k.bloc('Fer noir',(u,.387,sol+dz),(.758,.021,.054))
    k.bloc('Granit 0',(u,-.012,sol+2.462),(.656,.083,.657))
    ecu(k,u,-.053,sol+2.462)



def degager(a, R):
    # L'arbre et les points des instanciers ne figurent pas dans la coupe
    # polygonale du terrain. Traiter les racines dans le repère du logis.
    inv=R.inverted()
    def dedans(p):
        x,y,z=inv @ p
        return -2.859<x<2.859 and -.04<y<7.09 and -.44<z<4.26
    racines=0
    for o in a.s.objects:
        if o.type!='MESH' or o.data.polygons or not o.data.vertices:
            continue
        if not o.name.startswith(('Estran • Jardins','Estran • Prairies','Broussailles',
                                  'Graminées','Fougères','Lierre')):
            continue
        if not any(dedans(o.matrix_world @ v.co) for v in o.data.vertices):
            continue
        copie=a.local(o.name)
        bm=bmesh.new()
        bm.from_mesh(copie.data)
        points=[v for v in bm.verts if dedans(copie.matrix_world @ v.co)]
        racines += len(points)
        bmesh.ops.delete(bm,geom=points,context='VERTS')
        bm.to_mesh(copie.data)
        bm.free()
        copie.data.update()
    arbre='Feuillu • port bas 148'
    if a.obj(arbre) is not None:
        a.retirer(arbre)
        racines+=1
    return racines


def construire(a):
    from tailler import boite, tailler
    # Coordonnées des deux arêtes relevées sur le volume de 41.
    nom = 'V41 • L06 • Pignons et assise du verger'
    z = 28.229
    p = Vector((89.4352,19.8491,z))
    q = Vector((90.7315,25.3381,z))
    X=(q-p).normalized()
    Y=Vector((-X.y,X.x,0))
    R=Matrix((X,Y,(0,0,1))).transposed().to_4x4()
    R.translation=(q+p)*.5
    def monde(p):
        return tuple(R @ Vector(p))
    u = .848
    # Adapte la restitution indépendante au nu intérieur disponible.
    # Cotes déduites de la maquette, pas de levé du logis.
    sx,sy,sz=.815,.626,.963
    base=R @ Matrix.Translation((0,1.006,0))
    T=base @ Matrix.Diagonal((sx,sy,sz,1))
    def chambre(p):
        return tuple(T @ Vector(p))
    racines=degager(a,R)
    etude = logis.construire(a.s,a.coll)
    salle=list(a.coll.objects)
    for o in salle:
        # Resserre le coffre seul et rentre le battant ouvert du cabinet
        # contre le piédroit. Le gabarit des visiteurs reste libre.
        if 'Armoires, buffet' in o.name:
            for v in o.data.vertices:
                if .912<v.co.x<1.474 and 4.222<v.co.y<4.82: v.co.x -= .043
                if v.co.x>1.95 and 2.5<v.co.y<4.35:
                    v.co.x = 2.826 + (v.co.x-2.826)*.714
        if 'Croisées et porte' in o.name:
            for v in o.data.vertices:
                if v.co.x<2.02:
                    v.co.x -= .148
        if 'Bornes et corde' in o.name:
            for v in o.data.vertices:
                if v.co.x>0:
                    v.co.x *= .934
        if o.type=='LIGHT':
            m=R @ o.matrix_basis
            m.translation=T @ o.location
            o.matrix_world=m
            o.data.energy *= .66
        else:
            o.matrix_world=T @ o.matrix_basis
    def coupe(x,y,z,dx,dy,dz):
        return boite(monde((x,y,z)),X,Y,(dx,dy,dz))
    porte=coupe(u,.149,1.194,1.268,.684,2.42)
    a.couper(nom,monde((u,.149,1.194)),X,Y,(1.268,.684,2.42))
    mur=next(o for o in salle if 'Maçonneries et joints' in o.name)
    assert tailler(mur,[porte]), "Le seuil intérieur est fermé"
    # La falaise du modèle passe à travers le logis. La coupe reste dans
    # l'épaisseur des murs et du petit soutènement en retour sur le perron.
    entailles=[(monde((0,3.528,1.597)),X,Y,(5.585,7.014,3.47)),
               (monde((.49,-.965,1.325)),X,Y,(2.843,2.102,2.801))]
    for objet in ('Versants et grève du Mont','V33 • 28 • Talus de la sente'):
        a.decoupes(objet,entailles)
    # Les dalles de rive de 59 se prolongent quelquefois au-delà du mur.
    dalle=next(o for o in salle if 'Sols en dalles et planchers' in o.name)
    tailler(dalle,[coupe(3.802,3.54,0,2.02,7.27,.58)])
    k=Pierres(a.coll,R)
    porche(k,u)
    a.couper(nom,monde((.05,.165,4.354)),X,Y,(.875,.582,1.93))
    balcon(k)
    k.poser()
    # Tracé de l'amorce de la sente w949025769 dans Atelier/voies-axes.json (59).
    approche = [(99.583,32.761,23.3596),(99.438,33.068,23.395),(99.126,33.2215,23.4544),(98.296,33.007,23.540),(97.743,32.864,23.597),
                (96.084,32.435,23.751),(95.254,32.221,23.824),(94.708,32.05,23.873),
                (94.45,31.933,23.897),(94.262,31.823,23.989)]
    # Volée existante conservée, y compris les marches balancées du coude.
    escalier=[(93.985,31.744,24.157),(93.627,31.66,24.325),(93.297,31.575,24.493),
              (92.987,31.476,24.661),(92.616,31.492,24.829),(92.405,31.561,24.914),
              (92.205,31.563,24.997),(92.056,31.449,25.079),
              (91.986,31.276,25.162),(91.96,31.071,25.244),(91.977,30.917,25.325)]
    escalier += [(92.156+i*.021-.076*max(0,1-.49*i),30.595-i*.3278,25.487+i*.1626) for i in range(15)]
    escalier += [(92.476,25.611,27.925),(92.505,25.233,28.028),
                (92.546,24.736,28.054),(92.589,24.214,28.079),
                (92.55,23.566,28.111)]
    interieur=[chambre((x,y,0)) for x,y in [(1.045,-.503),(1.415,.228),
        (1.715,1.291),(1.715,2.363),(1.746,3.383),(1.828,4.036),(1.905,4.314),
        (2.173,4.73),(2.187,5.337),(2.307,5.85),(2.247,6.634),
        (1.579,7.476),(.646,7.492)]]
    a.trajet('TI',approche+escalier+[monde((u,-1.689,-.116)),monde((u,-1.40,-.009)),
              monde((u,-.527,-.009)),monde((u,.138,.007))]+interieur,largeur=.60)
    a.vue('TI1','Les marches du logis', (92.785,26.92,28.986),
          monde((.146,-.739,1.487)),24,.54)
    a.vue('TI2','La porte et l’armure',monde((1.287,-2.948,1.289)),
          monde((.30,-.01,1.384)),17,.53)
    a.vue('TI3','Du cintre à la chambre',monde((u+.134,-.334,1.387)),
          chambre((.424,3.288,1.327)),17,.54)
    a.vue('TI4','La table du cabinet',chambre((2.47,6.623,1.31)),
          chambre((-.641,7.513,1.047)),20,.61)
    return dict(statut='Localisation identifiée, cotes, armure, logette et distribution intérieure interprétées.',
                sources=etude['sources']+['village-grande-rue_%d.jpg'%i for i in (122,123,126)],
                emprise='https://www.openstreetmap.org/way/41665649',
                escalier='https://www.openstreetmap.org/way/50505949',
                credit='© les contributeurs d’OpenStreetMap, ODbL 1.0',
                seuil_mont=monde((u,.14,.007)), adaptation_xyz=[sx,sy,sz],
                sol_mont=z, racines_retires=racines, vues=['TI1','TI2','TI3','TI4'])

