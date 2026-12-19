"""Fond indicatif des murets sur les maillages évalués de la V61.

Depuis la racine de l'étude, lancer python3 Bureau/traits.py après le
sondage des murs. Les axes des profils primitifs et les contours des
couvertines reconstruites sont exprimés en XY dans le repère du Mont.
Le tracé n'invente pas de ligne entre deux ouvrages disjoints.
"""
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path
import sys

import numpy as np

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE/'Atelier'))
from chaperons import MURETS, COURTINES, profils


def trait(p, q):
    a, b = sorted(tuple(round(float(x), 3) for x in r[:2]) for r in (p,q))
    return (a,b) if a != b else None


def segments(nom, obj):
    """Retenir les faîtes, en excluant les faces de pose et les parements."""
    v = np.asarray(obj['v'])
    if nom in (MURETS, COURTINES):
        for p in profils(v, obj['f']):
            # La seconde assise sous les courtines est la fondation extérieure.
            if nom == COURTINES and p['base'] < 0:
                continue
            yield trait(p['p'],p['q'])
        return

    def filtre(m):
        if nom.startswith('Murs • '):
            return m.endswith(' • coupes')
        if nom.startswith('V29 • Parement •'):
            return m.endswith(' • Chaperon')
        if nom in ('Saint-Pierre • Cimetière et garde-corps', 'Tour du Roy • enceinte et parapet'):
            return m.endswith('Pierre taillée')
        return nom.startswith(('Sud • Chaperons à coupe commune',
             'V57 • Jardin sud • Chaperons et joints d’angle', 'V57 • Gabriel • Couvrement de la courtine',
             'V41 • Bastion • chape du parapet', 'V42 • 05 · Parapet et couvertines'))
    mats = {i for i, m in enumerate(obj['mats']) if filtre(m)}
    if not mats:
        return
    # Les diagonales de triangulation sont communes à deux faces. Ne garder
    # que les arêtes périphériques des pans de dessus, en trois dimensions.
    bord = Counter()
    for f, mat in zip(obj['f'],obj['m']):
        if mat not in mats:
            continue
        a, b, c = v[f[:3]]
        n = np.cross(b-a,c-a)
        if n[2] <= .25*np.linalg.norm(n):
            continue
        for i,j in zip(f,f[1:]+f[:1]):
            bord[tuple(sorted((i,j)))]+=1
    for (i,j), count in bord.items():
        if count==1:
            yield trait(v[i],v[j])


def chaines(aretes):
    """Assembler sans franchir une bifurcation, une lacune ou une extrémité."""
    adj = defaultdict(set)
    for p, q in aretes:
        adj[p].add(q)
        adj[q].add(p)

    def chemin(debut,apres):
        ligne = [debut,apres]
        while True:
            adj[debut].remove(apres)
            adj[apres].remove(debut)
            if apres in sommets or len(adj[apres]) != 1:
                break
            debut,apres = apres,next(iter(adj[apres]))
            ligne.append(apres)
        return ligne

    sommets = {p for p in adj if len(adj[p]) != 2}
    for p in sorted(sommets):
        for q in sorted(adj[p]):
            if q in adj[p]:
                yield chemin(p,q)
    for p in sorted(adj):
        if adj[p]:
            yield chemin(p,min(adj[p]))


def main():
    dossier = RACINE/'Controle'
    with gzip.open(dossier/'murs.json.gz', 'rt', encoding='utf-8') as fp:
        objets = json.load(fp)
    aretes = set()
    for nom, obj in objets.items():
        aretes.update(s for s in segments(nom,obj) if s)
    lignes = list(chaines(aretes))
    assert sum(len(l)-1 for l in lignes) == len(aretes) > 0
    assert all(len(p)==2 and np.isfinite(p).all() for l in lignes for p in l)
    (dossier/'traits.json').write_text(json.dumps({'murets':lignes},separators=(',',':'),allow_nan=False),encoding='utf-8')
    print(len(lignes), 'tracés,', len(aretes), 'segments')


if __name__=='__main__':
    main()
