"""Relief des arcatures basses et frise du triforium, après arcades.py."""
from pathlib import Path
import runpy
import math
import bpy
import numpy as np

CLE = 'msm_triforium_ajoure'
# Section héritée de la moulure du remplage (Historique/Abbatiale/scripts/choeur.py).
PROFIL = np.array([(-1, 2.90), (-1, .42), (-.69, .062), (-.37, -.521),
                   (-.22, -.69), (.24, -.69), (.40, -.532), (.724, .06),
                   (1, .411), (1, 2.91)])
# Demi-trilobe. La pointe à la quatrième division sépare lobe et contre-lobe.
COURBE = np.array([(.475, -.027), (.457, .101), (.384, .224), (.285, .279),
                   (.162, .245), (.207, .400), (.202, .568), (.179, .720),
                   (.141, .827), (.081, .909), (-.006, .967)])


def _trilobe(x, signe, largeur, haut):
    depart, montee, rayon, recul = ((14.786, .177, .0124, -.233) if haut
                                     else (11.025, .324, .0185, -.252))
    # Extrusion à onglets le long des deux lobes. Chaque extrémité rejoint
    # le montant ou la nervure en clef de l'arcature existante.
    chemin = COURBE * (signe * largeur, montee) + (x, depart)
    d = np.diff(chemin, axis=0)
    normales = d[:, ::-1] * (1, -1) / np.linalg.norm(d, axis=1)[:, None]
    a = np.vstack((normales[0], normales))
    b = np.vstack((normales, normales[-1]))
    m = (a + b) / (1. + (a * b).sum(axis=1)[:, None])
    q = chemin[:, None] + m[:, None] * (rayon * PROFIL[None, :, :1])
    y = np.broadcast_to(recul + rayon * PROFIL[:, 1], q.shape[:2])
    return np.column_stack((q[..., 0].ravel(), y.ravel(), q[..., 1].ravel()))


def _socles(ob, origine, base, axes, mat):
    # Deux ressauts et un glacis octogonal autour du pied du meneau.
    profil = [(10.356, .098, .126), (10.406, .098, .126), (10.431, .080, .106),
              (10.550, .080, .106), (10.559, .094, .118), (10.581, .094, .118),
              (10.614, .070, .088), (10.667, .049, .055)]
    pts, faces = [], []
    for x in axes:
        debut = len(pts)
        for j, (z, rx, ry) in enumerate(profil):
            k = len(pts)
            for i in range(8):
                a = (i + .5) * math.pi / 4.
                pts.append((x + rx * math.cos(a), -.266 + ry * math.sin(a), z))
                if j:
                    p, q = k + i, k + (i+1) % 8
                    faces.append((p-8, q-8, q, p))
        faces.append(tuple(range(debut+7, debut-1, -1)))
        faces.append(tuple(range(k, k+8)))
    nom = 'Triforium • socles des meneaux ' + ob.name.split()[1]
    me = bpy.data.meshes.new(nom)
    me.from_pydata((np.array(pts) @ base.T + origine).tolist(), [], faces)
    me.materials.append(mat)
    me.update()
    piece = bpy.data.objects.new(nom, me)
    for col in ob.users_collection:
        col.objects.link(piece)
    piece.parent = ob
    return len(axes)


def _travee(ob, p, q):
    from arcades import _composantes, _table
    me = ob.data
    axe = q - p
    L = np.linalg.norm(axe)
    u, v = axe / L
    base = np.array(((u, -v, 0), (v, u, 0), (0, 0, 1.)))
    origine = np.r_[(p + q) / 2., 0.]
    axes = np.linspace(-(L - .674) / 2., (L - .674) / 2., 3 if L < 3.1 else 4)
    largeur = .5 * (axes[1] - axes[0])
    centres = axes[0] + largeur * (.5 + np.arange(2 * (len(axes) - 1)))

    co = _table(me.vertices, 'co', 3, np.float32)
    pts = (co - origine) @ base
    groupe, _ = _composantes(me)
    tailles = np.bincount(groupe)
    ordre = np.argsort(groupe, kind='stable')
    blocs = np.split(ordre, np.cumsum(tailles)[:-1])
    compte = [0, 0]
    lisses = 0
    cintres = 0
    change = np.zeros(len(co), bool)
    for k in np.flatnonzero(np.isin(tailles, (8, 110, 190))):
        ids = blocs[k]
        xyz = pts[ids]
        x, y, z = xyz.min(axis=0)
        X, Y, Z = xyz.max(axis=0)
        if len(ids) == 8:
            # Ouvrir seulement la bande comprise entre les deux lisses. Le
            # bandeau supérieur et le linteau de la galerie restent pleins.
            if abs(x-axes[0]) > .0001 or abs(X-axes[-1]) > .0001:
                continue
            if abs(z-14.698) < .0001 and abs(Z-15.27) < .0001:
                cible = 14.984
            elif abs(z-14.738) < .0001 and abs(Z-14.791) < .0001:
                cible = 14.715
            else:
                continue
            ids = ids[xyz[:, 2] < z + .0001]
            pts[ids, 2] = cible
            lisses += 1
        elif len(ids) == 190 and Y < -.15 and (abs(z-11.038) < .006 or abs(z-14.783) < .006):
            # Conserver les naissances et encastrer la clef dans la lisse.
            bas, cible = (14.786, 14.975) if z > 14. else (11.04, 11.358)
            pts[ids, 2] = bas + (xyz[:, 2] - bas) * (cible - bas) / (Z - bas)
            cintres += 1
        elif len(ids) == 110 and Y < -.15 and (abs(z-11.037) < .006 or abs(z-14.781) < .006):
            haut = z > 14.
            c = centres[np.argmin(abs(centres - xyz[-10:, 0].mean()))]
            signe = 1 if xyz[:10, 0].mean() > c else -1
            pts[ids] = _trilobe(c, signe, largeur, haut)
            compte[int(haut)] += 1
        else:
            continue
        change[ids] = True
    if compte != [2 * len(centres)] * 2 or lisses != 2 or cintres != 2 * len(centres):
        raise ValueError('Tracé de galerie incompatible pour ' + ob.name)
    co[change] = pts[change] @ base.T + origine
    me.vertices.foreach_set('co', co.ravel())
    me.update()
    mat = next(m for m in me.materials if m.name.startswith('Pierre ocrée du triforium'))
    return len(centres), _socles(ob, origine, base, axes, mat)


def appliquer():
    plan = Path(__file__).resolve().parents[2] / 'Historique/Abbatiale/scripts/planchoeur.py'
    P = np.array(runpy.run_path(str(plan))['P'])
    bilan = {}
    objets = [o for o in bpy.context.scene.objects if o.name.startswith('Élévation ')
              and 'grande arcade, triforium et verrière' in o.name and not o.get(CLE)]
    for ob in objets:
        i = int(ob.name.split()[1])
        n, pieds = _travee(ob, P[i], P[i+1])
        ob[CLE] = True
        bilan[ob.name] = dict(ajours_bas=n, ajours_hauts=n, socles=pieds)
    return bilan
