"""Sources de travail du raccord. Les légendes renvoient à la notice de chaque auteur."""
from pathlib import Path
import csv,hashlib,shutil
p=Path(__file__).resolve().parents[1]
def lignes(f):
    with f.open(encoding='utf-8-sig') as s:return list(csv.DictReader(s))
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
photos=next(r/'References/photos' for r in (p.parent/'Mont-Saint-Michel/Traverse',list(p.parents)[min(3,len(p.parents)-1)]/'Traverse')
            if (r/'References/photos/manifest.csv').exists())
(p/'Sources').mkdir(exist_ok=True)
images=lignes(photos/'manifest.csv')
ancien=p.parent/'Refectoire'
ref=[x for x in lignes(ancien/'References.csv') if x['Repère'] in ['R024','R028','R029','H031']]
for q in ref:
    if q['Extrait']:
        shutil.copyfile(ancien/q['Extrait'],p/q['Extrait'])
        assert sha(p/q['Extrait'])==q['SHA-256 extrait']
shutil.copyfile(ancien/'Comparaison-H031.jpg',p/'Comparaison-H031.jpg')
for n,usage in [(29,'Allège, fûts en quinconce et dallage au bord du préau.'),
                (40,'Profil du berceau et arcatures aveugles du côté du mur.'),
                (43,'Écoinçons, frise végétale, moulures et filets.'),
                (57,'Rapport d’échelle des galeries et hauteur libre.'),
                (59,'Revers des arcades et niveau du jardin.'),
                (70,'Disposition des feuilles sculptées entre deux arcs.')]:
    nom=f'merveille-cloitre_{n:03d}.jpg'
    item=next(v for v in images if v['filename'].endswith('/'+nom))
    src=photos/'previews/merveille-cloitre'/nom
    dest=p/'Sources'/f'C{n:03d}.jpg'
    if n in (29,40,43,59):shutil.copyfile(src,dest)
    ref.append({'Fonds':'Wikimedia Commons','Repère':f'C{n:03d}','Titre':item['title'],'Auteur':item['author'],
        'Droits':item['license'],'Usage':usage,'Notice':item['source_url'],'Licence':item['license_url'],
        'Chemin':'Traverse/References/photos/'+str(src.relative_to(photos)),'SHA-256':sha(src),
        'Extrait':str(dest.relative_to(p)) if dest.exists() else '',
        'SHA-256 extrait':sha(dest) if dest.exists() else ''})
with (p/'References.csv').open('w',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,list(ref[0]))
    w.writeheader();w.writerows(ref)

