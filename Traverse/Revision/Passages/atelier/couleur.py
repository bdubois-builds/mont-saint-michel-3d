"""Contraste chromatique du granite du chevet, en sRGB après affichage.

Dépendances Python 3, NumPy, Pillow. Aucune image n'est modifiée.
Les deux photos sont des prises différentes. Les polygones ont été repérés
séparément sur chacune et dans la vue 13 des pinacles. Utiliser la même
caméra et le même cadrage pour les deux rendus. Vérifier manuellement les
masques après un changement de géométrie susceptible de les occulter.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
from PIL import Image

SOURCES = {
    'AlSepPhoenix': {
        'titre':'Mont Saint-Michel - Abbaye - Chevet.jpg',
        'source':'https://commons.wikimedia.org/wiki/File:Mont_Saint-Michel_-_Abbaye_-_Chevet.jpg',
        'licence':'CC BY 4.0', 'url':'https://creativecommons.org/licenses/by/4.0/',
        'sha256':'0df1991554eaa049c35c8c9fc66d0f3538b46286bcc29befa3e088cc45828219',
        'taille':[1280,851]},
    'Zairon': {
        'titre':'Le Mont-Saint-Michel Abbaye de Mont-Saint-Michel Abbatiale Chor 1.jpg',
        'source':'https://commons.wikimedia.org/wiki/File:Le_Mont-Saint-Michel_Abbaye_de_Mont-Saint-Michel_Abbatiale_Chor_1.jpg',
        'licence':'CC BY-SA 4.0', 'url':'https://creativecommons.org/licenses/by-sa/4.0/',
        'sha256':'1355ece4e27fe49f183c7a01e3d84e2288a9d20b7990ba9bb77cf559289b32f7',
        'taille':[800,598]},
}
# Quatre coins de rectangle (x0,y0,x1,y1) ou liste ordonnée des sommets.
# Origine en haut à gauche. Pixel visible si son centre est à l'intérieur.
# Chaque ligne donne la vue d'AlSepPhoenix, la vue de Zairon puis le rendu.
ZONES = [
    ('T','Beffroi, au-dessus des arcades',
     (92,125,172,139),(37,88,91,100),(92,125,172,139)),
    ('P1','Fût E01, sous la pointe',
     (407,357,423,399),(242,238,253,261),(386,357,405,399)),
    ('P2','Fût E02, sous la pointe',
     (521,356,537,399),(310,238,324,262),(499,356,516,399)),
    ('P3','Tour E03, souche haute',
     (619,380,685,415),(383,257,420,280),(615,380,682,415)),
    ('P4','Culée E04, derrière le jour',
     (781,457,791,515),(487,316,497,352),(784,457,797,515)),
    ('P5','Culée E05, au droit du jour',
     (879,481,887,550),(548,324,558,365),(876,481,891,550)),
    ('M1','Parement au-dessus de la première ogive',
     (313,347,360,366),(195,230,217,239),(313,347,360,366)),
    ('M2','Parement au-dessus de la deuxième ogive',
     (435,346,480,364),(265,229,300,238),(435,346,480,364)),
    ('M3','Parement au-dessus de la troisième ogive',
     (550,344,572,363),(338,227,353,236),(544,344,567,363)),
    ('J1','Piédroit gauche de la première baie',
     (298,426,307,509),(186,282,192,341),(298,438,307,509)),
    ('A1','Voussure gauche de la première ogive',
     [(307,422),(310,407),(321,392),(337,379),(347,373),(349,378),
      (338,386),(326,396),(317,409),(312,423)],
     [(193,279),(195,267),(201,257),(210,249),(217,245),(219,248),
      (212,253),(205,260),(199,269),(197,279)],
     [(310,444),(316,430),(325,418),(336,408),(349,400),(350,405),
      (339,412),(329,422),(320,433),(315,446)]),
    ('A2','Bandeau au-dessus des ajours entre E04 et E05',
     (834,459,852,467),(517,304,537,310),(830,463,852,476)),
]
FAMILLES = {
    'Piles':('P1','P2','P3','P4','P5'),
    'Mur haut':('M1','M2','M3'),
    'Contours':('J1','A1','A2'),
}


def echantillon(image, region, taille, retrait=0):
    """Lire les pixels sans rééchantillonnage dans le polygone donné."""
    if len(region) == 4 and np.isscalar(region[0]):
        a,b,c,d = region
        region = [(a,b),(c,b),(c,d),(a,d)]
    sommets = np.asarray(region, dtype=float)*np.array(image.shape[1::-1])/taille
    x0,y0 = np.floor(sommets.min(0)).astype(int)
    x1,y1 = np.ceil(sommets.max(0)).astype(int)
    if min(x0,y0) < 0 or y1 > image.shape[0] or x1 > image.shape[1]:
        raise ValueError(region)
    y,x = np.mgrid[y0:y1,x0:x1] + .5
    masque = np.zeros_like(x,dtype=bool)
    for (a,b),(c,d) in zip(sommets, np.roll(sommets,-1,axis=0)):
        if b!=d:
            masque ^= ((y>b)!=(y>d)) & (x<a+(c-a)*(y-b)/(d-b))
    if retrait:
        bord = np.pad(masque,1)
        masque &= bord[1:-1,2:] & bord[1:-1,:-2] & bord[2:,1:-1] & bord[:-2,1:-1]
    return image[y0:y1,x0:x1][masque]


def mesures(pixels):
    """CIELAB D65. Calcul par pixel puis médianes, sans correction d'image."""
    if not len(pixels):
        raise ValueError("Zone trop petite pour cette définition")
    srgb = pixels/255.
    rvb = np.where(srgb <= .04045, srgb/12.92, ((srgb+.055)/1.055)**2.4)
    xyz = rvb @ np.array([[.4124564,.3575761,.1804375],
                          [.2126729,.7151522,.0721750],
                          [.0193339,.1191920,.9503041]]).T
    xyz /= np.array([.95047,1.,1.08883])
    d = 6/29
    x,y,z = np.where(xyz>d**3, np.cbrt(xyz), xyz/(3*d**2)+4/29).T
    lum = 116*y-16
    b = 200*(y-z)
    q1,q3 = np.percentile(b,[25,75])
    return dict(pixels=len(pixels),
                R=np.median(pixels[:,0]),V=np.median(pixels[:,1]),B=np.median(pixels[:,2]),
                L=np.median(lum),a=np.median(500*(x-y)),b=np.median(b),
                b_q25=q1,b_q75=q3)


def lire(nom, fichier, colonne):
    sha = hashlib.sha256(fichier.read_bytes()).hexdigest()
    if nom in SOURCES:
        source = SOURCES[nom]
        if sha != source['sha256']:
            raise ValueError(f'Empreinte photo inattendue pour {nom}')
        taille = source['taille']
    else:
        taille = SOURCES['AlSepPhoenix']['taille']
    with Image.open(fichier) as image:
        info = dict(fichier=fichier.name,sha256=sha,taille=list(image.size))
        if abs(image.height - image.width*taille[1]/taille[0]) > 1.:
            raise ValueError(f'Rapport de cadre inattendu pour {fichier}')
        pixels = np.array(image.convert('RGB'))
    rows = []
    for code, nom_zone, *formes in ZONES:
        region = formes[colonne]
        valeurs = mesures(echantillon(pixels,region,taille))
        coeur = echantillon(pixels,region,taille,retrait=1)
        if len(coeur):
            valeurs.update(b_coeur=mesures(coeur)['b'])
        else:
            valeurs.update(b_coeur=None)
        rows.append(dict(vue=nom, zone=code, description=nom_zone, **valeurs))
    return rows, info


def synthese(rows):
    """Même poids par plage. N'a pas valeur de mesure d'albédo physique."""
    r = {ligne['zone']:ligne for ligne in rows}
    def milieu(codes,cle='b'):
        valeurs = [r[code][cle] for code in codes if r[code][cle] is not None]
        return float(np.median(valeurs)) if len(valeurs)==len(codes) else None
    fond = milieu(FAMILLES['Mur haut'])
    piles = milieu(FAMILLES['Piles'])
    tests = [milieu(codes,'b_coeur') for codes in FAMILLES.values()]
    retrait = None if None in tests[:2] else tests[1]-tests[0]
    return dict(vue=rows[0]['vue'], b_beffroi=r['T']['b'],
                b_piles=piles, b_mur=fond, b_contours=milieu(FAMILLES['Contours']),
                mur_moins_piles=fond-piles, mur_moins_piles_coeur=retrait,
                premiere_ogive_moins_premiere_pile=r['M1']['b']-r['P1']['b'],
                L_piles=milieu(FAMILLES['Piles'],'L'), L_mur=milieu(FAMILLES['Mur haut'],'L'))


def csv_ecrire(chemin, lignes):
    with chemin.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(lignes[0]), lineterminator='\n')
        w.writeheader()
        for ligne in lignes:
            w.writerow({k:round(v,3) if isinstance(v,float) else v for k,v in ligne.items()})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('photo',type=Path,help='Chevet.jpg, AlSepPhoenix')
    parser.add_argument('autre',type=Path,help='abbatiale-exterieur-fleche_010.jpg, Zairon')
    parser.add_argument('avant',type=Path,help='PNG de la caméra 13 du projet Pinacles')
    parser.add_argument('apres',nargs='?',type=Path,help='Nouvelle épreuve au même cadrage')
    parser.add_argument('--sortie',type=Path,required=True)
    a = parser.parse_args()
    vues = [('AlSepPhoenix',a.photo,0),('Zairon',a.autre,1),('avant',a.avant,2)]
    if a.apres:
        vues.append(('apres',a.apres,2))
    data = dict(photographies=SOURCES,images={},groupes=FAMILLES,
                polygones=[dict(id=k,nom=t,AlSepPhoenix=p,Zairon=z,rendus=r) for k,t,p,z,r in ZONES])
    detail, bilan = [],[]
    for nom,image,col in vues:
        rows,info = lire(nom,image,col)
        data['images'][nom] = info
        detail.extend(rows)
        bilan.append(synthese(rows))
    a.sortie.mkdir(parents=True,exist_ok=True)
    csv_ecrire(a.sortie/'granite-zones.csv',detail)
    csv_ecrire(a.sortie/'granite-comparaison.csv',bilan)
    (a.sortie/'granite-provenance.json').write_text(
        json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')


if __name__ == '__main__':
    main()
