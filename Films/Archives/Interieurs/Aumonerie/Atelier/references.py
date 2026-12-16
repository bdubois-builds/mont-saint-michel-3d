"""Construire le registre des sources du carnet depuis Traverse/References/par-zone/abbaye."""
import csv,sys,hashlib
from pathlib import Path
D=Path(__file__).resolve().parents[1]
refs=Path(sys.argv[1])
mer=Path(sys.argv[2])
def lire(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
notes={'P01':'Porche et accès extérieur','P02':'Chapiteaux, éclairage indirect et pignon oriental',
       'P03':'Plan de la salle J','P18':'Stéréoscopie historique de la salle',
       'P23':'Retombées, badigeon et menuiseries des fenêtres',
       'P26':'Vue vers le Cellier, plinthes et cordon mural. ND 138',
       'D01':'Trame en plan, porche, pignon et Cellier',
       'D02':'Coupe des trois niveaux et seuil occidental',
       'D04':'Figure 56, profil du chapiteau et de la base',
       'E12':'Position du plein dans le mur nord et divisions des jours',
       'E22':'Vérification du nombre des travées autour du plein'}
with (D/'References.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f)
    w.writerow(['Repère','Fichier','Titre','Auteur','Licence ou droits à consulter','Source','Lien de licence','Usage','SHA-256','Chemin Git'])
    for root,sub,code in [(refs,'commons','P'),(refs,'plans','D'),(mer,'commons','E')]:
        rows=sorted((r for r in lire(root/'manifest_partie.csv') if '/'+sub+'/' in r['library_path']),key=lambda r:r['library_path'])
        if code=='E':rows=[r for r in rows if Path(r['library_path']).stem in ['merveille-exterieur_012','merveille-exterieur_022']]
        for j,r in enumerate(rows,1):
            k=root/sub/Path(r['library_path']).name
            ref=code+str(int(k.stem.split('_')[-1]) if code=='E' else j).zfill(2)
            w.writerow([ref,k.name,r['title'],r['author'],r['license'],r['page_url'],r['license_url'],
                        notes.get(ref,'Écarté après tri du fonds mixte'),sha(k),r['git_path']])

