"""Insérer les sondages des deux fichiers Blender dans le comparateur hors ligne."""
from pathlib import Path
import csv,json
def charger(version):
    with open('Mesures/reperes-'+version+'.csv')as f:
        rows=list(csv.DictReader(f))
    return {(r['vue'],int(r['x_px']),int(r['y_px'])):
        [r['objet'],[float(r[k+'_m']) for k in 'xyz']if r['x_m']else None] for r in rows}
a=charger('V48');b=charger('V49')
assert a.keys()==b.keys()
from cibles import labels
data={}
for k,pts in labels.items():
    data[k]=[dict(titre=n,x=x,y=y,avant=a[k,x,y],apres=b[k,x,y])for x,y,n in pts]
modele=Path('Comparer.html').read_text()
i=modele.index("const points=")+len('const points=')
j=modele.index(";\nconst choix=",i)
contenu=json.dumps(data,ensure_ascii=False).replace('</','<\\/')
Path('Comparer.html').write_text(modele[:i]+contenu+modele[j:])
print('Repères du comparateur',sum(map(len,data.values())))
