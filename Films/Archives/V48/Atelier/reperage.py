"""Retrouver dans la sélection Cycles le point visé par un pixel, en coordonnées du Mont."""
from pathlib import Path
from mathutils import Vector
import csv
from vues import vues
from controles import sous_ensemble
CIBLES={
    'Logis':[(113,517),(117,495),(115,568),(109,514),(124,538),(952,382),(711,487),(898,338),(658,109),(313,14)],
    'Poulain':[(248,175),(162,423),(877,264),(350,390),(882,445)],
    'GalerieHaute':[(307,450),(309,490),(385,371),(393,383),(785,395),(279,110),(616,168),(787,297),(76,377),(776,409)]}
def relever(sc,etiquette):
    with open('Mesures/reperes-'+etiquette+'.csv','w')as f:
        w=csv.writer(f)
        w.writerow(['vue','x_px','y_px','objet','x_m','y_m','z_m'])
        for cle,pts in CIBLES.items():
            p,c,focale=vues[cle]
            p=Vector(p);rot=(Vector(c)-p).to_track_quat('-Z','Y')
            def vise(x,y):return rot@Vector(((x+.5-510)*36/1020,(306-y-.5)*36/1020,-focale)).normalized()
            # Restreindre le test aux objets proches de la façade considérée.
            box={'Logis':([22,-32,42],[63,14,101]),'Poulain':([-41,-46,43],[5,-18,92]),
                 'GalerieHaute':([-70,-45,48],[-23,-10,96])}[cle]
            cast=sous_ensemble(sc,*box)
            for x,y in pts:
                d=vise(x,y);nom,t=cast(p,d,75,True)
                w.writerow([cle,x,y,nom,*([round(z,3)for z in p+d*t]if nom!='vide'else ['','',''])])
            del cast
