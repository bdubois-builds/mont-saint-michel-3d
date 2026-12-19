"""Inventaire synthétique par collection, y compris les ouvrages invisibles depuis l'extérieur."""
from collections import Counter,defaultdict
from altitude import tableau,base
import csv
def lis(n):return list(csv.DictReader(open('Mesures/'+n+'.csv')))
for v in ('avant','apres'):
    cat=defaultdict(Counter)
    for o in lis('scene-'+v):
        c=cat[o['collections']]
        c['objets']+=1;c[o['statut']]+=1
        c['pixels']+=int(o['pixels'])
        c['releve']+=int(o['pixels_releve'])
    names='objets,vu,photographie visible,matière à revoir,non vu,hors projection,hors rendu,hors géométrie,pixels,releve'.split(',')
    tableau('collections-'+v+'.csv','collection,'+','.join(names),[[n]+[p[k] for k in names]for n,p in sorted(cat.items())])
    print(v,len(cat),sum(p['objets']for p in cat.values()))
compar={}
for v in ('avant','apres'):
    for r in lis('scene-'+v):
        if int(r['pixels_releve']):
            compar.setdefault(r['nom'],[0,0])[int(v=='apres')]=int(r['pixels_releve'])
tableau('surfaces-photo.csv','ouvrage,pixels_avant,pixels_apres',[[n,*p]for n,p in sorted(compar.items())])
print(compar)
