"""Retrouver dans la sélection Cycles le point visé par un pixel, en coordonnées du Mont."""
from pathlib import Path
from mathutils import Vector
import csv
from vues import vues
from controles import sous_ensemble
from cibles import labels
CIBLES={n:[p[:2]for p in a]for n,a in labels.items()}
def relever(sc,etiquette):
    with open('Mesures/reperes-'+etiquette+'.csv','w')as f:
        w=csv.writer(f)
        w.writerow(['vue','x_px','y_px','objet','x_m','y_m','z_m'])
        cast=sous_ensemble(sc,[-67,-29,77.3],[-23,12.5,85.3])
        for cle,pts in CIBLES.items():
            p,c,focale=vues[cle]
            p=Vector(p);rot=(Vector(c)-p).to_track_quat('-Z','Y')
            def vise(x,y):return rot@Vector(((x+.5-600)*36/1200,(360-y-.5)*36/1200,-focale)).normalized()
            for x,y in pts:
                d=vise(x,y);nom,t=cast(p,d,75,True)
                w.writerow([cle,x,y,nom,*([round(z,3)for z in p+d*t]if nom!='vide'else ['','',''])])

