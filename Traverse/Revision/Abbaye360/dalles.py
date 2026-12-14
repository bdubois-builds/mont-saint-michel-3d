"""Recouper chaque dalle et son lit de pose au droit des murs bas du chevet."""
from pathlib import Path
import sys

import bpy
import bmesh

ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI.parents[1] / 'scripts')]
from chapelles import BAYS
from arcs_boutants import BORD

SOLS = ('Déambulatoire', 'Chapelles rayonnantes', 'Chapelle axiale')
MARQUE = 'revision_rives_chevet'
# Retrait sous les murs de 40 cm. À 24 cm il resterait des arêtes de 2 mm,
# plus courtes que le biseau de 3,4 mm. À 26 cm les chutes restent façonnables.
MARGE = .26


def _segments(poly):
    for i, p in enumerate(poly):
        yield poly[i-1], p


def _dedans(p, poly):
    return sum(1 for a,b in _segments(poly) if
               (a.imag > p.imag) != (b.imag > p.imag) and
               p.real < a.real + (p.imag-a.imag)*(b.real-a.real)/(b.imag-a.imag)) % 2


def _aire(poly):
    return sum((a.conjugate()*b).imag for a,b in _segments(poly)) / 2


def _contour():
    # Tour des neuf chapelles. Les paires latérales ont chacune un mur continu.
    points = [BAYS[1][1], BAYS[2][2], BAYS[2][-1]]
    for i in range(3,8):
        points.extend(BAYS[i][1:])
    points.extend([BAYS[8][1], BAYS[9][2]])
    axes = [complex(*p) for p in points]
    # La rive reste noyée dans les murs. Intersecter les deux parallèles à chaque angle.
    normales = [1j*(b-a)/abs(b-a) for a,b in _segments(axes)]
    contour = []
    for p, u, v in zip(axes,normales,normales[1:]+normales[:1]):
        contour.append(p + MARGE*(u+v)/(1+(u.conjugate()*v).real))
    terrasse = [complex(*p) for p in BORD]
    for a,b in _segments(contour):
        if not all(_dedans(a+(b-a)*i/40, terrasse) for i in range(41)):
            raise ValueError('La rive basse sortirait de la terrasse du chevet')
    return contour[::-1]


def _intersections(contour, rectangle):
    """Suivre les segments intérieurs. Le lit des chapelles peut se séparer en îlots."""
    premier = list(_segments(contour))
    second = list(_segments(rectangle))
    coupes = [[(0.,a), (1.,b)] for a,b in premier+second]
    for i,(a,b) in enumerate(premier):
        for j,(p,q) in enumerate(second, len(premier)):
            r,s = b-a,q-p
            det = (r.conjugate()*s).imag
            if abs(det)<1e-12:
                continue
            t = ((p-a).conjugate()*s).imag/det
            u = ((p-a).conjugate()*r).imag/det
            if 0 < t < 1 and 0 < u < 1:
                x = a+t*r
                coupes[i].append((t,x))
                coupes[j].append((u,x))
    suite = {}
    for i, coupe in enumerate(coupes):
        coupe.sort(key=lambda pt:pt[0])
        autre = rectangle if i<len(premier) else contour
        for (_,a),(_,b) in zip(coupe,coupe[1:]):
            if _dedans((a+b)*.5, autre):
                suite[a] = b
    while suite:
        debut = next(iter(suite))
        poly = [debut]
        p = suite.pop(debut)
        while p!=debut:
            poly.append(p)
            p = suite.pop(p)
        if _aire(poly) <= 0:
            raise ValueError('Contour inversé')
        yield poly


def _recouper(objet, contour):
    """Conserver les blocs entiers. Les blocs de rive héritent de la patine de leur dalle."""
    me = objet.data
    bm = bmesh.new()
    bm.from_mesh(me)
    try:
        # Historique/Abbatiale/scripts/pavement.py crée une assise puis une suite de
        # pavés à huit sommets, sans partage de sommets entre deux pierres.
        bm.verts.ensure_lookup_table()
        anciens = list(bm.verts)
        if len(anciens)%8 or len(bm.faces)*8 != len(anciens)*6:
            raise ValueError('Les dalles de cette version ont déjà été retaillées')
        bilan = dict(entieres=0, retaillees=0, exterieures=0, morceaux=0)
        retraits = []
        patine = bm.verts.layers.float["Patine"]
        for i in range(0,len(anciens),8):
            bloc = anciens[i:i+8]
            rect = [complex(v.co.x,v.co.y) for v in bloc[:4]]
            bas, haut = bloc[0].co.z, bloc[4].co.z
            if _aire(rect)<=0 or any(complex(v.co.x,v.co.y)!=rect[k%4] or
                                     v.co.z!=(haut if k>=4 else bas) for k,v in enumerate(bloc)):
                raise ValueError('Pavage non prismatique dans '+objet.name)
            morceaux = list(_intersections(contour,rect))
            if len(morceaux)==1 and set(morceaux[0])==set(rect):
                bilan['entieres'] += 1
                continue
            origine = next(iter(bloc[0].link_faces))
            if not i:
                bilan['lit_avant_m2'] = round(_aire(rect),3)
                bilan['lit_apres_m2'] = round(sum(_aire(p) for p in morceaux),3)
            elif morceaux:
                bilan['retaillees'] += 1
                bilan['morceaux'] += len(morceaux)
            else:
                bilan['exterieures'] += 1
            for poly in morceaux:
                niveaux = []
                for modele, z in ((bloc[0],bas),(bloc[4],haut)):
                    anneau = []
                    for p in poly:
                        v = bm.verts.new((p.real,p.imag,z))
                        v[patine] = modele[patine]
                        anneau.append(v)
                    niveaux.append(anneau)
                a,b = niveaux
                faces = [a[::-1], b]
                faces.extend((a[j-1],a[j],b[j],b[j-1]) for j in range(len(poly)))
                for ids in faces:
                    f = bm.faces.new(ids)
                    f.material_index = origine.material_index
                    f.smooth = origine.smooth
            retraits.extend(bloc)
        bmesh.ops.delete(bm,geom=retraits,context='VERTS')
        bm.normal_update()
        if any(not e.is_manifold for e in bm.edges):
            raise RuntimeError('Rive ouverte dans '+objet.name)
        if me.users>1:
            me = objet.data = me.copy()
        bm.to_mesh(me)
        me.update()
        objet[MARQUE] = MARGE
        return bilan
    finally:
        bm.free()


def appliquer():
    """Intervenir uniquement sur les trois sols nommés, dans leur repère local commun."""
    scene = bpy.context.scene
    contour = _contour()
    bilan = {}
    for nom in SOLS:
        objet = scene.objects.get(nom)
        if objet and not objet.get(MARQUE):
            bilan[nom] = _recouper(objet, contour)
    return bilan
