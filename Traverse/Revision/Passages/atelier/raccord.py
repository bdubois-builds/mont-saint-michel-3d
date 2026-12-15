"""Contraste de part et d'autre des trois raccords de pierre du pignon sud.

Exemple
    python raccord.py avant/13-AlSepPhoenix.png apres/13-AlSepPhoenix.png --sortie mesures

Dépendance locale : placer couleur.py dans le même dossier.
Les trois bandes suivent les raccords visibles du rendu de départ. Le centre
de l'oculus et le pied des baies se décalent sur la photo du monument. Seules
des images de la caméra 13 à géométrie de pignon inchangée sont comparables.
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image

from couleur import csv_ecrire, echantillon, mesures

TAILLE = [1280,851]

# Rectangles (x0,y0,x1,y1), bornes supérieures exclues. Le premier rectangle
# couvre la maçonnerie réinsérée autour des trois ouvertures, le second celle
# d'origine. Exclure les arêtes du raccord, le cadre de l'oculus et ses ombres.
BANDES = {
    'gauche': ((42,509,50,541),(28,509,36,541)),
    'droite': ((145,495,153,541),(158,495,166,541)),
    'bas droit': ((165,604,191,611),(165,590,191,597)),
}


def calcul(image, etat):
    with Image.open(image) as p:
        if list(p.size)!=TAILLE:
            raise ValueError(f'Employer la vue 13 aux dimensions {TAILLE}')
        pixels=np.array(p.convert('RGB'))
    sha=hashlib.sha256(image.read_bytes()).hexdigest()
    for repere,(a,b) in BANDES.items():
        delta=[]
        for retrait in (0,1):
            niveau,voisin=[mesures(echantillon(pixels,r,TAILLE,retrait)) for r in (a,b)]
            delta.append(niveau['L']-voisin['L'])
            if retrait==0:
                ligne=dict(etat=etat,bord=repere,nb_par_bande=niveau['pixels'],
                           L_reprise=niveau['L'],L_pignon=voisin['L'],
                           b_reprise=niveau['b'],b_pignon=voisin['b'],
                           ecart_L=delta[0],ecart_b=niveau['b']-voisin['b'])
        yield dict(**ligne,ecart_L_coeur=delta[1],sha256=sha)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('avant',type=Path)
    parser.add_argument('apres',type=Path)
    parser.add_argument('--sortie',required=True,type=Path)
    a=parser.parse_args()
    chemin=a.sortie
    chemin.mkdir(exist_ok=True,parents=True)
    lignes=[]
    infos=dict(taille=TAILLE, bandes=BANDES,
               ordre=['reprise autour des baies', 'maçonnerie voisine'],
               mesure='Médiane de L* dans chaque bande, puis reprise moins maçonnerie voisine. '
                      'Le contrôle cœur retranche un pixel à chaque bord.')
    if all(p.with_suffix('.json').is_file() for p in [a.avant,a.apres]):
        x,y=[json.loads(p.with_suffix('.json').read_text()) for p in [a.avant,a.apres]]
        for cle in ('position','rotation','projection','focale','decalage','exposition','taille'):
            if x[cle]!=y[cle]:
                raise ValueError(f'Paramètre de caméra différent entre les deux vues : {cle}')
        infos['camera']=x
    for nom,im in [('avant',a.avant),('apres',a.apres)]:
        rows=list(calcul(im,nom))
        lignes.extend(rows)
        infos[nom]={c:round(float(np.median([abs(v[c])for v in rows])),3)
                    for c in ('ecart_L','ecart_L_coeur','ecart_b')}
    csv_ecrire(chemin/'raccord-pignon.csv',lignes)
    (chemin/'raccord-pignon.json').write_text(
        json.dumps(infos,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')


if __name__ == '__main__':
    main()
