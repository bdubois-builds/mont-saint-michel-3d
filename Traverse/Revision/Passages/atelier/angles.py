"""Vue oblique des murs du chœur dans une série de rendus des Pinacles.
Utilisation : python angles.py DOSSIER_AVANT [DOSSIER_APRES] --sortie DOSSIER
La géométrie et les caméras doivent rester identiques dans les zones témoins.
"""
from pathlib import Path
import argparse
import hashlib
import numpy as np
from PIL import Image
from couleur import echantillon, mesures, csv_ecrire

# Points de contrôle complémentaires dans les rendus du chevet.
# Chaque série présente dans l'ordre un fût vertical proche, une volée,
# le parement de fond au-dessus d'une ogive et le jambage qui la flanque.
PLAGES = {
    '03-Culees':((810,686),
                 [(384,487,429,562),
                  [(582,283),(603,280),(623,325),(605,344)],
                  (511,300,562,366),
                  (556,424,566,540)]),
    '05-Sud':((1000,559),
              [(620,254,647,336),
               [(686,202),(705,221),(705,238),(686,219)],
               (433,189,483,230),
               (307,321,316,400)]),
    '07-Chevet':((1000,704),
                 [(545,353,578,430),
                  [(470,236),(478,230),(476,274),(451,304),(445,287)],
                  (485,236,528,282),
                  (527,328,532,409)]),
    '08-Nord':((810,503),
               [(388,366,411,423),
                [(468,187),(484,186),(519,269),(505,288)],
                (321,194,369,254),
                (368,344,373,423)])
}


def epreuves(dossier,etat):
    for nom,(taille,regions) in PLAGES.items():
        file = dossier/(nom+'.png')
        if not file.exists():
            continue
        digest = hashlib.sha256(file.read_bytes()).hexdigest()
        with Image.open(file) as image:
            if abs(image.height - image.width*taille[1]/taille[0]) > 1.5:
                raise ValueError(f'Cadrage incorrect pour {file}')
            pixels = np.array(image.convert('RGB'))
        for zone,forme in zip(['fût','volée','parement','piédroit'],regions):
            e = echantillon(pixels,forme,taille)
            yield dict(vue=nom, etat=etat, zone=zone, **mesures(e), sha256=digest)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('avant',type=Path)
    p.add_argument('apres',nargs='?',type=Path)
    p.add_argument('--sortie',type=Path,required=True)
    a = p.parse_args()
    lignes = list(epreuves(a.avant,'avant'))
    if a.apres:
        lignes += list(epreuves(a.apres,'apres'))
    if not lignes:
        raise ValueError('Aucune vue de contrôle reconnue')
    a.sortie.mkdir(exist_ok=True,parents=True)
    csv_ecrire(a.sortie/'granite-angles.csv',lignes)


if __name__ == '__main__':
    main()
