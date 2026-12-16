"""Crédits de la séquence et traçabilité des aperçus déjà présents dans le projet."""
from pathlib import Path
import csv,hashlib,shutil
p=Path(__file__).resolve().parents[1]
def lire(f):
    with f.open(encoding='utf-8-sig') as s:return list(csv.DictReader(s))
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
rows=[r for r in lire(p.parent/'Hotes/References.csv') if r['Repère'] in ('G392','C16','H031','H017','AP56P00514')]
for q in rows:
    if q['Extrait']:
        shutil.copyfile(p.parent/'Hotes'/q['Extrait'],p/q['Extrait'])
        assert sha(p/q['Extrait'])==q['SHA-256 extrait']
shutil.copyfile(p.parent/'Hotes/Comparaison-H031.jpg',p/'Comparaison-H031.jpg')
photos=next(r/'References/photos' for r in (p.parent/'Mont-Saint-Michel/Traverse',list(p.parents)[min(3,len(p.parents)-1)]/'Traverse')
            if (r/'References/photos/manifest.csv').exists())
images=lire(photos/'manifest.csv')
for n,usage in [(1,'Axe du réfectoire et rythme des entraits.'),
                (6,'Ébrasements successifs devant les jours.'),
                (24,'Mur ouest, débouché du cloître et axe des tables.'),
                (28,'Chaire de lecture et retour du mobilier.'),
                (29,'Pavement sous les deux tables centrales.'),
                (35,'Frises de terre cuite et ligne centrale.')]:
    id=f'merveille-refectoire_{n:03d}.jpg'
    item=next(x for x in images if x['filename'].endswith('/'+id))
    src=photos/'previews/merveille-refectoire'/id
    dest=p/'Sources'/f'R{n:03d}.jpg'
    if n in (24,28,29):shutil.copyfile(src,dest)
    rows.append({'Fonds':'Wikimedia Commons','Repère':f'R{n:03d}','Titre':item['title'],'Auteur':item['author'],
        'Droits':item['license'],'Usage':usage,'Notice':item['source_url'],'Licence':item['license_url'],
        'Chemin':'Traverse/References/photos/'+str(src.relative_to(photos)),'SHA-256':sha(src),
        'Extrait':str(dest.relative_to(p)) if dest.exists() else '',
        'SHA-256 extrait':sha(dest) if dest.exists() else ''})
with (p/'References.csv').open('w',encoding='utf-8-sig') as f:
    wc=csv.DictWriter(f,list(rows[0]))
    wc.writeheader();wc.writerows(rows)
