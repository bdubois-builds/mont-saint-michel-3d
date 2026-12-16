"""Restaurer les bibliothèques et la variante des voûtes sous le transept. Python 3.9+, sans dépendance."""
from bisect import bisect_right
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen
from http.client import HTTPException
import argparse, hashlib, json, os, tempfile, time

COMMIT = '3fec09023e4fbd381a7fa3d7ac899473b18e18be'
BASE = 'https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/' + COMMIT + '/Films/Archives/'
RACINE = Path(__file__).resolve().parent
LOCAL = RACINE.parent.parent
INDEX = {'name': 'Masters-visites.json', 'bytes': 790807, 'sha256': 'd6019cff39aaa9cd1fa7a5b86dfd40bfafcf9a1da8e59906e2c687ad6b320aa4'}
LIENS = [{'name': 'Interieurs/Aquilon/Aquilon-et-Promenoir.blend',
  'bytes': 14420891,
  'sha256': '5fe2b01f364108ddef966af4bd55aa24776a9fe09f7075034d3dc66248b96640'},
 {'name': 'Interieurs/Aquilon/Mont-Saint-Michel-Aquilon.blend',
  'bytes': 7500218,
  'sha256': 'dceb832ff5bf4052908fb481bdf97fd43d1e1487e9f8d2270e4a5bb093f56780'},
 {'name': 'Interieurs/Degre-nord-sud/Galerie-nord-sud.blend',
  'bytes': 3693530,
  'sha256': '34e75a152d556c27ad1d9f5b4712bb6e6641e7bb6de60d565f136ae133a7f31c'},
 {'name': 'Interieurs/Degre-nord-sud/Mont-Saint-Michel-Galerie.blend',
  'bytes': 8775948,
  'sha256': 'fd0f32c794b330c62f900dce0ce2ca497a9a5f4db4c2454ae4a2dc9cefe2e539'},
 {'name': 'Interieurs/Merveille/Mont-Saint-Michel-Merveille.blend',
  'bytes': 10752730,
  'sha256': '75c1666ddcb5f77396a46b231cafdfd28db392c16b4e9b784b4ecf6c41f7c9b4'},
 {'name': 'Interieurs/Cryptes/Mont-Saint-Michel-Cryptes.blend',
  'bytes': 11066739,
  'sha256': '55bda6a3e7fdbaf369c691a3c2698362714c06a7c21ee86e2361d693f7d8d948'},
 {'name': 'Interieurs/Hotes/Mont-Saint-Michel-Hotes.blend',
  'bytes': 2782480,
  'sha256': '865fa9ff726f56fe0d49f1e83a345137e6ce3c0bc93ed47acc68f85563866500'},
 {'name': 'Interieurs/Refectoire/Mont-Saint-Michel-Refectoire.blend',
  'bytes': 1208693,
  'sha256': '338bd147beabe02b3ad460eca7108a30015034d574078dba8cc548149174a54f'}]
# Le master est fourni localement avec le dossier de travail. Les neuf liens utilisent le fonds existant.
LIENS.append({'name':'Interieurs/Voutes-Transept/Mont-Saint-Michel-Voutes.blend','bytes':24465647,'sha256':'2543b51467df7fa342aeebd181226019e908892cf01fb67fed3a98e64f925fb7'})
FICHIER = 'Mont-Saint-Michel-Notre-Dame.blend'

def somme(f):
    h = hashlib.sha256()
    with f.open('rb') as src:
        for buf in iter(lambda: src.read(1024*1024), b''):
            h.update(buf)
    return h.hexdigest()

def lire(b):
    if b["name"].startswith("Interieurs/Voutes-Transept/"):
        return (RACINE / Path(b["name"]).name).read_bytes()
    chemin = LOCAL / b['name']
    for tentative in range(4):
        try:
            with (chemin.open('rb') if chemin.is_file() else urlopen(BASE.replace(COMMIT, b.get("revision", COMMIT)) + quote(b['name']), timeout=90)) as s:
                data = s.read(b['bytes'] + 1)
            if len(data) != b['bytes'] or hashlib.sha256(data).hexdigest() != b['sha256']:
                raise ValueError('Données altérées ou incomplètes — ' + b['name'])
            return data
        except (OSError, ValueError, HTTPException):
            if chemin.is_file() or tentative == 3:
                raise
            time.sleep(2**tentative)

def assembler(index, entree, sortie):
    bornes, lots = [0], {}
    for b in index['blocks']:
        bornes.append(bornes[-1] + b['bytes'])
    n = 0
    for pos, longueur in entree['ranges']:
        if pos < 0 or longueur <= 0 or pos + longueur > bornes[-1]:
            raise ValueError('Plage de données invalide')
        while longueur:
            j = bisect_right(bornes, pos)-1
            k = min(longueur, bornes[j+1]-pos)
            lots.setdefault(j, []).append((pos-bornes[j], n, k))
            n += k
            pos += k
            longueur -= k
    if n != entree['bytes']:
        raise ValueError('Longueur de fichier incohérente')
    ids = sorted(lots)
    with ThreadPoolExecutor(max_workers=4) as pool:
        for a in range(0, len(ids), 4):
            partie = ids[a:a+4]
            for j, bloc in zip(partie, pool.map(lire, [index['blocks'][k] for k in partie])):
                buf = memoryview(bloc)
                for src, dst, k in lots[j]:
                    sortie.seek(dst)
                    sortie.write(buf[src:src+k])
            print(min(a+4, len(ids)), '/', len(ids), 'blocs vérifiés', flush=True)

def installer(racine, rel, b, produire, verifier):
    f = racine / rel
    if racine not in f.resolve().parents or f.is_symlink():
        raise ValueError('Chemin inattendu — ' + str(f))
    if f.exists():
        if not f.is_file() or somme(f) != b['sha256']:
            raise FileExistsError('Conflit, version locale préservée — ' + str(f))
    else:
        if verifier:
            raise FileNotFoundError(f)
        f.parent.mkdir(exist_ok=True, parents=True)
        with tempfile.TemporaryDirectory(dir=f.parent) as d:
            tmp = Path(d) / 'transfert.part'
            with tmp.open('wb') as flux:
                produire(flux)
            if tmp.stat().st_size != b['bytes'] or somme(tmp) != b['sha256']:
                raise ValueError('Échec de la vérification finale — ' + str(f))
            os.link(tmp, f)
    print('SHA-256 conforme', rel, flush=True)

def restaurer(dossier, verifier=False, historique=False):
    racine = Path(dossier).resolve()
    if verifier and not historique:
        from verifier_liens import verifier as controler
        controler(racine)
        installer(racine, Path(LIENS[-1]['name']).relative_to('Interieurs'), LIENS[-1], None, True)
        return
    cat = json.loads(lire(INDEX))
    for f in cat['files']:
        if historique or f['name'] == FICHIER:
            rel = Path(f['group']) / f['name']
            installer(racine, rel, f, lambda dest: assembler(cat, f, dest), verifier)
    for b in LIENS:
        installer(racine, Path(b['name']).relative_to('Interieurs'), b,
                  lambda dest: dest.write(lire(b)), verifier)
    print('Ouvrir', racine / Path(LIENS[-1]['name']).relative_to('Interieurs'))

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dossier', type=Path, default=RACINE.parent, help='Racine des dossiers de salles')
    parser.add_argument('--verifier', action='store_true', help='Contrôler les fichiers en place sans les modifier')
    parser.add_argument('--historique', action='store_true', help='Inclure les cinq anciens masters complets')
    options = parser.parse_args()
    restaurer(options.dossier, options.verifier, options.historique)
