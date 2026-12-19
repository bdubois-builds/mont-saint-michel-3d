"""Produire une carte locale, autoportante et consultable sans serveur."""
import json,csv
from pathlib import Path
D=Path(__file__).resolve().parents[1]
def lire(n):
    items=[]
    with (D/'Mesures'/n).open() as f:
        for r in csv.DictReader(f):
            items.append([*[float(r[c])for c in ('u_local','v_local','x','y','z_lidar','z_avant','z_apres','erreur_avant','erreur_apres')],int(r['bande']),r['secteur']])
    return items
a=lire('points.csv')
b=lire('carre.csv')
trace=json.load(open(D/'Mesures/emprise.json'));dessin=[r['contour']for r in trace.values()if type(r)==dict]
data=[a,b,dessin]
html=(D/'Atelier'/'fond.html').read_text().replace('/*TABLEAU*/',json.dumps(data,ensure_ascii=False,separators=(',',':')))
(D/'Relief.html').write_text(html)
print('Points, carré et contours',*map(len,data))

