"""Découpage piéton de la voirie V62. Python standard, aucun accès à Blender.

Depuis Marche-V63/Livre, exécuter python3 Atelier/chemins.py. Une autre copie
du relevé V62 peut être fournie en premier argument, la destination en second.
Les titres décrivent des itinéraires. Les repères de départ et d’arrivée sont
des indications de situation, et ne constituent pas des toponymes historiques.
"""
from collections import Counter, defaultdict
from pathlib import Path
from math import atan2, degrees, dist, fsum
import json
import sys

LIVRE = Path(__file__).resolve().parent.parent
SOURCE = LIVRE.parent.parent / 'Voirie-V62/Livre/Controle/reseau-apres.json'
# L'archive autonome inclut une copie strictement identique du relevé.
if not SOURCE.is_file():
    SOURCE = LIVRE / 'Controle/reseau-apres.json'
SORTIE = LIVRE / 'Controle/chemins.json'
VITESSE = 1.35

# Chaque entier correspond à une chaîne sans choix de direction entre deux
# nœuds du graphe. Une valeur négative la parcourt en sens inverse. Les
# choix aux carrefours sont faits par rue et par pente. Les boucles sont
# franchies dans leur intégralité, sans les remonter en sens inverse.
VISITES = [
    ("L’Avancée et la Porte du Roy", [
        ("Par la barbacane de la Ville", "Cour de l’Avancée", "Boulevard de l’Avancée", (7,14,-16,-12)),
        ("Les premiers pavés de la Grande Rue", "Accès sud de l’Avancée", "Débouché de la tour Basse", (5,13,19,22,30,45)),
        ("Le passage intérieur de l’Avancée", "Boulevard de l’Avancée", "Revers de la barbacane", (17,)),
        ("Sous les murs de la barbacane", "Cour de l’Avancée", "Fond de la cour haute", (20,21,24)),
        ("Le degré de la cour", "Bas de l’Avancée", "Palier ouest", (15,)),
        ("Le long de la grève", "Au sud de l’Avancée", "Abords des Fanils", (1,-8)),
        ("La traverse au pied des murs", "Bifurcation des Fanils", "Cour haute de l’Avancée", (11,18)),
    ]),
    ("Les remparts de la ville", [
        ("Du boulevard au chemin de ronde", "Boulevard de la Porte du Roy", "Rempart sud", (-10,)),
        ("Du rempart aux Monteux", "Tour de la Liberté", "Haut de l’escalier des Monteux", (-9,-6,-2,3,36)),
        ("La saillie du rempart sud", "Pied des Monteux", "Retour vers la Porte du Roy", (4,)),
        ("L’escalier de la Liberté", "Grande Rue basse", "Terrasse de la tour de la Liberté", (-26,27,28)),
        ("Le coude de la courtine", "Terrasse de la Liberté", "Saillie du rempart est", (29,-74)),
        ("La longue montée des remparts", "Courtine de la tour Basse", "Haut du rempart nord", (75,)),
    ]),
    ("Les Fanils et la ronde abbatiale", [
        ("Le tour du moulin de Gabriel", "Porte des Fanils", "Porte du moulin de la tour Gabriel", (25,49,64)),
        ("La montée aux Poulains", "Bifurcation de la tour Gabriel", "Escalier ouest de la montée", (50,-51,53)),
        ("Le retour de la tour Gabriel", "Coude des Poulains", "Palier oriental de la tour", (56,)),
        ("Le chemin de ronde abbatial", "Haut de la montée aux Poulains", "Abords du Grand Degré", (52,57,100)),
    ]),
    ("Les terrasses du versant sud", [
        ("La traverse des Monteux", "Terrasse au-dessus de l’Avancée", "Escalier des Monteux", (31,)),
        ("Les degrés du versant sud", "Terrasse sud-ouest", "Ronde abbatiale", (32,34,37,54)),
        ("Par les terrasses vers les Pieds Rouges", "Lacet au-dessus des Fanils", "Ruelle des Pieds Rouges", (33,39,47,58,59,66)),
        ("Les marches entre les jardins", "Bas des jardins du sud", "Haut des terrasses", (35,40,43)),
        ("La traverse du jardin bas", "Coude de la terrasse ouest", "Bas des marches du jardin", (38,)),
        ("La terrasse sous la ronde", "Palier des jardins du sud", "Extrémité est de la terrasse", (44,)),
        ("Le détour du Tripot", "Versant des Monteux", "Pied de la venelle du Tripot", (48,)),
    ]),
    ("Les venelles et les escaliers du bourg", [
        ("De la Poste au cimetière", "Boulevard de la Porte du Roy", "Allée haute du cimetière", (23,41,61,73,77,85)),
        ("Des Cocus à Mal Clos", "Grande Rue", "Haut de l’escalier de la Poste", (46,-42)),
        ("La venelle et la ruelle de l’Église", "Jonction des Cocus et de Mal Clos", "Grande Rue près de l’église", (55,70,95)),
        ("La montée du Tripot", "Ruelle des Pieds Rouges", "Seuil haut de la venelle", (60,-90)),
        ("Les escaliers de la Truie qui File", "Passage des Pieds Rouges", "Chemin de ronde de la Barbacane", (63,65,69,76,87)),
        ("L’escalier du Gué", "Ruelle du Cimetière", "Ruelle des Pieds Rouges", (62,)),
        ("Du cimetière aux escaliers", "Ruelle de l’Église", "Pied de la Truie qui File", (71,72)),
    ]),
    ("Saint-Pierre et le cimetière", [
        ("Le circuit des allées du cimetière", "Côté nord du cimetière", "Abords de Saint-Pierre", (-80,-79,78,84,89,91,93)),
        ("L’allée centrale", "Allée sud", "Allée nord", (81,)),
        ("Les marches du calvaire", "Croisée des allées", "Ruelle de l’Église", (-83,82)),
        ("Le flanc de la nef", "Côté sud de Saint-Pierre", "Retour de la nef", (88,)),
        ("Le passage derrière Saint-Pierre", "Escaliers de la Truie qui File", "Passage de la maison 022", (86,96,97)),
        ("Le seuil de la maison 022", "Côté de Saint-Pierre", "Fond du passage", (94,98)),
    ]),
    ("La Grande Rue haute et les tours", [
        ("La Grande Rue jusqu’au Grand Degré", "Impasse de la tour Basse", "Départ du Grand Degré", (-68,67,109,112,116,122,-127)),
        ("Le parvis de l’église", "Haut du parvis", "Grande Rue", (111,)),
        ("L’impasse de la tour Boucle", "Grande Rue", "Pied de la tour Boucle", (113,)),
        ("Les marches du jardin en terrasse", "Terrasse au nord du parvis", "Grande Rue haute", (114,)),
        ("Du portillon à la montée de l’abbaye", "Jardin de la terrasse haute", "Virage du Grand Degré", (126,128,-123)),
    ]),
    ("Le Grand Degré et les jardins de l’abbaye", [
        ("La liaison du Tripot", "Ronde abbatiale", "Venelle du Tripot", (99,)),
        ("De la Barbacane au Châtelet", "Haut de la venelle du Tripot", "Parvis du Châtelet", (92,101,106,-125,-124,-118,-115)),
        ("Le chemin des jardins de l’ouest", "Versant nord-ouest", "Terrasse ouest des jardins", (117,-108)),
        ("Sous les murs de l’abbaye", "Bifurcation du chemin nord", "Palier du Grand Degré", (120,)),
        ("Le perron des jardins", "Seuil haut du perron", "Bas de l’escalier des jardins", (102,110)),
        ("Le balcon de l’ouest", "Pied du perron", "Extrémité ouest de la promenade", (-103,105,107)),
        ("La promenade du jardin haut", "Lacet de la promenade ouest", "Escalier du jardin haut", (104,)),
        ("Le retour du pignon", "Palier du jardin haut", "Revers du pignon", (119,121)),
    ]),
]


def graphe(voies):
    """Un arc orienté se note (identifiant source, indice départ, indice arrivée).
    Les nœuds sont les XYZ exacts de la V62. Un même XY en surplomb ne crée
    aucun lien. L'indexation de chaque sommet inclut les embranchements en T.
    """
    g = defaultdict(list)
    incidences = defaultdict(list)
    source = set()
    for k, v in voies.items():
        points = v['xyz']
        for i, p in enumerate(points):
            incidences[tuple(p)].append((k, i, i in (0, len(points)-1)))
        for i, (a,b) in enumerate(zip(points, points[1:])):
            assert a != b, (k, i)
            g[tuple(a)].append((k,i,i+1))
            g[tuple(b)].append((k,i+1,i))
            source.add((k,i))
    return g, incidences, source


def chaines(g, voies, source):
    # Ordre stable des nœuds et ordre des voies du relevé dans chaque nœud.
    choix = sorted((v for v in g if len(g[v]) != 2),
                   key=lambda v: tuple(round(c,3) for c in (v[1],v[0],v[2])))
    vus = set()
    resultat = {}
    for p in choix:
        for arc in g[p]:
            if (arc[0],min(arc[1:])) in vus:
                continue
            chaine = []
            while True:
                k,i,j = arc
                ref = (k,min(i,j))
                assert ref not in vus, ref
                vus.add(ref)
                chaine.append(arc)
                sortie = g[tuple(voies[k]['xyz'][j])]
                if len(sortie) != 2:
                    break
                arc, = (a for a in sortie if a != (k,j,i))
            resultat[len(resultat)+1] = chaine
    assert vus == source
    return resultat


def orientation(code, table):
    if code > 0:
        return table[code]
    return [(k,j,i) for k,i,j in reversed(table[-code])]


def cap(points):
    # Éviter de confondre un petit biseau du tracé avec un virage du parcours.
    a = points[0]
    for b in points[1:]:
        if dist(a[:2],b[:2]) >= .75:
            break
    return degrees(atan2(b[1]-a[1],b[0]-a[0]))


def assembler(codes, table, voies):
    xyz = []
    troncons = []
    angles = []
    for code in codes:
        arcs = orientation(code,table)
        pts = [voies[k]['xyz'][i] for k,i,j in arcs]
        k,_,j = arcs[-1]
        pts.append(voies[k]['xyz'][j])
        if xyz:
            assert xyz[-1] == pts[0], (code,xyz[-1],pts[0])
            variation = abs((cap(pts) - cap(xyz[::-1])) % 360 - 180)
            assert variation < 110, (code,variation)
            angles.append(round(variation,2))
        for k,i,j in arcs:
            a,b = voies[k]['xyz'][i],voies[k]['xyz'][j]
            if xyz:
                assert xyz[-1] == a
            else:
                xyz.append(a)
            if troncons and troncons[-1]['id']==k and troncons[-1]['fin']==i:
                troncons[-1]['fin']=j
            else:
                troncons.append(dict(id=k,debut=i,fin=j))
            xyz.append(b)
    return xyz,troncons,angles


def verifier(plans, voies, source, g):
    """Seconde lecture indépendante, à partir des seuls indices de la livraison."""
    passes = Counter()
    bornes = Counter()
    for p in plans:
        attendu = []
        for t in p['troncons']:
            k,i,j = t['id'],t['debut'],t['fin']
            pas = 1 if j>i else -1
            s = voies[k]['xyz']
            for a in range(i,j,pas):
                passes[k,min(a,a+pas)] += 1
                if not attendu:
                    attendu.append(s[a])
                assert attendu[-1] == s[a]
                attendu.append(s[a+pas])
        assert attendu == p['xyz']
        bornes.update([tuple(attendu[0]),tuple(attendu[-1])])
    assert set(passes)==source
    assert all(n==1 for n in passes.values())
    impairs = {n for n in g if len(g[n])%2}
    # Chaque sommet impair nécessite une extrémité. Deux extrémités par plan.
    assert bornes == Counter(impairs), 'Les parcours ne réalisent pas le minimum'
    return dict(aretes_source=len(source),aretes_couvertes=len(passes),
                aretes_repetees=0,aretes_omises=0,sommets_impairs=len(impairs),
                minimum_plans=len(impairs)//2)


def construire(data):
    voies = {r['id']:r for r in data['voies']}
    assert len(voies)==len(data['voies'])==348
    g,incidences,source = graphe(voies)
    table = chaines(g,voies,source)
    plans = []
    for chapitre,(secteur,visites) in enumerate(VISITES,1):
        for titre,depart,arrivee,codes in visites:
            xyz,troncons,angles = assembler(codes,table,voies)
            axes = [t['id'] for t in troncons]
            noms = list(dict.fromkeys(voies[k]['nom'] for k in axes if voies[k]['nom']))
            l = fsum(dist(a[:2],b[:2]) for a,b in zip(xyz,xyz[1:]))
            dev = fsum(dist(a,b) for a,b in zip(xyz,xyz[1:]))
            plans.append(dict(id=f'P{len(plans)+1:03d}',titre=titre,secteur=secteur,
                chapitre=chapitre,depart=depart,arrivee=arrivee,axes=axes,noms=noms,
                troncons=troncons,xyz=xyz,longueur_m=round(l,6),developpe_m=round(dev,6),
                duree_s=round(l/VITESSE,6),denivele_m=round(xyz[-1][2]-xyz[0][2],5),
                angles_aux_bifurcations_deg=angles))
    controles = verifier(plans,voies,source,g)
    total = fsum(q['longueur_m'] for q in plans)
    joints = [v for v in incidences.values() if len(v)>1]
    t = sum(0<sum(e for k,i,e in v)<len(v) for v in joints)
    bilan = dict(plans=len(plans),chapitres=len(VISITES),axes=len(voies),
        longueur_m=round(total,4),duree_s=round(total/VITESSE,4),vitesse_m_s=VITESSE,
        developpe_m=round(fsum(q['developpe_m'] for q in plans),4),
        troncons=sum(len(p['troncons']) for p in plans),noeuds=len(g),raccords=len(joints),
        embranchements=t,chaines=len(table),points_exportes=sum(len(p['xyz']) for p in plans),
        angle_max_aux_bifurcations_deg=max(a for p in plans for a in p['angles_aux_bifurcations_deg']),
        **controles)
    return dict(plans=plans,bilan=bilan,licence=data['licence'],
        methode="La visite conserve les sommets XYZ des axes V62 au sol. Les indices début et fin de chaque tronçon sont inclusifs, à partir de zéro. Une suite décroissante indique la marche en sens inverse. Les distances de marche et durées utilisent la projection horizontale. Le développé inclut le dénivelé. Les changements de direction aux bifurcations sont évalués sur environ 75 cm. Les coudes internes des voies sont conservés. Chaque plan est indépendant et requiert une coupe avant le suivant.")


if __name__ == '__main__':
    entree = Path(sys.argv[1]) if len(sys.argv)>1 else SOURCE
    cible = Path(sys.argv[2]) if len(sys.argv)>2 else SORTIE
    visite = construire(json.loads(entree.read_text(encoding='utf8')))
    cible.write_text(json.dumps(visite,ensure_ascii=False,allow_nan=False,separators=(',',':'))+'\n',
                      encoding='utf8')
    print(visite['bilan'])
