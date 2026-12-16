"""Notices des plans et des élévations. Empreintes distinctes des sources et des extraits."""
from pathlib import Path
import csv,hashlib
p=Path(__file__).resolve().parents[1]
def lire(f):
    with f.open(encoding='utf-8-sig') as s:return list(csv.DictReader(s))
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
registre=lire(p.parent/'Degre-nord-sud/References.csv')
rows=[]
for nom,emplacement,usage in [
        ('G392','Gout-1910.jpg','Extrait du plan après restauration. Coude du chevet, chambre 30′ et massif de la Roue.'),
        ('C16','Corroyer-1877.jpg','Comparaison du niveau de l’église basse et des accès méridionaux.'),
        ('AP56P00514','','Notice du plan au niveau du promenoir. Voir aussi le dossier du degré nord-sud.')]:
    q=next(r for r in registre if r['Repère']==nom).copy()
    q['Usage']=usage
    q['Extrait']='Sources/'+emplacement if emplacement else ''
    q['SHA-256 extrait']=sha(p/q['Extrait']) if emplacement else ''
    rows.append(q)
for q in lire(p.parent/'Saint-Martin/References.csv'):
    if q['emploi']!='Architecture, élévation':continue
    a='G244' if 'fig244' in q['libpath'] else 'G54'
    rows.append({'Fonds':'Gout 1910','Repère':a,'Titre':q['title'],'Auteur':q['author'],'Droits':q['license'],
        'Usage':'Étude du chevet dans la maquette de Saint-Martin.' if a=='G244' else 'Revers occidental et portes de Saint-Martin.',
        'Notice':q['page_url'],'Licence':q['license_url'],'Chemin':'Traverse/References/par-zone/'+q['libpath'],'SHA-256':q['sha256']})
with (p/'References.csv').open('w',encoding='utf-8-sig') as f:
    wc=csv.DictWriter(f,list(rows[0]))
    wc.writeheader();wc.writerows(rows)
