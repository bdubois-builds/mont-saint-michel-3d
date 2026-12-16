"""Ajustement optique approximatif sur la référence H031 de Jorge Láscar, sans ajuster les dimensions."""
import csv
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
base=Path(__file__).resolve().parents[1]
# Coordonnées dans le plan des Hôtes et pointé manuel en pixels de l'aperçu H031, 800 x 534.
appuis=[
    ('Sommet est',25.50,-1.32,3.311,270,269),
    ('Sommet centre',23.11,-1.32,3.311,376,274),
    ('Sommet ouest',20.40,-1.32,3.311,544,278),
    ('Tableau est G',26.17,-1.32,3.148,230,279),
    ('Tableau centre D',22.44,-1.32,3.148,414,284),
    ('Tableau ouest D',19.73,-1.32,3.148,580,292),
    ('Seuil est',25.50,-1.32,.87,250,425),
    ('Seuil centre',23.11,-1.32,.87,374,426),
    ('Seuil ouest',20.40,-1.32,.87,558,423),
    ('Nez de marche est',25.50,.26,.174,213,502),
    ('Nez de marche centre',23.11,.26,.174,390,502),
    ('Nez de marche ouest',20.40,.26,.174,584,494),
    ('Refend, pied',24.309,.362,.02,307,521),
    ('Refend, tête',24.309,.362,4.825,330,171),
    ('Refend, appliques',24.309,.00,3.686,326,243),
    ('Chapiteau est',26.706,-1.07,4.82,165,157),
    ('Chapiteau ouest',21.923,-1.07,4.82,478,171),
    ('Base de la colonne',21.923,-1.07,.06,486,513)]
def ajuster():
    donnees=np.array([r[1:] for r in appuis])
    def projeter(parametres):
        a,b,c=parametres[3:6]
        rot=Rotation.from_euler('xyz',[a,b,c],degrees=True).as_matrix()
        x,y,z=((donnees[:,:3]-parametres[:3])@rot).T
        return np.array([400+800*parametres[6]/36*x/(-z),267-800*parametres[6]/36*y/(-z)]).T
    def erreur(p):return (projeter(p)-donnees[:,3:]).ravel()
    def visee(p):
        # Éviter que le fût de la nef ne cache le jambage extérieur de la porte ouest.
        x=19.73+(p[0]-19.73)*4.79/(p[1]+1.32)
        return np.r_[erreur(p),350*min(0.,x-22.315)]
    fit=least_squares(visee,[24.25,4.35,1.5,106,0,172,17.7],
                      bounds=([20.7,2.,1.05,82,-4,150,10],[27.,8.,1.85,123,4,216,36]),
                      loss='soft_l1',f_scale=8.)
    d=np.linalg.norm(erreur(fit.x).reshape((-1,2)),axis=1)
    return fit.x,projeter(fit.x),d
if __name__=='__main__':
    param,points,ecart=ajuster()
    print('Pose et focale',param,'médiane',np.median(ecart),'maximum',np.max(ecart))
    with (base/'Calage-H031.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['Point estimé','X (m)','Y (m)','Z (m)','Réf. u','Réf. v','Rendu u','Rendu v','Résidu (px)'])
        for nom,p,e in zip(appuis,points,ecart):
            w.writerow([*nom,*p.round(2),round(e,2)])
