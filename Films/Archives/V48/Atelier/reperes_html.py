"""Insérer les sondages des deux fichiers Blender dans le comparateur hors ligne."""
from pathlib import Path
import csv,json
def charger(version):
    with open('Mesures/reperes-'+version+'.csv')as f:
        rows=list(csv.DictReader(f))
    return {(r['vue'],int(r['x_px']),int(r['y_px'])):
        [r['objet'],[float(r[k+'_m']) for k in 'xyz']if r['x_m']else None] for r in rows}
a=charger('V47');b=charger('V48')
assert a.keys()==b.keys()
labels={
 'GalerieHaute':[(307,450,'Retour de gauche'),(393,383,'Angle du parapet'),(785,395,'Rive droite du parapet'),(616,168,'Arc supérieur'),(76,377,'Contrefort à reprendre')],
 'Poulain':[(350,390,'Pilier à gauche de la voie'),(877,264,'Raccord à droite des arcs'),(162,423,'Aile occidentale à reprendre')],
 'Logis':[(113,517,'Pied du pignon'),(658,109,'Rive de toiture'),(952,382,'Tourelle à reprendre'),(711,487,'Retour du soubassement')]}
data={}
for k,pts in labels.items():
    data[k]=[dict(titre=n,x=x,y=y,avant=a[k,x,y],apres=b[k,x,y])for x,y,n in pts]
modele=Path('Comparer.html').read_text()
i=modele.index("const points=")+len('const points=')
j=modele.index(";\nconst choix=",i)
contenu=json.dumps(data,ensure_ascii=False).replace('</','<\\/')
Path('Comparer.html').write_text(modele[:i]+contenu+modele[j:])
print('Repères du comparateur',sum(map(len,data.values())))
