"""Depuis la racine de V65, python Atelier/revue.py écrit Controle/revue.md.

Les trois fichiers de contrôle suffisent. Aucun accès à Blender ni au réseau.
"""
from collections import Counter, defaultdict
from math import dist
from pathlib import Path
import json

DOSSIER = Path('Controle')
MURET = 'Murets, terrasses et garde-corps'
# Repères des *groupes* sur les deux ouvrages conservés, en mètres monde.
# Un point de groupe n'est ni une borne de dalle ni le milieu du tronçon.
SECTEURS = {
    'Jardin haut': [(-37.6915, 33.5657, 59.0699), (-65.8105, 21.9388, 58.8543)],
    'Poulains ouest': [(-69.2641, -67.7057, 22.0151), (-68.1561, -68.4352, 22.2220),
                       (-67.0481, -69.1647, 22.4325)],
    'Poulains est': [(-49.0824, -85.7805, 26.3307)],
}
TOLERANCE = .02


def secteur(g):
    if g['type']=='proximite' and g['ouvrages']==[MURET,MURET]:
        for nom,points in SECTEURS.items():
            if any(dist(g['xyz'],p)<=TOLERANCE for p in points):
                return nom


def correspondances(avant,apres):
    # Ne pas réemployer les indices de faces après la soudure d'un maillage.
    anciens,nouveaux=defaultdict(list),defaultdict(list)
    for i,a in enumerate(avant,1):
        for j,b in enumerate(apres,1):
            if a['type']!=b['type'] or sorted(a['ouvrages'])!=sorted(b['ouvrages']):
                continue
            if dist(a['xyz'],b['xyz'])<=TOLERANCE:
                anciens[j].append(i)
                nouveaux[i].append(j)
    return {j:ids[0] for j,ids in anciens.items() if len(ids)==1 and len(nouveaux[ids[0]])==1}


def n(x,d=2):
    return f'{x:.{d}f}'.replace('.',',')


def champ(s):
    return str(s).replace('|',r'\|').replace('\n',' ')


def ligne(ref,g):
    voie=g['voie']
    lieu='—'
    if voie:
        lieu=' '.join([champ(voie['nom']),f"`{champ(voie['id'])}`",n(voie['distance_xy_m'])+' m']).strip()
    xyz=' / '.join(n(v) for v in g['xyz'])
    if g['type']=='proximite':
        mesure=f"Rives · {n(g['longueur_m'])} m · {n(g['intervalle_med_m']*100,1)} cm"
    else:
        mesure=f"Rec. · {n(g['surface_3cm_m2'],4)} / {n(g['surface_20cm_m2'],4)} m²"
    objets=' + '.join(champ(s) for s in dict.fromkeys(g['ouvrages']))
    faces=' / '.join(str(i) for i in g['faces'])
    return f'| {ref} | {lieu} | {xyz} | {mesure} | {objets} · {faces} |'


def ordre(item):
    _,g=item
    if g['type']=='proximite':
        return (0,-g['longueur_m'])
    return (1,-g['surface_3cm_m2'],-g['surface_20cm_m2'])


def rediger(avant,apres,reprises):
    def groupes(doc):
        if len(doc['groupes'])!=doc['bilan']['groupes']:
            raise ValueError('Le bilan des groupes ne correspond pas à la liste.')
        return doc['groupes']
    initial,final=groupes(avant),groupes(apres)
    liens=correspondances(initial,final)
    restant=set(range(1,len(initial)+1))-set(liens.values())
    def ref(j):
        return f'B{j:03d} · '+(f'A{liens[j]:03d}' if j in liens else '—')
    lignes=[
        '# Murets et parapets · Inventaire V65','',
        'Les groupes localisent des rives proches ou des recouvrements de couronnements. '
        'Une rencontre en angle, un parapet et son soutènement peuvent produire un signal légitime. '
        'Avant de retirer une pierre, vérifier la coupe, le cheminement et la fonction des deux ouvrages.','',
        '| Relevé | Rives proches | Recouvrements | Total | Avec voie voisine |',
        '|---|---:|---:|---:|---:|',
    ]
    for nom,tab in [('V64',initial),('V65',final)]:
        c=Counter(g['type'] for g in tab)
        lignes.append(f"| {nom} | {c['proximite']} | {c['recouvrement']} | {len(tab)} | "
                      f"{sum(bool(g['voie']) for g in tab)} |")
    lignes.extend(['',
        'Les repères A et B suivent la position du groupe dans les listes [avant](paralleles-avant.json) '
        'et [après](paralleles-apres.json), à partir de 1. Une correspondance exige le même type, '
        'les mêmes noms d’ouvrages et un seul voisin réciproque à 2 cm au plus en 3D. '
        'Un tiret peut traduire un déplacement du repère ou un changement de regroupement.','',
        'Dans `Passages.blend`, utiliser les coordonnées monde X / Y / Z en mètres. Les faces sont celles du '
        'maillage évalué de la version indiquée. Un nom unique désigne deux faces du même objet. '
        'La voie proposée et sa distance en plan servent au repérage.','',
        '- **Rives** donne la longueur cumulée des contacts puis l’intervalle médian.',
        '- **Rec.** donne les surfaces cumulées en plan pour un écart vertical de 3 cm puis de 20 cm au plus.',
        '- Les mesures par paires peuvent se superposer. Les listes à examiner placent les rives les plus longues '
        'en tête, puis les recouvrements les plus étendus à 3 cm.','',
        '## Trois portions partiellement reprises par des tablettes','',
        'Les [travaux enregistrés](reprises.json) conservent les deux murs. '
        'Le contrôle des couronnements ne sélectionne pas les nouvelles tablettes. '
        'Il peut donc relever de nouveau les mêmes rives. Les points ci-dessous identifient les secteurs '
        'et ne délimitent pas les dalles. Il reste à contrôler les extrémités et les changements de pente.','',
        '| Portion | Ouvrages sources | Longueur posée | Dalles | Largeur | Repères du secteur en V65 |',
        '|---|---|---:|---:|---:|---|'])
    tablettes=[reprises['degre']['details']['liaison'],reprises['poulains']['details']['ouest'],
               reprises['poulains']['details']['est']]
    zones=defaultdict(list)
    for j,g in enumerate(final,1):
        zones[secteur(g)].append((j,g))
    for nom,t in zip(SECTEURS,tablettes):
        sources=' + '.join(f'`{champ(s)}`' for s in t['sources'])
        largeur=' à '.join(n(w*100,1) for w in t['largeur_m'])
        refs=', '.join(f'B{j:03d}' for j,_ in zones[nom]) or '—'
        lignes.append(f"| {nom} | {sources} | {n(t['longueur_m'])} m | {t['dalles']} | {largeur} cm | {refs} |")
    # Projection sur l'axe de pose du raccord est donné dans poulains.py.
    for j,g in zones['Poulains est']:
        x,y,_=g['xyz']
        station=((x+55.39005)*.636100-(y+78.33948)*.771607)/dist((0,0),(.636100,.771607))
        ecart=station-tablettes[-1]['longueur_m']
        if ecart>.02:
            lignes.extend(['',f'À l’est, B{j:03d} se projette **{n(ecart)} m au-delà** de la fin de la tablette '
                           'sur son [axe de pose](../Atelier/poulains.py). Vérifier ce retour séparément.'])
    def liste(titre,items,precedent=False):
        lignes.extend(['',f'### {titre} ({len(items)})',''])
        if not items:
            lignes.append('Aucun groupe.')
            return
        lignes.extend(['| Repère | Voie et distance | X / Y / Z | Mesures | Ouvrages et faces |',
                       '|---|---|---|---|---|'])
        for j,g in items:
            lignes.append(ligne(f'A{j:03d}' if precedent else ref(j),g))
    liste('Repères des trois portions',[(j,g) for nom in SECTEURS for j,g in zones[nom]])
    lignes.extend(['','## Autres groupes à examiner dans la scène V65'])
    autres=sorted(zones[None],key=ordre)
    liste('Avec une voie voisine',[(j,g) for j,g in autres if g['voie']])
    liste('Sans voie attribuée',[(j,g) for j,g in autres if not g['voie']])
    lignes.extend(['','## Comparaison avec V64','',
        f'{len(liens)} groupes ont un correspondant unique. Le relevé V65 compte {len(final)-len(liens)} '
        'groupes sans correspondance unique dans V64. Une absence au relevé suivant ne suffit pas '
        'à démontrer une correction. Pour les repères ci-dessous, ouvrir `Retouches.blend`.'])
    liste('Repères V64 sans correspondance unique',[(i,initial[i-1]) for i in sorted(restant)],True)
    return '\n'.join(lignes)+'\n'


if __name__=='__main__':
    docs=[json.loads((DOSSIER/(nom+'.json')).read_text(encoding='utf-8'))
          for nom in ('paralleles-avant','paralleles-apres','reprises')]
    sortie=DOSSIER/'revue.md'
    sortie.write_text(rediger(*docs),encoding='utf-8')
    print(sortie)
