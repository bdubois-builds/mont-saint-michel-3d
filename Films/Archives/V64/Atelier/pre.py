"""V64 • Pré du jardin sud, emprise de l’allée haute P023.

Repère tourné du jardin et arase issus de Jardin-Sud, calage.py et raccords.py.
Le noyau de chaux, les dalles du couronnement et les bancs restent à leur place.
"""
from math import cos, sin, pi, ceil, hypot
from random import Random

import bmesh
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

SOL = 'Sud • Pré, quatre dégagements et deux allées'
MUR = 'Sud • Murs du palier et enclos en moellons'
# Les deux points extrêmes servent à calculer la coupe d'onglet de raccord.
RAMPE = np.array([
    (-7.76,18.10,36.64), (-4.67,17.68,38.13), (-3.23,17.49,38.41),
    (-2.56,17.39,38.58), (-.18,17.14,40.08), (1.27,17.21,40.17),
    (2.54,17.49,40.27), (5.06,18.39,40.58), (7.24,19.07,40.91),
    (12.5,18.8,41.81)])
R = np.array([[.928, .372, 0], [-.372, .928, 0], [0, 0, 1.]])
O = np.array([-6.2, -78.5, 0.])
INVERSE = np.linalg.inv(R)


def positions(o):
    t = np.asarray(o.matrix_world)
    p = np.empty((len(o.data.vertices), 3), 'f')
    o.data.vertices.foreach_get('co', p.ravel())
    return (p @ t[:3,:3].T + t[:3,3] - O) @ INVERSE


def creer(col, nom, verts, faces, mats, ids):
    m = bpy.data.meshes.new(nom)
    m.from_pydata((np.asarray(verts) @ R + O).tolist(), [], faces)
    assert not m.validate(), nom
    for mat in mats:
        m.materials.append(mat)
    m.polygons.foreach_set('material_index', np.asarray(ids, 'i'))
    m.update()
    obj = bpy.data.objects.new('V64 • Jardin sud • '+nom, m)
    col.objects.link(obj)
    return obj


def deposer(o):
    """Déposer les seuls blocs isolés du tronçon, sans couper les parements voisins."""
    m = o.data
    p = positions(o)
    bm = bmesh.new()
    bm.from_mesh(m)
    bm.verts.index_update()
    retire = []
    try:
        for v in bm.verts:
            if v.tag:
                continue
            pile = [v]
            groupe = []
            v.tag = True
            while pile:
                b = pile.pop()
                groupe.append(b)
                for e in b.link_edges:
                    voisin = e.other_vert(b)
                    if not voisin.tag:
                        voisin.tag = True
                        pile.append(voisin)
            if len(groupe) != 8:
                continue
            coins = p[[b.index for b in groupe]]
            x,y,z = coins.mean(axis=0)
            if not (RAMPE[1,0] < x < RAMPE[-2,0]):
                continue
            if abs(y - np.interp(x, *RAMPE[:,:2].T)) > .30:
                continue
            if not (34.5 < z < np.interp(x, *RAMPE[:,[0,2]].T) - .118):
                continue
            assert all('Granite' in m.materials[f.material_index].name for f in v.link_faces)
            retire.extend(groupe)
        nb = len(retire)//8
        assert nb == 785, ('Moellons reconnus', nb)
        avant = len(m.polygons)
        bmesh.ops.delete(bm, geom=retire, context='VERTS')
        bm.to_mesh(m)
        m.update()
        assert len(m.polygons) == avant - 6*nb
        return nb
    finally:
        bm.free()


def moellons(a):
    o = a.murs(MUR)
    nb = deposer(o)
    mats = [m for m in o.data.materials if 'Granite' in m.name]
    assert len(mats) >= 5
    # Lire les sections réelles après le déplacement de la V58. Les deux
    # arêtes du noyau se situent 10 cm sous les chaperons à chaque coude.
    sommets = positions(o)
    points, normals = [], []
    for u,v,z in RAMPE[1:-1]:
        q = sommets[(np.abs(sommets[:,0]-u)<.15) &
                    (np.abs(sommets[:,1]-v)<.60) &
                    (np.abs(sommets[:,2]-z+.10)<.00005)]
        assert len(q)==2, ('Noyau de la rampe',u,len(q))
        q = q[q[:,1].argsort()]
        axe = (q[1,:2]-q[0,:2])/.455
        assert .93 < np.linalg.norm(axe) < 1.08
        normals.append(axe)
        points.append((u,q[:,1].mean(),z))
    pts,n = np.array(points),np.array(normals)
    tangentes = np.diff(pts[:,:2], axis=0)
    tab = pts[:,0]
    # Les assises basses restent proches de l'horizontale. Le dévers sous les
    # chaperons est absorbé par les assises hautes et les différences de module.
    rng = Random(641107)
    lignes = np.r_[0., np.cumsum([rng.uniform(.81,1.20) for _ in range(24)])]
    lignes /= lignes[-1]
    def cote(x, h, i):
        r = lignes[i]
        f = .019*sin(2.7*x + .94*i) + .010*sin(6.5*x + 3.1*i)
        return 34.925 + 3.105*r + (h-.120-38.030)*r*r + f*sin(pi*r)
    verts,faces,ids = [], [], []
    nombre = 0
    def bloc(g, d, bas, haut):
        nonlocal nombre
        nombre += 1
        # Anneaux octogonaux, irrégularité de la peau sous la rive du chaperon.
        # La pierre traverse les changements de pente avec une coupe commune.
        bis = rng.uniform(.006,.012)
        ep = rng.uniform(.238,.245)
        mat = rng.randrange(len(mats))
        sections = [g, g+bis, d-bis, d]
        sections.extend(x for x in tab if g+.0005 < x < d-.0005 and
                        min(abs(x-q) for q in sections) > .0005)
        sections.extend(x for x in np.arange(g+.106,d-.04,.106)
                        if min(abs(x-q) for q in sections) > .011)
        depart = len(verts)
        for x in sorted(sections):
            i = min(len(tab)-2, max(0,int(np.searchsorted(tab,x))-1))
            k = (x-tab[i])/(tab[i+1]-tab[i])
            u,v,h = (1-k)*pts[i]+k*pts[i+1]
            nx,ny = (1-k)*n[i]+k*n[i+1]
            retrait = max(0.,bis-min(d-x,x-g))
            b = cote(x,h,bas) + .0047 + retrait
            t = cote(x,h,haut) - .0047 - retrait
            e = ep + rng.uniform(-.002,.002)-retrait
            c = bis*rng.uniform(.66,1.20)
            assert t-b > .047
            p = len(verts)
            for s,z in ((-e+c,b),(e-c,b),(e,b+c),(e,t-c),
                        (e-c,t),(-e+c,t),(-e,t-c),(-e,b+c)):
                verts.append((u+nx*s,v+ny*s,z))
            if p == depart:
                faces.append(tuple(range(p+7,p-1,-1)))
            else:
                for j in range(8):
                    l,r = p+j, p+(j+1)%8
                    faces.append((l-8,r-8,r,l))
        faces.append(tuple(range(p,p+8)))
        ids.extend([mat]*(len(faces)-len(ids)))
    # Blocs à deux hauteurs et rangs décalés pour rompre les joints filants.
    def rang(g,d,i):
        k = max(1, round((d-g)/rng.uniform(.296,.47)))
        bornes = [g]+[g+(j+rng.uniform(-.21,.21))*(d-g)/k for j in range(1,k)]+[d]
        for x,y in zip(bornes,bornes[1:]):
            bloc(x+.0049,y-.0049,i,i+1)
    for i in range(0,len(lignes)-1,2):
        g,d = tab[0],tab[-1]
        while d-g > 1.32:
            x = min(g+rng.uniform(.68,2.15),d-.68)
            y = x+rng.uniform(.30,.435)
            for j in (i,i+1):
                rang(g,x,j)
            bloc(x+.0049,y-.0049,i,i+2)
            g = y
        for j in (i,i+1):
            rang(g,d,j)
    m = creer(a.coll, 'Moellons de la rampe du pré', verts, faces, mats, ids)
    bm = bmesh.new()
    bm.from_mesh(m.data)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    bm.free()
    return dict(longueur_m=round(sum(hypot(*v) for v in tangentes),3),
                blocs_deposes=nb, blocs_reposes=nombre)


def lisser(o):
    m = o.data
    p = positions(o)
    # Reconnaître la grille dans le repère de la terrasse, sans dépendre
    # de l’ordre des faces ou des sommets.
    assert len(p) == 481*138
    colonnes = np.rint((p[:,0]+8.7)*480/35.9).astype(int)
    ids = np.lexsort((p[:,1],colonnes)).reshape(481,138)
    q = p[ids]
    u = q[:,0,0]
    v = q[:,:,1]
    assert np.max(np.abs(q[:,:,0]-np.linspace(-8.7,27.2,481)[:,None])) < .002
    assert np.min(np.diff(v,axis=1)) > 0
    # La lisière 119/121 appartient au même maillage que l’allée et le pré.
    ancien = v[:,119].copy()
    largeur = v[:,121]-ancien
    assert .023 < largeur.min() and largeur.max() < .09
    envelope = np.clip((u+7)/1.6,0,1)*np.clip((24.4-u)/1.8,0,1)
    def adoucir(val, sig):
        t = np.exp(-.5*(np.arange(-20,21)/sig)**2)
        return np.convolve(np.pad(val,20,mode='edge'), t/t.sum(),mode='valid')
    # Maintenir les variations à grande longueur d'onde, amortir le zigzag
    # d'une coupe à l'autre. La bande de terre s'élargit dans les creux.
    delta = np.clip(adoucir(ancien,6.3)-ancien,-.118,.118)*envelope
    w = envelope*(adoucir(largeur,3.4)+.017+.009*np.sin(u*1.8)-largeur)
    t = (v-ancien[:,None])/largeur[:,None]
    d = delta[:,None]+np.clip(t,0,1)*w[:,None]
    d *= np.clip(1.-np.maximum(ancien[:,None]-v, v-v[:,121,None])/.68,0,1)
    d[:,121:] *= np.linspace(1.,0.,17)
    assert np.min(np.diff(v+d,axis=1)) > .001
    q[:,:,1] += d
    q[:,:,2] += .0201*d
    p[ids] = q
    inv = np.asarray(o.matrix_world.inverted())
    co = (p@R+O)@inv[:3,:3].T+inv[:3,3]
    m.vertices.foreach_set('co', co.astype('f').ravel())
    # Réemployer la modulation d’usure V58 sur ce second bord du pré.
    att = m.attributes.get('Lisiere')
    if att is not None and att.domain=='POINT' and att.data_type=='FLOAT':
        poids = np.empty(len(p),'f')
        att.data.foreach_get('value',poids)
        largeur_souple = .18 + .041*np.sin(2.6*u)
        signal = np.maximum(0.,1.-np.abs(v-v[:,120,None])/largeur_souple[:,None])
        grain = np.random.default_rng(6423).uniform(.58,.93,v.shape)
        poids[ids] = np.maximum(poids[ids],signal*grain*envelope[:,None])
        att.data.foreach_set('value',poids)
    m.update()
    def courbure(y):
        return round(1000.*np.abs(np.diff(y,n=2))[45:400].mean(),3)
    mesure = dict(coupes=int(sum(envelope>0)),
                  decalage_max_mm=round(float(np.max(np.abs(d)))*1000,2),
                  seconde_difference_mm=[courbure(ancien),courbure(v[:,119])],
                  pas_min_mm=round(float(np.min(np.diff(v,axis=1)))*1000,2))
    return u,v[:,119],p,mesure


def ourlet(a):
    o = a.murs(SOL)
    u,limite,xyz,mesures = lisser(o)
    terrain = BVHTree.FromPolygons(xyz.tolist(),[tuple(f.vertices) for f in o.data.polygons])
    # Réutiliser les nuances des bouquets existants et ancrer chaque pied
    # sur la nappe modifiée. Aucune nouvelle surface ne recouvre la voie.
    mats = [bpy.data.materials.get('Sud • brin '+str(j)) for j in range(1,7)]
    graviers = [bpy.data.materials.get('Sud • sable '+str(j)) for j in range(1,5)]
    if not all(mats):
        mats = [o.data.materials[2]]*6
    if not all(graviers):
        graviers = [o.data.materials[0],o.data.materials[1]]*2
    verts,faces,ids = [], [], []
    rng = Random(6467)
    def sol(x,y):
        point = terrain.ray_cast((x,y,37.),(0,0,-1),3.)[0]
        assert point is not None, (x,y)
        return point.z
    touffes = 0
    for _ in range(4600):
        x = rng.uniform(-6.1,23.65)
        if rng.random() > .72+.16*sin(4.1*x)+.12*sin(13.8*x):
            continue
        t = rng.uniform(-.012,.035)-.238*rng.random()**2.6
        y = np.interp(x,u,limite)+t
        taille = rng.uniform(.016,.049)*(1+.22*cos(6.*x))
        touffes += 1
        for _ in range(rng.randint(3,6)):
            p = x+rng.uniform(-.018,.018)
            q = y+rng.uniform(-.015,.015)
            h = taille*rng.uniform(.63,1.16)
            z = sol(p,q)-.004
            angle = 2*pi*rng.random()
            def brin(k,l,w):
                return (p+h*l*cos(angle)-w*sin(angle),
                        q+h*l*sin(angle)+w*cos(angle), z+k*h)
            w = rng.uniform(.0012,.00265)
            n = len(verts)
            verts.extend([brin(0,0,-w),brin(0,0,w),brin(.57,.14,.67*w),
                          brin(.57,.14,-.67*w),brin(1,rng.uniform(.27,.91),0)])
            faces.extend([(n,n+1,n+2,n+3),(n+3,n+2,n+4)])
            ids.extend([rng.choice((0,1,1,1,2,2,2,3,3,4,5))]*2)
    mesures.update(touffes=touffes,brins=len(ids)//2)
    creer(a.coll,'Ourlet de graminées',verts,faces,mats,ids)
    verts,faces,ids = [], [], []
    for _ in range(2100):
        x = rng.uniform(-6.1,23.65)
        y = np.interp(x,u,limite)+.017+.319*rng.random()**2
        z = sol(x,y)
        r = rng.uniform(.003,.014)
        h = r*rng.uniform(.22,.66)
        n = len(verts)
        verts.extend([(x,y,z+h),(x,y,z-.8*r)])
        for j in range(5):
            angle = (j+rng.uniform(-.15,.15))*2*pi/5
            verts.append((x+r*cos(angle),y+.73*r*sin(angle),z-.001))
        for j in range(5):
            l,m = n+j+2,n+(j+1)%5+2
            faces.extend([(n,l,m),(n+1,m,l)])
        ids.extend([rng.randrange(4)]*10)
    creer(a.coll,'Grains de rive',verts,faces,graviers,ids)
    mesures['grains'] = len(ids)//10
    return mesures


def construire(a):
    return dict(allee=ourlet(a),rampe=moellons(a))
