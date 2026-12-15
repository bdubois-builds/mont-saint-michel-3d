"""Coupes de la salle des Chevaliers sur le GLB Drones-Center recalé.

Placer ce fichier à côté de releve.py puis lancer
    python contreforts.py /chemin/Drones-Center.glb --sortie mesures

Les six supports sont numérotés de 1 à 6 depuis l'est, hors extrémités.
Chaque x local est l'abscisse absolue de mer.monde(False,x,z,d), orientée
vers l'ouest. L'abscisse X monde des colonnes X_nu est donnée au droit
du parement théorique (d=0). Pour la face avant, X = (-x-.104*d)/K.
Toutes les longueurs sont en mètres. La grille à 5 mm est interpolée.
Elle n'indique pas une précision de relevé à 5 mm.
"""
import argparse
import csv
from pathlib import Path

import numpy as np
import releve as r

K = r.NORMALE
PAS = 200
ORIGINE = 39.98
AXES = (4.06, 7.9, 11.72, 15.56, 19.39, 23.21)


def relief(glb, recalage):
    """Projeter les triangles suivant la normale du mur, dans le repère local."""
    source = r.Releve(glb, recalage)
    ancien = r.PX, r.X_MAX, r.Z_MAX, r.W, r.H
    try:
        r.PX, r.X_MAX, r.Z_MAX = PAS, 0., 78.5
        r.W, r.H = 25*PAS, 11*PAS
        grille = np.full((r.H, r.W), -np.inf)
        for lots in source.facades().values():
            for lot in lots:
                X = lot[:, :, 0]
                t = lot[((X > -26) & (X < 1)).any(1)].copy()
                X, Y = t[:, :, 0], t[:, :, 1]
                d = (Y - r.PENTE*X - ORIGINE)/K
                # releve.projeter affiche les abscisses décroissantes et
                # conserve le maximum de Y-.104*X. On lui transmet -x et d.
                X[:] = K*X + r.PENTE*d
                Y[:] = d + r.PENTE*X
                for i in range(0, len(t), 60):
                    r.projeter(t[i:i+60], grille, None, None)
        grille[~np.isfinite(grille)] = np.nan
        return grille
    finally:
        r.PX, r.X_MAX, r.Z_MAX, r.W, r.H = ancien


def bornes(v, centre, seuil, limite):
    """Intervalle continu au-dessus du seuil contenant le point demandé."""
    i = round(centre*PAS)
    j = round(limite*PAS)
    masque = v > seuil
    if not masque[i]:
        return None
    a, b = i, i
    while a > i-j and masque[a-1]:
        a -= 1
    while b < i+j and masque[b+1]:
        b += 1
    # Toute section qui rejoint un massif ou une galerie reste indéterminée.
    if a == i-j or b == i+j or not np.isfinite([v[a-1],v[b+1]]).all():
        return None
    def bord(m,n):
        return (m + (n-m)*(seuil-v[m])/(v[n]-v[m]))/PAS
    return bord(a-1,a), bord(b+1,b), float(np.median(v[a:b+1]))


def mesures(g, dossier):
    dossier.mkdir(parents=True,exist_ok=True)
    with (dossier/'contreforts.csv').open('w',encoding='utf-8',newline='') as f, \
         (dossier/'jumelles.csv').open('w',encoding='utf-8',newline='') as h:
        cf, ba = csv.writer(f, lineterminator='\n'), csv.writer(h, lineterminator='\n')
        cf.writerow('support,z,x_est,x_ouest,x_centre,largeur,d_mediane,X_nu_est,X_nu_ouest,statut'.split(','))
        ba.writerow('travee,z,jour_est_debut,jour_est_fin,jour_est_centre,d_est,jour_ouest_debut,jour_ouest_fin,jour_ouest_centre,d_ouest,x_meneau,X_nu_meneau'.split(','))
        def arr(*valeurs):
            return [f'{x:.3f}'for x in valeurs]
        for n in range(201):
            z = 68 + n*.05
            i = round((78.5-z)*PAS)
            # Médiane sur 5 cm en hauteur, sans lissage transversal.
            coupe = g[i-5:i+6]
            fini = np.isfinite(coupe).any(axis=0)
            v = np.full(g.shape[1],np.nan)
            v[fini] = np.nanmedian(coupe[:,fini],axis=0)
            for numero,axe in enumerate(AXES,1):
                profil = bornes(v,axe*K,.50,.82)
                entete = [numero,f'{z:.2f}']
                if not profil:
                    cf.writerow(entete+['']*7+['non isolé'])
                    continue
                a,b,d = profil
                cf.writerow(entete+arr(a,b,(a+b)/2,b-a,d,-a/K,-b/K)+['mesuré'])
            if 71.45 <= z <= 73.85:
                for travée,(est,ouest) in enumerate(((1.96,2.85),(5.16,5.94)),1):
                    gauche = bornes(-v,est,.29,.57)
                    droite = bornes(-v,ouest,.29,.57)
                    # En l'absence d'un meneau résolu on omet le niveau.
                    if gauche and droite and gauche[1]<droite[0]:
                        a,b,u = gauche
                        c,d,w = droite
                        axe = (b+c)/2
                        ba.writerow([travée,f'{z:.2f}']+arr(a,b,(a+b)/2,-u,c,d,(c+d)/2,-w,axe,-axe/K))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('glb',type=Path)
    parser.add_argument('--recalage',type=Path)
    parser.add_argument('--sortie',type=Path,default=Path.cwd())
    args = parser.parse_args()
    mesures(relief(args.glb,args.recalage or args.glb.with_name('recalage_Drones.json')),args.sortie)
