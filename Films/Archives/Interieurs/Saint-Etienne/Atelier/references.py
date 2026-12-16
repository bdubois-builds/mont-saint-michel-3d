"""Rassembler les notices du fonds principal et les quatre références de la Médiathèque."""
import csv,sys,hashlib
from pathlib import Path
D=Path(__file__).resolve().parents[1]
refs=Path(sys.argv[1])
pop=Path(sys.argv[2])
def lire(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
with (D/'References.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f)
    w.writerow(['Repère','Fichier','Titre','Auteur','Licence ou droits à consulter','Source','Lien de licence','Usage','SHA-256 du fichier étudié'])
    rows=lire(refs/'manifest.csv')
    for typ,ref in [('commons','P'),('plans','D')]:
        for j,k in enumerate(sorted((refs/typ).glob('*.jpg')),1):
            r=next(z for z in rows if z['libpath'].endswith(k.name))
            w.writerow([ref+str(j).zfill(2),k.name,r['title'],r['author'],r['license'],r['page_url'],r['license_url'],
                        'Texture de la peinture et référence' if 'wce272_' in k.name else 'Référence',sha(k)])
    for i,r in enumerate((r for r in lire(pop/'records.csv') if r['ref'] in ('APMH00015002','APMH00081255','AP07R06556','APMH00173378')),1):
        k=r['ref']+'.jpg'
        w.writerow(['M%02d'%i,k,r['legend'],r['author'],'Voir notice POP',r['notice_url'],'','Étude de la structure, sans redistribution du cliché',sha((pop/k) if (pop/k).exists() else (pop/'images'/k))])
