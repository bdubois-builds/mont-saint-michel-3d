"""Couvertures des tribunes romanes. Appliquer sur le maître après nef.py et toitures.py."""
import math
import bpy
import numpy as np

from nef import BASE, ORIGINE, local

NOM = 'Nef • ardoises et chéneaux des bas-côtés'
TRAVEE = 'Tripartition • arcade, tribune et fenêtre haute'
# Nu du mur de rive à u = -14, altitude extrapolée, variation longitudinale, pente
PAN = {-1: (-10.55, 89.0161, -.003355, .66986),
       1: (9.35, 88.7641, .002016, .69738)}
OUEST = -28.79
EST = {-1: -5.96, 1: -6.52}


def rive(s, u):
    return PAN[s][0] + .04 * (u + 14.)


def rampant(s, u, r):
    _, z, a, b = PAN[s]
    return z + a * (u + 14.) + b * r


def hauteur(s, u, r):
    # Garder les appuis de fenêtre (dessous à 91,315) au-dessus du raccord.
    return np.minimum(91.298, rampant(s, u, r))


def ecrire(o, pts, masque):
    mat = np.asarray(o.matrix_world.inverted())
    dest = (pts[masque] @ BASE.T + ORIGINE) @ mat[:3, :3].T + mat[:3, 3]
    if o.data.users > 1:
        o.data = o.data.copy()
    for i, xyz in zip(np.flatnonzero(masque), dest):
        o.data.vertices[int(i)].co = xyz
    o.data.update()
    return int(masque.sum())


def tribune(o):
    pts = local(o)
    u, v, z = pts.T
    s = 1 if v.mean() > 0 else -1
    # Les seules pièces concernées sont le mur du fond et le plafond de la
    # tribune. La première assise de la fenêtre commence à 91,35 m.
    retrait = s * (v - (-.317 + .008 * (u + 28.78)))
    fond = (retrait > 8.6) & (z > 87.54) & (z < 91.31)
    plafond = (np.abs(z - 91.298) < .0003) | (np.abs(z - 91.104) < .0003)
    cible = fond | (plafond & (retrait > 5.36))
    recul = np.maximum(0., 9.58 + .30 - s * (rive(s, u) + .317 - .008 * (u + 28.78)))
    v[fond] -= s * recul[fond]
    r = s * (rive(s, u) - v)
    # Sous le rampant, réduire progressivement le mur depuis le plancher.
    # Le lambris garde son épaisseur et son emboîtement côté baie.
    h = hauteur(s, u, r) - .135
    ratio = np.clip((z - 87.55) / (91.298 - 87.55), 0., 1.)
    delta = np.maximum(0., 91.298 - h) * np.where(plafond, 1., ratio)
    z[cible] -= delta[cible]
    return ecrire(o, pts, cible)


def scan_sous_toits(o):
    pts = local(o)
    u, v, z = pts.T
    change = np.zeros(len(u), bool)
    for s in PAN:
        r = s * (rive(s, u) - v)
        masque = ((u > -28.32) & (u < EST[s] - .17) & (r > .04) & (r < 4.14)
                  & (z > 88.74) & (z < 92.17))
        cible = hauteur(s, u, r) - .13
        m = masque & (z > cible)
        z[m] = cible[m]
        change |= m
    return ecrire(o, pts, change)


def appliquer():
    sc = bpy.context.scene
    if NOM in sc.objects or TRAVEE not in sc.objects:
        return {}
    materiaux = [bpy.data.materials[mat] for mat in
                 ('Village  •  Ardoises bleu foncé', 'Zinc • patine des toits')]
    sommets, faces, indices, uv = [], [], [], []
    for s in PAN:
        base = len(sommets)
        us = np.linspace(OUEST, EST[s], 25)
        # Un solin peu pentu passe sous les appuis. La rive rejoint le
        # chéneau de zinc, à l'intérieur de la balustrade des bras.
        for u in us:
            rfin = s * (rive(s, u) + .317 - .008 * (u + 28.78)) - 5.405
            rc = min(rfin - .025, (91.298 - rampant(s, u, 0.)) / PAN[s][-1])
            z0 = hauteur(s, u, .21)
            profil = [(-.005, 88.745), (.225, 88.80), (.225, z0 - .08),
                      (.21, z0), (rc, hauteur(s, u, rc)), (rfin, hauteur(s, u, rfin))]
            n = len(profil)
            for r, z in profil:
                sommets.append((u, rive(s, u) - s * r, z))
        for i in range(len(us)-1):
            for j in range(n-1):
                k = base + i*n + j
                f = [k, k+n, k+n+1, k+1]
                if s > 0:
                    f.reverse()
                indice = 0 if j >= 3 else 1
                dx, dy = materiaux[indice].get('msm_motif_metres', (1., 1.))
                faces.append(f)
                indices.append(indice)
                for p in f:
                    u, v, z = sommets[p]
                    r = s * (rive(s,u) - v)
                    uv.append(((u - OUEST) / dx, math.hypot(r, z - rampant(s,u,0.)) / dy))
    mesh = bpy.data.meshes.new(NOM)
    mesh.from_pydata((np.array(sommets) @ BASE.T + ORIGINE).tolist(), [], faces)
    for mat in materiaux:
        mesh.materials.append(mat)
    mesh.polygons.foreach_set('material_index', np.array(indices, np.int32))
    layer = mesh.uv_layers.new(name='Pentes des tribunes')
    layer.data.foreach_set('uv', np.ravel(np.array(uv, np.float32)))
    mesh.update()
    ob = bpy.data.objects.new(NOM, mesh)
    scan = sc.objects['Abbatiale']
    for col in scan.users_collection:
        col.objects.link(ob)
    compte = [tribune(o) for o in sc.objects if o.name.startswith(TRAVEE)]
    return dict(faces=len(faces), travees=len(compte), sommets_tribunes=sum(compte),
                sommets_scan=scan_sous_toits(scan))
