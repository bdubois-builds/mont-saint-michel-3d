"""Inventaire des observations du parcours d’après les ressources de Traverse.

Usage : python preuves.py /chemin/vers/Traverse /dossier/sortie
Le script ne modifie pas les fichiers de la maquette, rédige un inventaire de
références et exporte les stations photographiques connues dans le repère local.
"""
import csv
import json
import os
import sys
import hashlib
import math
from pathlib import Path

# Index de lecture du manifeste. Vérifier les noms des sources lors d’un changement de version.
notes = [
('01',1545, 't117f', 'Angle de la placette', 'Porte en bois dans la maçonnerie côté gauche. Couronnement au-dessus des passants et corbeille murale.'),
('01',1546, 't119f', 'Début de la rue encaissée', 'Parement en granit irrégulier à gauche, blocs de format plus grand en pied et dernier rang brut côté jardin. Petit affleurement au pied du coude.'),
('01–02',1461, 'grande-rue_099', 'Au Pot de Cuivre, vue depuis le bas', 'Soutènement du jardin à gauche plus haut que les passants. Végétation et fleurs au-dessus. Lanterne suspendue à une potence à droite.'),
('02',1533, 't120', 'Au Pot de Cuivre', 'Moellons de taille inégale, joints creux, haut mur continu de soutènement à gauche. Pavés gris, grille carrée au sol et lanterne au-dessus de la devanture.'),
('02',1548, 't121f', 'Sous le jardin', 'Moellons avec du lichen, portail en pierre puis première volée. Pas de vue plongeante dans le jardin depuis ce point.'),
('02',1534, 't123', 'Sous la maison à pans de bois', 'Trois premières marches, un palier pavé et une nouvelle volée. À gauche, écran vert sur le mur. À droite, muret bas en bord de passage.'),
('02',1550, 't124f', 'Accès latéral aux maisons', 'Garde-corps sombre à lisses horizontales sur la droite, dans le retrait devant la façade. Pilier de pierre à gauche et panneau vitré.'),
('02',1551, 't125f', 'Contre le pignon', 'Mur de gauche haut, aux joints clairs et irréguliers. Passage latéral desservi à droite, plantes au pied du pignon.'),
('03',1552, 't127f', 'Resserrement de la rue', 'Soutènement haut à gauche puis ressaut descendant, mur sans chaperon clair continu. Surplomb à droite au-dessus de deux portes, dont une cintrée.'),
('03',1553, 't128f', 'Devant les hortensias', 'Deux marches et paliers successifs. Muret de jardin à gauche en pierres apparentes, sans bande claire continue. Fenêtre à barreaux et ouverture de soubassement à droite.'),
('03',1554, 't129f', 'Au droit du jardin', 'Ressaut du muret, blocs de granit aux arêtes usées. Hortensias derrière le mur. Grille au ras de la chaussée sur la façade opposée.'),
('03–04',1555, 't130f', 'Avant le tournant', 'Le dernier rang suit la pente du muret. Grille transversale dans le palier. À droite, descente pluviale et porte rouge.'),
('04',1536, 't131', 'Départ de la grande volée', 'À gauche, raccord sur pilier plus haut, dalles de couverture tachées de lichen. À droite, grille sous les arbres et accès rouge sous arc.'),
('05',1556, 't133f', 'Portillon du jardin', 'Double battant à lisses horizontales entre deux piliers de granit au palier. Les marches de la volée suivante sont décalées par rapport au palier.'),
('05',1537, 't134', 'Sous le dernier palier', 'À gauche, couronnement en dalles à joints transversaux, ressaut en biais, encastré sombre à lames, végétation en arrière. À droite, parement haut.'),
('05',1557, 't135f', 'Débouché au sommet', 'Dernières marches en grandes dalles jointées, surface grenue. Le couronnement gauche s’arrête sur un pilier. Grille à droite.'),
('04–05',1463, 'grande-rue_101', 'Contrechamp au jardin', 'Décroché de la couverture, joints dans les dalles et petits débords, encastré noir, portillon métallique entre piles. Dalles des marches légèrement rosées.'),
('04–05',1885, 'jardins_021', 'Plan du palier vu de haut', 'Volées voisines séparées par une seule maçonnerie, mur en baïonnette à gauche du sens montant, portillons métalliques, pelouse, yuccas et croix.'),
('04–05',1896, 'jardins_032', 'Jardin vu d’en haut', 'Gazon bordé d’un fin couronnement de granit, terrasse plantée en contrebas. Façade opposée aux huisseries rouges.'),
('04–05',344, 'divers_047', 'Raccord des couronnements', 'Face latérale sombre sous dalle inclinée jointée à la dalle de palier. Lichen en petites taches claires. L’arrière-plan est flou.'),
('04–05',341, 'divers_036', 'Vue basse sur les soutènements', 'Murets et murs d’enceinte étagés. Les traces claires sur le granit se concentrent sur les parties les plus exposées.'),
('05',1190, 't166', 'Contrechamp de la bifurcation', 'À l’angle du palier, banc de pierre contre un retour de maçonnerie et couloir séparé par un mur bas sous le grand arbre.'),
('05',1182, 't138', 'Virage vers les tours', 'À gauche un seul mur bas de moellons avec couvertine inclinée, joints et ressaut. Haut mur à droite, plaques de lichen blanc surtout en tête. Une volée de six marches après le palier.'),
('05',1189, 't164', 'Retour depuis le haut', 'Contrechamp vers le palier, emprise du muret, dalles sommitales avec joints, parement de soutènement marqué de lichen et arbre au virage.'),
('05–06',1183, 't141', 'À la séparation du passage bas', 'La voie basse poursuit vers le bâtiment et la roche. Un portillon adossé à un pilier ferme le jardin. Une arcade est visible côté mur haut.'),
('05–06',1188, 't161', 'Contrechamp depuis la voie basse', 'Rochers saillants et arcade au pied des fortifications, en face du mur de clôture. Vérification latérale, hors voie haute.'),
('06',1012, 'grand-degre_012', 'Montée du Châtelet', 'À gauche, parapet continu sur l’escalier principal. La voie plus basse a sa propre bordure et ses propres marches. Grand mur droit avec quelques végétaux en touffes.'),
('06',1442, 'grande-rue_080', 'Deux niveaux sous la porte', 'Séparation des deux niveaux par une seule maçonnerie. Paliers et joints décalés entre dalles. La voie basse à gauche garde des volées beaucoup plus courtes.'),
('06',1021, 'grand-degre_021', 'Tours du Châtelet', 'Deux tours à créneaux et porte sous arc surbaissé. Alternance de tons dans les assises des tours et lichen sur le mur bas.'),
('06',1016, 'grand-degre_016', 'À l’approche de la porte', 'Parapet haut à gauche, piédroits, arc et massifs de pierre. Pour l’aspect du granit et la mise en œuvre de l’appareil.'),
]
def main(base,out):
    stock = base/'References/par-zone'
    track = base/'Construction/Rue'
    refs = list(csv.DictReader((stock/'manifest.csv').open(encoding='utf-8-sig')))
    axis = json.loads((track/'zones/haut/axe-haut.json').read_text())
    with (base/'References/photos/manifest.csv').open(encoding='utf-8-sig') as f:
        commons = list(csv.DictReader(f))
    pano = json.loads((base/'References/rue/index.json').read_text())
    stations = {}
    coords = {}
    for p in ('vues_panoramax.json','zones/haut/vues-haut.json','zones/remparts/vues-remparts.json'):
        for m in json.loads((track/p).read_text()):
            if m['key'].startswith('t'):
                coords[m['key']] = m, p
    fields = ['capture','id','vue','s_indicatif_m','x','y','z_sol','azimut','repere','lecture','source','titre','auteur','licence','licence_url','url','date_source','chemin','sha256']
    out.mkdir(parents=True,exist_ok=True)
    with (out/'lectures-passage.csv').open('w',encoding='utf-8', newline='') as stream:
        dest = csv.DictWriter(stream, fields,lineterminator='\n')
        dest.writeheader()
        for groupe,num,key,titre,texte in notes:
            f = refs[num]
            if key not in f['library_path']:
                raise ValueError(f"Le manifeste a changé en ligne {num+2} pour {key}")
            # Rapprocher les auteurs et les licences avec les deux catalogues d’origine.
            credit = (f['author'], f['license'], f['license_url'].rstrip('/'))
            if f['source'] == 'panoramax':
                concordance = {(r['credit'], r['licence'], r['licence_url'].rstrip('/'))
                               for r in pano if r['url'] == f['page_url']}
            else:
                concordance = {(r['author'], r['license'], r['license_url'].rstrip('/'))
                               for r in commons if r['source_url'] == f['page_url'] and r['title'] == f['title']}
            if concordance != {credit}:
                raise ValueError(f"Attribution à revoir pour {key}")
            raw = (stock/f['library_path']).read_bytes()
            m,p = coords.get(key, ({},''))
            if m:
                stations[str(num)] = {'fichier': 'Traverse/Construction/Rue/'+p, 'pose': m}
                assert (m.get('pid') or m.get('photo'))[:8] in f['library_path']
            s = round(min(axis,key=lambda v:math.hypot(v["x"]-m["x"],v["y"]-m["y"]))['s']) if m and 'remparts' not in p else ''
            row = [groupe,num,key,s,*(m.get(k,'') for k in ('x','y','z','az')),titre,texte,f['source'],f['title'],f['author'],f['license'],f['license_url'],f['page_url'],(f['date_taken'][:10] if f['date_taken'][:4].isnumeric() else ''),f['git_path'],hashlib.sha256(raw).hexdigest()]
            dest.writerow(dict(zip(fields,row)))
    (out/'stations-passage.json').write_text(json.dumps(stations,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':
    main(Path(sys.argv[1]), Path(sys.argv[2]))
