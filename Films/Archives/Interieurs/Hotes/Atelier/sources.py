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
        ('G392','Gout-1910.jpg','Salle 18, escaliers et entrée nord du bas-chœur.'),
        ('C16','Corroyer-1877.jpg','Situation de la salle K par rapport au déambulatoire.'),
        ('AP56P00514','','Notice du plan au niveau du promenoir. Voir aussi le dossier du degré nord-sud.')]:
    q=next(r for r in registre if r['Repère']==nom).copy()
    q['Usage']=usage
    q['Extrait']='Sources/'+emplacement if emplacement else ''
    q['SHA-256 extrait']=sha(p/q['Extrait']) if emplacement else ''
    rows.append(q)
photos=p.parent/'Mont-Saint-Michel/Traverse/References/photos'
images=lire(photos/'manifest.csv')
for n,usage in [(17,'Ébrasements et ouverture derrière les trois battants.'),
                (31,'Refend mince, volées de face, implantation des luminaires.'),
                (4,'Lancettes sud et tons du vitrage.'),
                (13,'Rapport entre les trois départs et les foyers jumelés.'),
                (33,'Proportions du double vaisseau et file de supports.')]:
    id=f'fondations-salle-des-hotes_{n:03d}.jpg'
    item=next(x for x in images if x['filename'].endswith('/'+id))
    src=photos/'previews/fondations-salle-des-hotes'/id
    dest=p/'Sources'/f'H{n:03d}.jpg'
    if n in (17,31):dest.write_bytes(src.read_bytes())
    rows.append({'Fonds':'Wikimedia Commons','Repère':f'H{n:03d}','Titre':item['title'],'Auteur':item['author'],
        'Droits':item['license'],'Usage':usage,'Notice':item['source_url'],'Licence':item['license_url'],
        'Chemin':str(src.relative_to(p.parent)),'SHA-256':sha(src),
        'Extrait':str(dest.relative_to(p)) if dest.exists() else '',
        'SHA-256 extrait':sha(dest) if dest.exists() else ''})
with (p/'References.csv').open('w',encoding='utf-8-sig') as f:
    wc=csv.DictWriter(f,list(rows[0]))
    wc.writeheader();wc.writerows(rows)
