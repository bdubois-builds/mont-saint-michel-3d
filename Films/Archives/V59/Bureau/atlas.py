"""Atlas de contrôle V59. Reconstruction locale sans téléchargement.

Python + numpy. Le tracé initial des courbes demande scipy, contourpy et le
nuage Occident-Mont/ign.npz, également utilisé pour le parvis. En son absence
l'atlas déjà produit peut fournir son fond vectoriel. Le HTML final est autonome.
"""
from pathlib import Path
from itertools import pairwise
import json
import re
import math

import numpy as np


B = Path(__file__).resolve().parents[1]
SORTIE = B/'Atlas.html'
LIDAR = B.parent/'Occident-Mont'/'ign.npz'


def charger(nom):
    return json.loads((B/nom).read_text(encoding='utf-8'))


def json_brut(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':'), allow_nan=False).replace('<', '\\u003c')


def nombre(x):
    return f'{x:.2f}'.rstrip('0').rstrip('.')


def trace(points, fermer=False):
    return 'M'+' '.join(nombre(x)+','+nombre(-y) for x, y in points)+('Z' if fermer else '')


def relief():
    """Isolignes du modèle de surface lissé, bâti compris. Axe Y vers le nord."""
    if not LIDAR.exists() and SORTIE.exists():
        return json.loads(SORTIE.read_text(encoding='utf-8').split('id="relief">')[1].split('</script>')[0])
    import contourpy
    from scipy import ndimage as ndi
    q = np.load(LIDAR)
    xyz = q['xyz']
    feat = q['feat']
    # Premiers retours, couche sol/bâti sans la canopée ni les données non classées.
    x, y, z = xyz[(feat[:, 1] == 1) & np.isin(feat[:, 0], [2, 6, 9])].T.astype(float)/100
    h = np.zeros((685, 709))
    np.maximum.at(h, (np.rint(2*y+342).astype(int), np.rint(2*x+354).astype(int)), z)
    ih = ndi.distance_transform_edt(h == 0, return_distances=False, return_indices=True)
    surf = ndi.gaussian_filter(h[tuple(ih)], 2.35)
    c = contourpy.contour_generator((np.arange(709)-354)/2, (np.arange(685)-342)/2, surf)
    curves = []
    for level in [7.5,10,15,20,25,30,35,40,45,50,55,60,65,70,75,80,85,90,95,100]:
        paths = []
        for p in c.lines(level):
            if len(p)<18 or np.linalg.norm(p[0]-p[-1])>.01:
                continue
            paths.append(trace(p[:-1:2], True))
        curves.append([level, ''.join(paths)])
    return curves


def extraire():
    t, r, v, p = (charger(f'Controle/{f}.json') for f in ['toits','ravalement','voies','pans'])
    axes = charger('Atelier/voies-axes.json')
    courbes = charger('Atelier/chemins.json')['revisions']
    variantes = {'w41667881':'Tour Gabriel · montée', 'w948249092':'Tour Gabriel · boucle',
                 'w1279858824':'Tour Basse · éperon'}
    assert set(variantes) <= courbes.keys()
    a = v['audit']
    b = a['contre_epreuve']
    erreurs = {j: [k,x,y,z] for k,j,x,y,z in a['hors_fenetre']}
    complements = {i: [d,dz,m] for i,d,dz,m in b['hors_axe_avec_appui']}
    rapport = {e['id']: e for e in a['releve']}
    routes = []
    cumul = 0
    for chemin in axes['voies']:
        idr = chemin['id']
        note = rapport[idr]
        pts = chemin['xyz']
        assert len(pts) == note['points'] and note['nom'] == chemin['nom'] and note['type'] == chemin['type']
        suite = []
        for j in note['hors_fenetre']:
            index = j+cumul
            k,x,y,z = erreurs[index]
            assert k == idr and math.dist(pts[j], [x,y,z]) < .01
            suite.append([j, *complements.get(index, [None,None,''])])
        cumul += len(pts)
        routes.append(dict(id=idr, name=note['nom'], type=chemin['type'], sol=chemin['surface'],
                           w=chemin['largeur'], length=note['longueur_m'], xyz=pts,
                           variante=variantes.get(idr), visite=courbes.get(idr) if idr in variantes else None,
                           ok=note['support_axe'], near=note['support_proche'],
                           three=note['support_axe_et_2_cotes'], types=note['familles'],
                           med=note['ecart_median_m'], max=note['ecart_max_m'], extra=suite))
    assert cumul == a['points'] and len(routes) == len(rapport) == 348
    assert sum(len(q['extra']) for q in routes) == len(erreurs)
    assert len(erreurs) == len(complements)+len(b['a_revoir'])
    maisons = []
    for code, note in t['details'].items():
        if not code.isdecimal():
            continue
        cle = note['source']
        data = p[cle]
        assert data['type'] == 'maison'
        # Projeter uniquement les vrais pans sur le plan et exclure les
        # masques, couvre-joints et planches d'égout de la modélisation.
        faces = []
        sommets = []
        for _, m, aire, nz, xyz in data['faces']:
            mat = data['mat'][m]
            is_zinc = mat.startswith('Zinc • patine des toits')
            if nz <= 0 or not (is_zinc or 'ardoise' in mat.lower()):
                continue
            if not is_zinc and aire < .295 * max(math.dist(x,y) for x,y in pairwise(xyz+[xyz[0]])):
                continue
            faces.append([int(is_zinc), trace([(x,y) for x,y,_ in xyz], True)])
            sommets.extend(xyz)
        assert sommets, cle
        zone = np.asarray(sommets)[:, :2]
        center = ((zone.max(axis=0)+zone.min(axis=0))/2).round(3).tolist()
        z = [round(a,2) for a in (min(q[2]for q in sommets), max(q[2]for q in sommets))]
        maisons.append(dict(id=code, name=cle[3:].strip(), paths=faces, center=center,
                            z=z, facade=r['maisons'][cle], roof=note,
                            type='reprise' if note.get('ardoises') else 'ancien' if note['pureau_V30'] else 'zinc'))
    assert len(maisons)==t['maisons']==len(r['maisons'])==76
    assert not t['maisons_sans_couverture'] and not t['zinc_sans_joints']
    assert len({o['id'] for o in maisons+routes}) == 424
    assert sum(o['ok'] for o in routes)==a['points_sur_axe']
    assert sum(len(o['extra'])>0 for o in routes)==348-a['troncons_axe_complet']
    # Relier les fiches par proximité en projection. Aucun accès supposé.
    points = np.vstack([e['xyz'] for e in routes])[:,:2]
    route = np.repeat([e['id'] for e in routes], [len(e['xyz'])for e in routes])
    for h in maisons:
        d = np.linalg.norm(points-np.asarray(h['center']),axis=1)
        h['close'] = route[d.argmin()].item()
    ref = np.asarray([e['center'] for e in maisons])
    for e in routes:
        pts = np.array(e['xyz'])[:,:2]
        d = np.min(np.linalg.norm(pts[:,None,:]-ref[None,:,:],axis=-1),axis=0)
        if d.min()<25:
            e['close'] = maisons[d.argmin()]['id']
    total = dict(nb=len(maisons), voies=len(routes), longueur=a['longueur_projetee_m'],
                 marches=a['escaliers'], nouveaux=t['maisons_ardoise_V59'],
                 zinc=t['maisons_zinc_seul'], anciens=t['maisons_ardoise_V30'],
                 ardoises=sum(m['roof'].get('ardoises',0) for m in maisons),
                 facades=r['total'], texte=r['observation'], nbVoiesAxe=a['troncons_axe_complet'],
                 nbVoiesProfil=a['troncons_profil_complet'], controles=a['points'],
                 axe=a['points_sur_axe'], profil=a['points_sur_profil'], sorties=len(erreurs),
                 appuis=len(complements), supportsHerbe=a['appuis_sur_herbe'])
    return dict(houses=maisons, roads=routes, total=total)


def produire():
    data = extraire()
    html = (B/'Bureau/atlas.html').read_text(encoding='utf-8')
    html = html.replace('@@RELIEF@@', json_brut(relief())).replace('@@DATA@@', json_brut(data))
    assert '@@' not in html
    SORTIE.parent.mkdir(exist_ok=True)
    SORTIE.write_text(html, encoding='utf-8')
    print(SORTIE, len(html), data['total'])


if __name__ == '__main__':
    produire()

