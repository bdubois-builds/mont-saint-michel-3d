"""Terrasse des chapelles et reprises en sous-œuvre du chevet sur Traverse révisé."""
from math import atan2, cos, sin, pi
import bpy
import numpy as np
from mathutils import Vector

NOM = 'Chevet • terrasse, balustrade et appuis des arcs-boutants'
ARC = 'Arcs-boutants • '
ANGLE = atan2(.102, .994) + .162
C, S = cos(ANGLE), sin(ANGLE)
R = np.array(((C, -S), (S, C)))
ORIGINE = np.array((-14., 26.96)) + R @ np.array((13.43, -29.4))
SOL = 90.57
# Contours des neuf chapelles dans le repère de Construction/repere.py.
# Les décrochements suivent les saillies du chevet, de la nef sud à la nef nord.
BORD = [
    (-.18,-13.95), (3.64,-13.95), (7.84,-13.95), (8.61,-13.95),
    (11.24,-13.95), (12.36,-13.65), (13.10,-14.12), (15.78,-13.88),
    (18.07,-12.42), (19.26,-9.80), (19.87,-9.87), (21.78,-9.02),
    (22.71,-7.21), (22.46,-5.21), (21.94,-3.72), (23.72,-3.34),
    (25.74,-2.76), (26.89,-1.05), (26.89,1.07), (25.74,2.76),
    (23.72,3.34), (22.15,3.78), (22.46,5.21), (22.71,7.21),
    (21.78,9.02), (19.95,9.91), (17.45,9.46), (16.72,10.33),
    (12.05,12.68), (11.12,13.17), (8.61,13.17), (7.28,13.17),
    (3.24,13.17), (-.18,13.17)
]


def profil(ob, altitude):
    """Section horizontale des quatre arêtes du fût, dans le repère local."""
    me = ob.data
    co = np.empty((len(me.vertices), 3), 'f')
    me.vertices.foreach_get('co',co.ravel())
    mat = np.asarray(ob.matrix_world)
    co = co @ mat[:3,:3].T + mat[:3,3]
    pts = (co[abs(co[:,2]-altitude)<.006,:2] - ORIGINE) @ R
    if len(pts)<3:
        raise ValueError(f'Section absente sur {ob.name} à {altitude}')
    d = pts - pts.mean(0)
    return pts[np.argsort(np.arctan2(d[:,1],d[:,0]))]


class Ouvrage:
    def __init__(self):
        self.v, self.f, self.mat = [], [], []

    def niveau(self, contour, z):
        debut = len(self.v)
        self.v.extend((*p, z) for p in contour)
        return list(range(debut,len(self.v)))

    def face(self, ids, mat=0):
        self.f.append(ids)
        self.mat.append(mat)

    def prisme(self, contour, z0, z1, mat=0, haut=1.):
        contour = np.asarray(contour)
        centre = contour.mean(0)
        bas = self.niveau(contour,z0)
        top = self.niveau(centre + haut*(contour-centre),z1)
        self.face(bas[::-1],mat)
        self.face(top,mat)
        for i in range(len(bas)):
            self.face([bas[i-1],bas[i],top[i],top[i-1]],mat)

    def barre(self, a,b,largeur,z0,z1,mat=0,debord=0.):
        t = (b-a)/np.linalg.norm(b-a)
        d = np.array((-t[1], t[0]))*largeur*.5
        a,b = a-debord*t,b+debord*t
        self.prisme([a-d,b-d,b+d,a+d],z0,z1,mat)

    def diagonale(self, a,b,haut):
        t = (b-a)/np.linalg.norm(b-a)
        d = np.array((-t[1],t[0]))*.048
        h,k = (90.84,91.65) if haut else (91.65,90.84)
        i = len(self.v)
        for dz in (-.052,.052):
            for p,z in ((a-d,h),(b-d,k),(b+d,k),(a+d,h)):
                self.v.append((*p,z+dz))
        for f in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
            self.face([i+j for j in f])


def terrasse(o):
    # Le dos du triforium est un polygone à pans de 30 degrés.
    interieur = []
    for x,y in BORD:
        if x <= 8.61:
            interieur.append((x,5.02 if y>0 else -5.02))
        else:
            a = atan2(y,x-8.61)
            r = 5.02/cos(a-round(a/(pi/6))*pi/6)
            interieur.append((8.61+r*cos(a), r*sin(a)))
    dehors,dedans = np.array(BORD),np.array(interieur)
    a,b = o.niveau(dehors,90.16),o.niveau(dedans,90.16)
    h,k = o.niveau(dehors,SOL),o.niveau(dedans,SOL)
    o.face([a[0],h[0],k[0],b[0]])
    o.face([a[-1],b[-1],k[-1],h[-1]])
    for i in range(1,len(a)):
        j = i-1
        o.face([h[j],h[i],k[i],k[j]],1)
        o.face([a[j],b[j],b[i],a[i]])
        o.face([a[j],a[i],h[i],h[j]])
        o.face([b[j],k[j],k[i],b[i]])
        # Bandeau sous la dalle et garde-corps ajouré en pierre.
        p,q = dehors[j],dehors[i]
        t = (q-p)/np.linalg.norm(q-p)
        n = np.array((-t[1],t[0]))
        o.barre(p+.12*n,q+.12*n,.5,89.92,90.26,debord=.105)
        o.barre(p,q,.36,90.31,90.49,debord=.066)
        p,q = p+.133*n,q+.133*n
        o.barre(p,q,.28,90.54,90.86,debord=.044)
        o.barre(p,q,.27,91.63,91.82,debord=.042)
        nbre = max(1,round(np.linalg.norm(q-p)/.93))
        for i in range(nbre):
            t0,t1 = i/nbre,(i+1)/nbre
            u,v = p+(q-p)*t0,p+(q-p)*t1
            o.diagonale(u,v,True)
            o.diagonale(u,v,False)
            o.barre(u-.047*t,u+.047*t,.164,90.84,91.68)
        o.barre(q-.07*t,q+.07*t,.206,90.82,91.69)


def bandeau(o):
    """Assise continue dans la fente de 4 cm entre triforium et corniche."""
    # L'intrados des voûtes s'arrête à 104,51 m. Les joues du lit de pierre
    # portent sur les 11 murs à 105,63 m et rejoignent le clair-étage à 105,67.
    interieur = [(-.23,-4.96),(9.97,-4.96),(12.37,-3.64),(13.74,-1.34),
                 (13.74,1.34),(12.37,3.64),(9.97,4.96),(-.23,4.96)]
    exterieur = [(-.23,-5.59),(10.13,-5.59),(12.84,-4.11),(14.38,-1.53),
                 (14.38,1.53),(12.84,4.11),(10.13,5.59),(-.23,5.59)]
    a,b = o.niveau(exterieur,105.59),o.niveau(interieur,105.59)
    h,k = o.niveau(exterieur,105.73),o.niveau(interieur,105.73)
    o.face([a[0],h[0],k[0],b[0]])
    o.face([a[-1],b[-1],k[-1],h[-1]])
    for i in range(1,len(a)):
        j = i-1
        o.face([h[j],h[i],k[i],k[j]])
        o.face([a[j],b[j],b[i],a[i]])
        o.face([a[j],a[i],h[i],h[j]])
        o.face([b[j],k[j],k[i],b[i]])


def socles(o,ob):
    # L'assemblage a coupé les deux appuis à des niveaux différents.
    milieu = profil(ob,91.48)
    dehors = profil(ob,93.62)
    for sect,z in ((milieu,91.48),(dehors,93.62)):
        centre = sect.mean(0)
        def dilate(k):
            return centre + (sect-centre)*k
        o.prisme(dilate(1.025),90.45,z+.022,haut=.966)
        o.prisme(dilate(1.135),90.53,90.82,haut=.962)
        o.prisme(dilate(1.077),z-.185,z+.012,haut=.946)
    # Culée radiale sous le second fût. La partie avant d'origine, si elle
    # subsiste, reste à l'extérieur du nouveau noyau pour éviter les doublons.
    t = dehors.mean(0)-milieu.mean(0)
    t /= np.linalg.norm(t)
    p = dehors.mean(0)
    long = 1.82 if ob.name.endswith(('01','02')) else 1.22
    if ob.name.endswith(('08','09','10')):
        long = 1.04
    o.barre(p-.68*t,p+(long-.048)*t,1.006,90.35,94.41)
    o.barre(p-.75*t,p+(long+.036)*t,1.14,89.90,90.58)
    o.barre(p-.69*t,p+(long+.062)*t,1.13,90.62,90.82)


def appliquer():
    scene = bpy.context.scene
    if scene.objects.get(NOM):
        return {}
    source = [scene.objects[ARC+f'{i:02d}'] for i in range(1,11) if i!=3]
    dentelle = scene.objects['Escalier de dentelle']
    m = Ouvrage()
    terrasse(m)
    bandeau(m)
    for arc in source:
        socles(m,arc)
    for h in (90.72,90.76,90.77,90.89):
        section = profil(dentelle,h)
        m.prisme(section,90.46,h+.032)
    xyz = np.array(m.v)
    xyz[:,:2] = xyz[:,:2] @ R.T+ORIGINE
    mesh = bpy.data.meshes.new(NOM)
    mesh.from_pydata(xyz.tolist(),[],m.f)
    pierre = source[0].data.materials[0]
    zinc = source[0].data.materials[2]
    for mat in (pierre,zinc):
        mesh.materials.append(mat)
    mesh.polygons.foreach_set('material_index',m.mat)
    if mesh.validate():
        raise RuntimeError('Géométrie invalide dans le chevet')
    mesh.update()
    uv = mesh.uv_layers.new(name='Assises du chevet')
    for f in mesh.polygons:
        n = f.normal
        u = n.cross(Vector((0,0,1)))
        u = u.normalized() if u.length>.001 else Vector((C,S,0))
        v = u.cross(n)
        a,b = mesh.materials[f.material_index].get('msm_motif_metres',(1.,1.))
        for i in f.loop_indices:
            co = mesh.vertices[mesh.loops[i].vertex_index].co
            uv.data[i].uv = (u.dot(co)/a,v.dot(co)/b)
    mesh.update()
    objet = bpy.data.objects.new(NOM,mesh)
    source[0].users_collection[0].objects.link(objet)
    return dict(objet=NOM,appuis=2*len(source),escalier=4,terrasse_ngf=SOL,
                bandeau_ngf=[105.59,105.73],
                balustrade_ngf=91.82,faces=len(mesh.polygons),sommets=len(mesh.vertices))
