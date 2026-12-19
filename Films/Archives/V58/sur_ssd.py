"""Récupération vérifiée des tirages sur SSD, sans cloner le projet Blender."""
import argparse
import hashlib
from pathlib import Path, PurePosixPath
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

BASE = "https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/etude/accords-v58/Films/Archives/V58/"
INDEX = "f93ef1fdb5d14c669cd6af2ae5618a979844950df2174ae0c062125008ed6b9a"

def empreinte(p):
    h = hashlib.sha256()
    with p.open('rb')as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):
            h.update(chunk)
    return h.hexdigest()

def recevoir(job):
    racine,nom,sha = job
    chemin=PurePosixPath(nom)
    if chemin.is_absolute() or '..' in chemin.parts or '\\' in nom:raise ValueError(nom)
    cible=racine/chemin
    if cible.resolve()!=cible:raise ValueError('Lien écarté '+nom)
    cible.parent.mkdir(exist_ok=True,parents=True)
    if cible.exists():
        if empreinte(cible)!=sha:raise FileExistsError('Fichier différent conservé '+str(cible))
        print('Déjà vérifié',nom,flush=True)
        return cible
    url=BASE+urllib.parse.quote(nom)
    for i in range(4):
        try:
            with urllib.request.urlopen(url,timeout=120) as r:
                donnees=r.read(104857601)
            if len(donnees)>104857600 or hashlib.sha256(donnees).hexdigest()!=sha:
                raise ValueError('Empreinte incorrecte pour '+nom)
            break
        except (ValueError,OSError):
            if i==3:raise
            time.sleep(2**i)
    with cible.open('xb')as f:f.write(donnees)
    if empreinte(cible)!=sha:raise OSError('Vérifier le disque pour '+nom)
    print('Vérifié',nom,flush=True)
    return cible

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--images',action='store_true',help='Uniquement les deux séries 4K et le manifeste.')
    p.add_argument('--dossier',type=Path,default=Path('Mont-V58'))
    args=p.parse_args()
    racine=args.dossier.resolve()
    doc=recevoir((racine,'SHA256SUMS',INDEX))
    taches=[]
    for ligne in doc.read_text(encoding='utf-8').splitlines():
        h,nom=ligne.split('  ',1)
        if not args.images or nom.startswith(('Avant/','Apres/')):taches.append((racine,nom,h))
    with ThreadPoolExecutor(max_workers=3)as pool:
        fichiers=list(pool.map(recevoir,taches))
    print(len(fichiers),'fichiers contrôlés dans',racine)
    if not args.images:print('Ouvrir',racine/'index.html')
if __name__=='__main__':main()
