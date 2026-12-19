"""Récupérer la restitution V65 dans le dossier courant. Python 3.11+. Option --blender pour ses bibliothèques liées."""
import argparse,sys
import hashlib
import json
import os
from pathlib import Path
import tempfile
import time
import urllib.request
import urllib.error

BASE = "https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/"
BRANCHE = "6f675308f3ae8f13a1bda6cade24328690d61bbb"
INDEX = "06677443248934a6af9f1fe55b655a1f8edff22f26cdfcf341a724585d3f7092"
ARCHIVE = Path(__file__).resolve().parent
BIB = "Traverse-Tournage.blend"
MONT = "Mont-V58.blend"


def contenu(f, nom, sha, limite):
    b = f.read(limite + 1)
    if len(b) > limite or hashlib.sha256(b).hexdigest() != sha:
        raise ValueError(f'Empreinte incorrecte pour {nom}')
    return b


def lire(v, nom, sha, limite):
    archive = ARCHIVE
    dossier = archive if v == 'V58' else archive.parent / v
    for p in [dossier / nom]:
        if p.is_file():
            with p.open('rb') as f:
                return contenu(f, nom, sha, limite)
    branches = [BRANCHE, 'main'] if v == 'V58' else ['main', BRANCHE]
    for i in range(3):
        for branche in branches:
            url = f'{BASE}{branche}/Films/Archives/{v}/{nom}'
            try:
                with urllib.request.urlopen(url, timeout=100) as f:
                    return contenu(f, nom, sha, limite)
            except (ValueError, OSError) as erreur:
                derniere = erreur
        if i < 2:
            time.sleep(2 ** i)
    raise OSError(f'Lecture impossible de {v}/{nom} sur les deux branches') from derniere


def scene(nom, fiche, controle):
    empreinte, blocs = fiche
    cible = Path('Tournage' if nom == BIB else 'Accords/Scenes') / nom
    somme = hashlib.sha256()
    if cible.is_symlink():
        raise ValueError(f'Lien symbolique ignoré pour {cible}')
    if cible.exists():
        with cible.open('rb') as f:
            for data in iter(lambda: f.read(1048576), b''):
                somme.update(data)
        if somme.hexdigest() != empreinte:
            raise FileExistsError(f'{cible} existe et diffère. Fichier préservé.')
        print(f'{cible} déjà présent et vérifié.')
        return

    def assembler(sortie=None):
        for i, (h, n) in enumerate(blocs, 1):
            data = lire('V19' if nom == BIB else 'V58', 'Blocs/' + h + '.bin', h, n)
            if len(data) != n:
                raise ValueError(f'Taille incorrecte du bloc {i} de {nom}')
            somme.update(data)
            if sortie is not None:
                sortie.write(data)
            print(f'{nom} · {i}/{len(blocs)}', flush=True)
        if somme.hexdigest() != empreinte:
            raise ValueError(f'Scène incomplète pour {nom}')

    if controle:
        raise FileNotFoundError(cible)
    else:
        cible.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=cible.parent) as tmp:
            copie = Path(tmp) / 'copie.part'
            with copie.open('wb') as sortie:
                assembler(sortie)
            try:
                os.link(copie, cible)
            except FileExistsError:
                raise
            except OSError:
                # Certains SSD exFAT refusent les liens physiques. Ne jamais écraser un fichier.
                import shutil
                with copie.open('rb') as origine, cible.open('xb') as sortie:
                    shutil.copyfileobj(origine, sortie, 1048576)
                h = hashlib.sha256()
                with cible.open('rb') as f:
                    for part in iter(lambda: f.read(1048576), b''):
                        h.update(part)
                if h.hexdigest() != empreinte:
                    raise ValueError(f'Copie sur le disque à vérifier pour {cible}')
    print(f'{cible} vérifié · {empreinte}')


def finition(controle):
    nom = 'Accords/Scenes/Mont-V58-Finition.blend'
    p = Path(nom)
    empreinte, n = 'bc0958fdf528c07ad1a203c0ae9dff39acb2728b5d487177246578e61e9c216e', 13277913
    if p.is_symlink():
        raise ValueError('Lien symbolique non pris en charge')
    if p.exists():
        with p.open('rb') as f:
            contenu(f, nom, empreinte, n)
        print('Finition vérifiée', empreinte)
        return
    if controle:raise FileNotFoundError(p)
    local = ARCHIVE / nom
    if local.exists():
        with local.open('rb') as f:
            donnees = contenu(f, nom, empreinte, n)
    else:
        with urllib.request.urlopen(BASE+'6f675308f3ae8f13a1bda6cade24328690d61bbb/Films/Archives/V58/'+nom, timeout=100)as f:
            donnees = contenu(f, nom, empreinte, n)
    if not controle:
        p.parent.mkdir(exist_ok=True, parents=True)
        with p.open('xb') as f:
            f.write(donnees)
    print('Finition vérifiée', empreinte)



def passage(controle):
    nom = 'Accords/Scenes/Mont-V58-Passage.blend'
    p = Path(nom)
    empreinte, n = 'a17ac4b5c941ba2ffbf894bf47dbf051d869b7d0d2b8dd4b6f4fa60ad810f091', 264162
    if p.is_symlink():
        raise ValueError('Lien symbolique non pris en charge')
    if p.exists():
        with p.open('rb') as f:
            contenu(f, nom, empreinte, n)
        print('Passage vérifié', empreinte)
        return
    if controle:raise FileNotFoundError(p)
    local = ARCHIVE / nom
    if local.exists():
        with local.open('rb') as f:
            donnees = contenu(f, nom, empreinte, n)
    else:
        with urllib.request.urlopen(BASE+'6f675308f3ae8f13a1bda6cade24328690d61bbb/Films/Archives/V58/'+nom, timeout=100)as f:
            donnees = contenu(f, nom, empreinte, n)
    if not controle:
        p.parent.mkdir(exist_ok=True, parents=True)
        with p.open('xb') as f:
            f.write(donnees)
    print('Passage vérifié', empreinte)



def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--verifier', action='store_true', help='Vérifier sans créer les scènes')
    p.add_argument('--blender',action='store_true',help='Récupérer les bibliothèques Blender du Mont complet')
    args = p.parse_args()
    if not args.blender:return
    if len(INDEX) != 64:
        p.error('Utiliser le script préparé dans le dossier V58.')
    table = json.loads(lire('V58', 'index.json', INDEX, 1048576))
    for nom in [BIB, MONT]:
        scene(nom, table[nom], args.verifier)
    finition(args.verifier)
    passage(args.verifier)


if __name__ == '__main__':
    main()



if __name__ == '__main__' and '--blender' in sys.argv:
    for nom,sha in (('Village.blend','f46aabddcfa1426ba6d2ba090a0bb18125a6adf7d1dd0799402157eaffd41512'),('Demeures.blend','3e8d3e59afa336642e7f65bdb110bc95558f65ab4b52c916da866c83d958aa16')):
        f=Path('Village/Scenes')/nom
        if f.exists():
            if hashlib.sha256(f.read_bytes()).hexdigest()!=sha:raise FileExistsError(f)
        elif '--verifier' in __import__('sys').argv: raise FileNotFoundError(f)
        else:
            f.parent.mkdir(parents=True,exist_ok=True)
            with urllib.request.urlopen(BASE+'844fd252b110ce5806ce3cd54ec44a9625e8b443/Films/Archives/V59/'+str(f),timeout=120) as h:
                b=contenu(h,nom,sha,120000000)
            with f.open('xb') as sortie:sortie.write(b)
        print('Vérifié',f,sha)


if __name__=='__main__' and '--blender' in sys.argv:
    f=Path('Village/Scenes/Seuils.blend')
    sha='45b36cc619478b1ed2b32e5bb6c1c1eebbbbe993869fe7c8342c6090f6ef8f71'
    if f.exists():
        if hashlib.sha256(f.read_bytes()).hexdigest()!=sha:raise FileExistsError(f)
    elif '--verifier' in __import__('sys').argv: raise FileNotFoundError(f)
    else:
        with urllib.request.urlopen(BASE+'775adeaa74eae844978b55bf86d4f3ec063b710b/Films/Archives/V60/'+str(f),timeout=100) as h:
            b=contenu(h,'Seuils',sha,90000000)
        with f.open('xb') as g:g.write(b)
    print('Vérifié',f,sha)

if __name__=='__main__' and '--blender' in sys.argv:
    f=Path('Village/Scenes/Venelles.blend')
    sha='342da4ede8d2879d9a0d85ea5ca3713b7492d1763749845c8ad7665c981fed0e'
    if f.exists():
        if hashlib.sha256(f.read_bytes()).hexdigest()!=sha:raise FileExistsError(f)
    elif '--verifier' in __import__('sys').argv: raise FileNotFoundError(f)
    else:
        with urllib.request.urlopen(BASE+'9b2f1e00bfe8b14da1689ee349f6ba9ae426999e/Films/Archives/V61/'+str(f),timeout=100) as h:
            b=contenu(h,'Venelles',sha,90000000)
        with f.open('xb') as g:g.write(b)
    print('Vérifié',f,sha)

if __name__=='__main__' and '--blender' in sys.argv:
    f=Path('Village/Scenes/Voirie.blend')
    sha='ee5e21982a46c6ca7b89a3387ba291363f16e13e8e640a8bb7a63a1d0ac0fea7'
    if f.exists():
        if hashlib.sha256(f.read_bytes()).hexdigest()!=sha:raise FileExistsError(f)
    elif '--verifier' in __import__('sys').argv: raise FileNotFoundError(f)
    else:
        with urllib.request.urlopen(BASE+'f979a95ae086bf902f142cb0c6858a386143d2cb/Films/Archives/V62/'+str(f),timeout=100) as h:
            b=contenu(h,'Voirie',sha,90000000)
        with f.open('xb') as g:g.write(b)
    print('Vérifié',f,sha)


if __name__=='__main__' and '--blender' in sys.argv:
    f=Path('Village/Scenes/Retouches.blend')
    sha='3310469f30f9a6ca6a484885693e0a429c48583c689ae87f094d60e8934b7087'
    if f.exists():
        if hashlib.sha256(f.read_bytes()).hexdigest()!=sha:raise FileExistsError(f)
    elif '--verifier' in __import__('sys').argv: raise FileNotFoundError(f)
    else:
        with urllib.request.urlopen(BASE+'3c0bde91b79d831cd64bde93864c504a9bde4082/Films/Archives/V64/'+str(f),timeout=100) as h:
            b=contenu(h,'Retouches',sha,90000000)
        with f.open('xb') as g:g.write(b)
    print('Vérifié',f,sha)


from pathlib import Path as P
import sys, hashlib, urllib.parse
INDEX65="98c99671322825592832b5009285d682201bf49e6661295e4c56dcc7027c8156"
def restaurer_v65():
    racine=BASE+'main/Films/Archives/V65/'
    def prendre(nom,sha):
        p=P(nom)
        if p.is_absolute() or '..' in p.parts or p.is_symlink() or not p.resolve().is_relative_to(P.cwd()):
            raise ValueError(nom)
        if p.exists():
            if hashlib.sha256(p.read_bytes()).hexdigest()!=sha:
                raise FileExistsError(f'Fichier local différent, conservé : {p}')
        elif '--verifier' in sys.argv:
            raise FileNotFoundError(p)
        else:
            p.parent.mkdir(parents=True,exist_ok=True)
            for i in range(4):
                try:
                    with urllib.request.urlopen(racine+urllib.parse.quote(nom),timeout=120) as f:
                        data=contenu(f,nom,sha,96000000)
                    break
                except (ValueError,OSError):
                    if i==3:raise
                    time.sleep(2**i)
            with p.open('xb') as sortie:sortie.write(data)
        print('Vérifié',nom,flush=True)
    prendre('SHA256SUMS',INDEX65)
    for ligne in P('SHA256SUMS').read_text(encoding='utf-8').splitlines():
        h,nom=ligne.split('  ',1)
        prendre(nom,h)
    print('Ouvrir Comparer.html dans votre navigateur.')
    if '--blender' in sys.argv:print('Ouvrir Village/Scenes/Passages.blend avec Blender 4.5 LTS.')
if __name__=='__main__':restaurer_v65()
