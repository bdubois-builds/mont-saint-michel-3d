"""Reprise extérieure des deux pans de la nef, après bras_transept et la découpe du portail."""
import math
import bpy
import numpy as np

NOM = 'Nef • couverture d’ardoise et faîtage'
LAMBRIS = 'Nef • lames cintrées, entraits et poinçons'
OUEST, EST = -29.37, -6.27
ANGLE = math.atan2(2.96524062, 11.31600235)
C, S = math.cos(ANGLE), math.sin(ANGLE)
BASE = np.array([[C, -S, 0.], [S, C, 0.], [0., 0., 1.]])
ORIGINE = np.array([.29, .46, 0.])


def local(obj):
    co = np.empty((len(obj.data.vertices), 3), np.float32)
    obj.data.vertices.foreach_get('co', co.ravel())
    t = np.asarray(obj.matrix_world)
    return (co @ t[:3, :3].T + t[:3, 3] - ORIGINE) @ BASE


def axe(u):
    return -.6226 + .04498 * (u + 14.29)


def releve(u, d):
    return 102.5745 - .00061 * (u + 14.29) - np.where(d > 0., d * 1.2011, -d * 1.1867)


def profil(u, d):
    """Ligne des premiers retours IGN. Enveloppe de sécurité au nord du berceau."""
    toit = releve(u, d)
    # Demi-ellipse du berceau de pierre.py, majorée pour les nervures et la tête du mur ouest.
    y = d + axe(u) - (-.317 + .008 * (u + 28.78))
    largeur = 4.455 + .10 * np.clip((-u - 27.5) / .9, 0., 1.)
    dos = 96.464 + 2.94 * np.sqrt(np.maximum(0., 1. - (y / largeur)**2))
    # Raccord arrondi entre le rampant et le coyau, strictement au-dessus des deux.
    return np.maximum(96.73, .5 * (dos + toit + np.hypot(dos - toit, .1)))


def appliquer():
    scene = bpy.context.scene
    if NOM in scene.objects or LAMBRIS not in scene.objects or 'Abbatiale' not in scene.objects:
        return {}
    D = bpy.data
    scan = scene.objects['Abbatiale']
    # Les ardoises sont alignées sur le faîtage et mesurées le long du rampant.
    mats = [D.materials[n] for n in ('Village  •  Ardoises bleu foncé',
                                      'Faîtages et solins • plomb patiné',
                                      'Abbatiale  •  Granit de la façade occidentale')]
    dx, dy = mats[0]['msm_motif_metres']
    us = np.linspace(OUEST, EST, 49)
    ds = np.r_[np.linspace(-5.12, 0., 10), np.linspace(.5, 2.5, 5),
               np.linspace(2.56, 5.56, 61)]
    # Le retour au nord est plus large à la butée du pignon.
    dist = ds[None, :] - np.maximum(ds - 4.8, 0.)[None, :] * (
        .52 * np.clip((us[:, None] + 28.6) / 11., 0., 1.))
    zz = profil(us[:, None], dist)
    lignes = np.cumsum(np.hypot(np.diff(dist), np.diff(zz)), axis=1)
    lignes = np.column_stack((np.zeros(len(us)), lignes))
    lignes -= lignes[:, 9:10]
    pts, faces, indices, uv = [], [], [], []

    def face(ids, mat):
        faces.append(ids)
        indices.append(mat)
        if mat == 0:
            uv.append([((us[i // len(ds)] - OUEST) / dx, -abs(lignes.flat[i]) / dy) for i in ids])
        elif mat == 2:
            uv.append([(pts[i][1], pts[i][2]) for i in ids])
        else:
            uv.append([(pts[i][0], pts[i][1] + pts[i][2]) for i in ids])

    for i, u in enumerate(us):
        for j, d in enumerate(dist[i]):
            pts.append((u, axe(u) + d, zz[i,j]))
    n = len(ds)
    nb = len(pts)
    pts += [(x,y,z-.08) for x,y,z in pts]
    for i in range(len(us)-1):
        for j in range(n-1):
            k = i*n+j
            ids = (k,k+n,k+n+1,k+1)
            face(ids, 0)
            # Sous-face et retours en métal.
            face(tuple(v+nb for v in reversed(ids)), 1)
        for k,l in ((i*n,i*n+n), ((i+2)*n-1,(i+1)*n-1)):
            face((l,k,k+nb,l+nb), 1)
    for j in range(n-1):
        for k,l in ((j+1,j),(nb-n+j,nb-n+j+1)):
            face((l,k,k+nb,l+nb), 1)
    # Faîtage en plomb à pans rabattus.
    start = len(pts)
    for u in (OUEST, EST):
        for v,z in ((-.143,-.145),(-.045,.046),(.045,.046),(.143,-.145),(.143,-.20),(0.,-.045),(-.143,-.20)):
            pts.append((u, axe(u)+v, float(releve(u,0.))+z))
    for j in range(7):
        a,b = start+j,start+(j+1)%7
        face((a,a+7,b+7,b),1)
    face(tuple(range(start,start+7)),1)
    face(tuple(reversed(range(start+7,start+14))),1)
    # Tympan derrière les moulures du fronton, fermé contre le parement existant.
    debut = len(pts)
    for j in range(n):
        u,v,z = pts[j]
        pts.extend([(u+.012,v,z-.045),(u+.012,v,96.26)])
    for j in range(n-1):
        k=debut+2*j
        face((k,k+2,k+3,k+1),2)

    # Rabattre uniquement les bosselures du relevé qui passeraient au-dessus des ardoises.
    xyz = local(scan)
    u,v,z = xyz.T
    d = v-axe(u)
    masque = (u>OUEST)&(u<EST-.12)&(d>-5.12)&(d<5.14)&(z>96.5)&(z<103.2)
    cible = profil(u,d)-.115
    rabattre = masque & (z>cible)
    z[rabattre] = cible[rabattre]
    t = np.asarray(scan.matrix_world.inverted())
    co = ((xyz[rabattre] @ BASE.T + ORIGINE) @ t[:3,:3].T + t[:3,3])
    for i, p in zip(np.flatnonzero(rabattre),co):
        scan.data.vertices[int(i)].co=p
    scan.data.update()
    mesh = D.meshes.new(NOM)
    mesh.from_pydata((np.array(pts) @ BASE.T + ORIGINE).tolist(),[],faces)
    for m in mats:
        mesh.materials.append(m)
    mesh.polygons.foreach_set('material_index',np.array(indices,dtype=np.int32))
    layer = mesh.uv_layers.new(name='Ardoises • long du rampant')
    layer.data.foreach_set('uv',np.array([p for f in uv for p in f],np.float32).ravel())
    mesh.update()
    ob=D.objects.new(NOM,mesh)
    for col in scan.users_collection:
        col.objects.link(ob)
    return dict(faces=len(faces),sommets_scan_rabattus=int(rabattre.sum()),
                ecart_max_m=round(float(np.max(zz-releve(us[:,None],dist))),3))
