"""Fonds figurés et bibliographie employés pour tracer les accès aux deux étages."""
import csv
from pathlib import Path
p=Path(__file__).resolve().parents[1]
def lire(n):
    with (p.parent/n/'References.csv').open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
base=lire('Degre-nord-sud')
usages={'AP56P00514':'Niveau du promenoir après restauration. Position relative des salles.',
        'APMH00081269':'Escalier distinct au promenoir vers l’Aquilon. Contrôle des deux itinéraires.',
        'G388':'Départ du Cellier dans le massif nord-ouest, vers l’escalier à vis. Extrait bas.jpg.',
        'G392':'Sortie orientale du promenoir, palier sud des Chevaliers et angle nord-ouest. Extrait haut.jpg.',
        'C15':'Position relative des deux salles basses et du retour ouest.',
        'C16':'Implantation des circulations au niveau des Chevaliers.'}
l=[]
for r in base:
    k=r['Repère']
    if k in usages:r['Usage']=usages[k];l.append(r)
for r in lire('Cellier'):
    if r['Repère'] not in ('D03','D04'):continue
    t=r['Repère']=='D03'
    a={'Fonds':'Corroyer 1877' if t else 'Gout 1910','Repère':'C155' if t else 'G303',
       'Titre':r['Titre'],'Auteur':r['Auteur ou fonds'],'Droits':r['Droits'],'Notice':r['Source'],'Licence':r['Lien de licence'],
       'Usage':'L’escalier dans l’épaisseur du mur relie le Cellier aux Chevaliers.' if t else 'Plan du Cellier, amorce en biais et disposition des piles.',
       'Chemin':r['Chemin du dépôt'],'SHA-256':r['SHA-256']}
    l.append(a)
for i,r in enumerate(lire('Chevaliers'),1):
    n=r['libpath'].split('_')[-1].split('.')[0]
    if n not in ['003','009','014','031']:continue
    l.append({'Fonds':'Commons','Repère':'CH'+n,'Titre':r['title'],'Auteur':r['author'],'Droits':r['license'],'Notice':r['page_url'],
              'Licence':r['license_url'],'Usage':'Comparaison du niveau de la galerie, des garde-corps, des piles et de la lumière.',
              'Chemin':'Traverse/References/par-zone/'+r['libpath']})
with (p/'References.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(base[0]));w.writeheader();w.writerows(l)
print('Sources',len(l),[r['Repère'] for r in l])
