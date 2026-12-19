"""Tableau des contrôles de détail dans le repère métrique de Blender."""
import csv, json, sys
from pathlib import Path
from collections import Counter
d=Path(sys.argv[1] if len(sys.argv)>1 else '.')/'Controle'
def lire(n):return json.loads((d/(n+'.json')).read_text())
def num(n):return '' if n is None else f'{n:.4f}'.replace('.',',')
def table(n,header,contenu):
    with (d/(n+'.csv')).open('w',newline='',encoding='utf-8-sig')as fp:
        w=csv.writer(fp,delimiter=';')
        w.writerow(header.split('|'))
        w.writerows(contenu)
r=lire('reseau-apres')
detail={(p['id'],p['station'],p['bande']):p for p in lire('details-apres')['details']}
rows=[]
for voie in r['voies']:
    for e in voie['alertes']:
        p=detail[voie['id'],e['station'],e['bande']]
        rows.append([voie['id'],voie['nom'],e['classe'],e['bande'],e['debut'],e['fin'],e['station'],
                    *map(num,p['point']),e['objet'],num(e['ecart'])])
assert len(rows)==r['bilan']['alertes']
table('reprises','Voie|Nom|Motif|Bande|Début|Fin|Station témoin|X (m)|Y (m)|Z axe (m)|Objet touché|Écart (m)',rows)
berges=lire('berges')['berges']
assert len(berges)==len(lire('limites')['limites'])
table('rives','Voie|Station|Bande|Classe|X (m)|Y (m)|Z axe (m)|Appui jusqu’à 12 m|Distance verticale (m)|Objet entre axe et sonde',
      [[r['voie'],r['station'],r['bande'],r['classe'],*map(num,r['xyz']),r['appui'],num(r['distance_m']),
        ' / '.join(sorted({q[2] for q in r['traversees']}))] for r in berges])
print(len(rows),'groupes',len(berges),'sondes de rive',Counter((r['classe'], bool(r['traversees']))for r in berges))

