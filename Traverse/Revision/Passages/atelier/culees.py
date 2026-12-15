"""Joue sud-est de l'escalier de Dentelle sous E03.

La souche et l'éperon suivent les sections du relevé Drones-Center de 2022.
Le dessin du petit pinacle et des deux gâbles est restitué à partir de la
photographie d'AlSepPhoenix. Les cours de pierre et le feuillage sont interprétés.
À exécuter sur une copie de Traverse-Pinacles, avant l'accord des teintes.
"""
from math import radians

import bpy
import bmesh
import numpy as np
from mathutils import Vector as V
from taille import Taille, Z, vect, eventail


NOM = "Chevet • éperon et gâble de la Dentelle"
MASQUE = "Dentelle • joue sud-est"
TOUR = "Escalier de dentelle"
SOMMET = "Pinacle • E03"
P = V((22.030, -6.65648, 0.))
A = radians(12.14638)
U = vect(A-radians(72.))
W = Z.cross(U)


def masquer(ob):
    """Réserver le seul morceau du scan qui réapparaît au sud du fût."""
    m = ob.data
    n = len(m.polygons)
    a = np.empty(n, dtype=bool)
    centres = np.empty((n, 3), dtype='f')
    m.polygons.foreach_get('center', centres.ravel())
    m.attributes['Chœur'].data.foreach_get('value', a)
    uv = (centres[:, :2] - P[:2]) @ np.array([U[:2], W[:2]]).T
    u, w = uv.T
    z = centres[:, 2]
    retrait = ~a & (1.00 < u) & (u < 2.15) & (np.abs(w) < .70) & (z > 93.) & (z < 98.3)
    if retrait.sum() != 526:
        raise ValueError(f"Masque inattendu sous E03, {int(retrait.sum())} faces")
    m.attributes.new(MASQUE, 'BOOLEAN', 'FACE').data.foreach_set('value', retrait)
    m.attributes['Chœur'].data.foreach_set('value', a | retrait)
    m.update()
    return int(retrait.sum())


def souche(ob):
    """Conserver l'escalier et son palier. Changer son dernier volume fermé."""
    m = ob.data
    if len(m.vertices) != 5480 or m.users != 1:
        raise ValueError("Le fût de l'escalier ne correspond pas à Traverse-Pinacles")
    deb = 5416
    ancien = np.array([v.co[:] for v in m.vertices])
    hauteur = [90.72, 93.40, 94.01, 101.81, 102.28, 102.30016, 102.322, 102.33712]
    assert np.allclose(ancien[deb:, 2], np.repeat(hauteur, 8), atol=.002)
    assert np.linalg.norm(ancien[deb:, :2].mean(0)-P[:2]) < .025

    # Quartiers successifs. Aux retours d'angle subsiste un très léger chanfrein.
    profil = [
        (90.46,1.557), (90.63,1.557), (90.741,1.526), (91.92,1.491),
        (91.954,1.528), (92.031,1.528), (92.114,1.472),
        (93.655,1.463), (93.681,1.525), (93.762,1.529),
        (93.808,1.558), (93.877,1.558), (94.022,1.422),
        (96.538,1.405), (96.583,1.448), (96.631,1.497),
        (96.709,1.497), (96.773,1.42), (96.841,1.4),
        (101.965,1.399), (102.011,1.412), (102.127,1.484),
        (102.208,1.484), (102.241,1.432), (102.299,1.412)
    ]
    lits = [profil[0]]
    for (z0,r0), (z1,r1) in zip(profil, profil[1:]):
        n = max(1, round((z1-z0)/.405))
        for j in range(1, n):
            z = z0+(z1-z0)*j/n
            r = r0+(r1-r0)*j/n
            lits.extend([(z-.007,r), (z-.001,r-.009), (z+.003,r-.009), (z+.008,r)])
        lits.append((z1,r1))
    g = Taille()
    g.fût(P, A, lits, n=5, chanfrein=.012)
    bm = bmesh.new()
    try:
        bm.from_mesh(m)
        bm.verts.ensure_lookup_table()
        selection = [bm.verts[i] for i in range(deb, len(m.vertices))]
        assert all(e.other_vert(v).index >= deb for v in selection for e in v.link_edges)
        compte = len(bm.faces)
        bmesh.ops.delete(bm, geom=selection, context='VERTS')
        retirees = compte-len(bm.faces)
        assert retirees == 58
        verts = [bm.verts.new(pt) for pt in g.v]
        faces = [bm.faces.new([verts[i] for i in f]) for f in g.f]
        bm.normal_update()
        uv = bm.loops.layers.uv.active
        for face in faces:
            normale = face.normal
            v = Z.cross(normale)
            if v.length < .005:
                v = V((1.,0.,0.))
            v.normalize()
            t = normale.cross(v)
            for l in face.loops:
                l[uv].uv = (l.vert.co.dot(v), l.vert.co.dot(t))
        assert all(e.is_manifold and e.is_contiguous for v in verts for e in v.link_edges)
        bm.to_mesh(m)
    finally:
        bm.free()
    m.update()
    # Vérifier explicitement les coordonnées des marches et du garde-corps.
    apres = np.array([v.co[:] for v in m.vertices])
    assert np.array_equal(apres[:deb], ancien[:deb])
    return dict(ancien_octogone=retirees, pans=5, faces=len(g.f),
                autres_sommets_inchanges=deb, cotes=[profil[0][0], profil[-1][0]])


def eperon(g):
    """Profil en saillie, petite aiguille au pied et gâble engagé sur le pan coupé."""
    def pierre(profil):
        sections = []
        for z, avant, cote, fond in profil:
            sections.append([P+U*d+W*x+Z*z for d,x in [
                (fond,-cote*.932), (fond+.025,-cote), (avant-.025,-cote),
                (avant,-cote+.028), (avant,cote-.028), (avant-.025,cote),
                (fond+.025,cote), (fond,cote*.932)]])
        g.bloc(sections)

    # Dé du contrefort. La face à 1,53 m de l'axe de la tour est accolée
    # au pan coupé. Une petite pyramide se détache de cette face en dessous.
    pierre([
        (90.473,1.572,.56,.695), (91.90,1.555,.54,.695),
        (91.966,1.616,.597,.695), (92.041,1.616,.597,.695),
        (92.121,1.536,.54,.695), (93.702,1.524,.54,.695),
        (93.741,1.583,.603,.695), (93.829,1.588,.606,.695),
        (93.891,1.544,.556,.695), (94.045,1.51,.53,.695),
        (95.991,1.511,.53,.695), (96.137,1.55,.566,.695),
        (96.365,1.548,.575,.695), (96.427,1.506,.536,.695),
        (96.851,1.462,.484,.695), (97.548,1.423,.392,.695),
        (98.841,1.415,.098,.855), (99.391,1.388,.046,.921)
    ])
    a = A-radians(72.)
    q = P+U*1.735+W*.022
    g.fût(q,a,[
        (90.469,.426), (91.826,.404), (91.921,.444), (91.972,.469),
        (92.047,.469), (92.116,.397), (92.746,.261),
        (93.367,.196), (94.281,.118), (95.201,.055)],4,0,.039)
    g.fleuron(q,a,95.46,.299)
    for d in eventail(a):
        for z,r in ((92.455,.322), (92.949,.224), (93.416,.181),
                    (93.996,.129), (94.615,.086)):
            g.feuille(q+d*r+Z*z, d, .114)
        g.flanc(q,d,92.092,.235,.897,.205)
    # Gâbles adossés au sud sur la photographie. Les nervures sont des
    # volumes fermés, les ouvertures entre les contreforts restent libres.
    for signe in (-1,1):
        p = P+U*1.491+W*(signe*.484)
        g.fût(p,a,[(93.74,.063),(93.98,.084),(94.089,.061),
                   (95.94,.059),(96.12,.086),(96.236,.095),(96.326,.077),
                   (96.789,.091),(97.041,.064),(97.3,.033)],6,2,0)
        g.fleuron(p,a,97.526,.272)
        for h in (96.397,96.771,97.044):
            g.feuille(p+W*(signe*.069)+Z*h, W*signe, .093)
    g.flanc(P,U,95.962,.512,1.904,1.513)
    # Tige moulurée du gâble et ses dernières crosses à la pointe.
    p = P+U*1.387
    g.fût(p,a,[(96.44,.171),(97.036,.153),(97.599,.11),
               (98.282,.105),(99.293,.062),(100.186,.026)],4,0,.047)
    g.fleuron(p,a,100.443,.302)
    for d in (W,-W,U):
        for h,r in ((97.987,.097),(98.608,.078),(99.151,.066),(99.672,.048)):
            g.feuille(p+d*r+Z*h,d,.115)


def appliquer():
    s = bpy.context.scene
    if s.objects.get(NOM):
        raise ValueError("La joue de l'escalier est déjà en place.")
    pile = s.objects[TOUR]
    tete = s.objects[SOMMET]
    materiaux = [slot.material for slot in tete.material_slots]
    assert len(materiaux) == 4
    masque = masquer(s.objects['Abbatiale'])
    base = souche(pile)
    g = Taille()
    eperon(g)
    o = g.enregistrer(pile.users_collection[0], NOM, materiaux)
    o['Source'] = "Dentelle E03. Drones-Center 2022. Relief et gâbles interprétés d'après AlSepPhoenix."
    bpy.context.view_layer.update()
    return dict(objet=o.name, faces_masquees=masque, support=base, volumes=len(g.debuts),
                faces=len(g.f), crochets=g.crochets)
