"""Retirer de bourg.npz les seules cellules occupées mesurées par preuve.py.

À lancer avec Python 3 et NumPy, hors de Blender. Les scripts d'origine
sont copiés dans un répertoire temporaire pour les tests de visite.
"""
import argparse
from collections import Counter, deque
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np


def appliquer_retraits(grille, fichiers):
    pas, x0, y0, largeur, hauteur, cote = grille["schema"]
    cote = int(cote)
    tuiles, cases = grille["tiles"], grille["blocks"]
    if cases.shape[1:] != (2, cote, cote) or np.count_nonzero(tuiles) != len(np.unique(tuiles))-1:
        raise ValueError("La carte attend deux niveaux et une tuile distincte par secteur.")
    selections = set()
    ailleurs, ouvrages = Counter(), Counter()
    for fichier in fichiers:
        with np.load(fichier, allow_pickle=False) as f:
            points, zones, objets = f["p"], f["k"], f["obj"]
        if points.shape != (len(zones), 3) or len(objets) != len(zones):
            raise ValueError(f"Dimensions incohérentes dans {fichier}")
        for (x,y,z), zone, objet in zip(points, zones, objets):
            if objet == "absence":
                raise ValueError(f"Sol absent en {(x,y,z)}. Examiner la géométrie avant la grille.")
            if zone != "Village":
                ailleurs[(str(zone),str(objet))] += 1
                continue
            i, j = round((y-y0)/pas), round((x-x0)/pas)
            if (not 0 <= i < hauteur or not 0 <= j < largeur
                    or max(abs(y-y0-i*pas), abs(x-x0-j*pas)) > 1e-6):
                raise ValueError(f"Point hors des centres de la grille {(x,y,z)}")
            tuile = int(tuiles[i//cote,j//cote])
            niveaux = cases[tuile,:,i%cote,j%cote]
            couches = np.flatnonzero(abs((niveaux & 65535)*.001-z) < 1e-6)
            if not tuile or len(couches) != 1 or not niveaux[couches[0]]:
                raise ValueError(f"Niveau absent ou ambigu pour {(x,y,z)}")
            selections.add((tuile, int(couches[0]), i%cote, j%cote))
            ouvrages[str(objet)] += 1
    for index in selections:
        cases[index] = 0
    return dict(retraits=len(selections), detections=dict(ouvrages),
                hors_bourg=[dict(zone=z, objet=o, nombre=n) for (z,o),n in ailleurs.items()])


def composantes(b, diagonales):
    """Parcours en largeur depuis le Châtelet, sur les deux niveaux.

    Les 4 voisins et la limite de 234 mm reprennent Bourg/rues.cpp.
    Avec les diagonales, le test donne une borne optimiste de l'accessibilité.
    """
    n = b.N
    h, w = (m*n+2 for m in b.tiles.shape)
    # Le zéro marque le vide ou un point déjà traité. Une case voisine
    # ne peut présenter qu'un niveau à portée du visiteur.
    bas, haut = (niveau.astype(np.int32) & 65535 for niveau in (b.blocks[:,0], b.blocks[:,1]))
    if (np.any((bas > 0) & (bas <= 234)) or np.any((haut > 0) & (haut <= 234))
            or np.any((bas > 0) & (haut > 0) & (abs(bas-haut) <= 468))):
        raise ValueError("Les hypothèses du parcours sur deux niveaux ne sont plus vérifiées.")
    del bas, haut
    hauteurs = np.zeros((2,h,w), np.uint16)
    for i,j in zip(*np.nonzero(b.tiles)):
        hauteurs[:,1+n*i:1+n*(i+1),1+n*j:1+n*(j+1)] = b.blocks[b.tiles[i,j]] & 65535
    # Le portail du Châtelet est partagé avec la grille du Grand Degré.
    # Respecter la même limite que scripts/bourg_nav.py et Construction/zones.py.
    i0, j0 = round((19.36-b.y0)/b.pas), round((48.06-b.x0)/b.pas)
    for i in range(i0-30, i0+31):
        for j in range(j0-58, j0+59):
            x,y = b.x0+b.pas*j, b.y0+b.pas*i
            for k in (0,1):
                z = int(hauteurs[k,i+1,j+1])
                if z and not b.sol(x,y,z*.001):
                    hauteurs[k,i+1,j+1] = 0
    libres = int(np.count_nonzero(hauteurs))
    valeurs = memoryview(hauteurs.ravel())
    couche = h*w
    departs = [p for p in ((i0+1)*w+j0+1, couche+(i0+1)*w+j0+1)
               if abs(valeurs[p]-53699) <= 234]
    if len(departs) != 1:
        raise ValueError("Le départ au Châtelet est bloqué ou ambigu.")
    voisins = (1,w,-1,-w)
    if diagonales:
        voisins += (w+1,w-1,-w+1,-w-1)

    def visiter(depart):
        file = deque([(depart,valeurs[depart])])
        valeurs[depart] = 0
        total = 0
        while file:
            p,z = file.popleft()
            total += 1
            for d in voisins:
                q = p+d
                niveau = valeurs[q]
                if abs(niveau-z) > 234:
                    q = q-couche if q >= couche else q+couche
                    niveau = valeurs[q]
                    if abs(niveau-z) > 234:
                        continue
                valeurs[q] = 0
                file.append((q,niveau))
        return total

    relies = visiter(departs[0])
    ilots = []
    for idx in np.flatnonzero(hauteurs):
        if valeurs[idx]:
            _, i, j = np.unravel_index(idx, hauteurs.shape)
            xyz = [round(float(x),3) for x in (b.x0+(j-1)*b.pas,b.y0+(i-1)*b.pas,valeurs[idx]*.001)]
            ilots.append(dict(exemple=xyz, cellules=visiter(int(idx))))
    if relies + sum(x['cellules'] for x in ilots) != libres:
        raise ValueError("Décompte des composantes incohérent")
    return dict(praticables=libres, relies=relies, isoles=libres-relies, ilots=ilots)


def controler(scripts, sortie, fichiers):
    source = scripts / "bourg.npz"
    if sortie.exists() or sortie.with_suffix(".json").exists():
        raise FileExistsError(f"Choisir une sortie neuve pour {sortie}")
    origine = Path(__file__).resolve().parents[1]/"Construction"/"Bourg"/"integre"
    with np.load(source, allow_pickle=False) as f:
        grille = dict(f)
    bilan = appliquer_retraits(grille, fichiers)
    if bilan["hors_bourg"]:
        print("Positions hors grille non modifiées", bilan["hors_bourg"], file=sys.stderr)
    with TemporaryDirectory() as tmp:
        dossier = Path(tmp)/"scripts"
        shutil.copytree(scripts,dossier,ignore=shutil.ignore_patterns("__pycache__","bourg.npz"))
        for nom in ("virées.npz","verifier_bourg.py"):
            shutil.copyfile(origine/nom,dossier/nom)
        copie = dossier/"bourg.npz"
        np.savez_compressed(copie, **grille)
        with np.load(source) as initial, np.load(copie) as relu:
            for cle in initial:
                if cle == "blocks":
                    avant, apres = initial[cle], relu[cle]
                    change = avant != apres
                    if np.count_nonzero(change) != bilan["retraits"] or np.any(apres[change]):
                        raise ValueError("Des cellules inattendues ont été modifiées.")
                elif not np.array_equal(initial[cle], relu[cle]):
                    raise ValueError(f"Le champ {cle} a changé.")
        tests = {}
        for test in (["verifier_bourg.py"], ["reseau.py","verifier"], ["pilote.py"]):
            r = subprocess.run([sys.executable, "-E", "-B", *test], cwd=dossier,
                               capture_output=True, text=True)
            if r.returncode:
                raise RuntimeError(r.stdout+r.stderr)
            tests[test[0]] = r.stdout.splitlines()
            print(r.stdout.strip())
        bilan["tests"] = tests
        with np.load(dossier/"guide.npz") as f, np.load(dossier/"trajet.npz") as t:
            chemin = f["chemin"]
            # reseau.route() produit les pas après le point de départ de la baie.
            trajet = np.vstack((grille["path"][0], t["xyz"][:len(chemin)-1]))
            if not np.allclose(chemin, trajet, atol=.000001, rtol=0):
                raise ValueError("Le guide et le trajet recalculé divergent.")
            bilan["positions_guide"] = len(chemin)
        spec = importlib.util.spec_from_file_location("bourg_nav", dossier/"bourg_nav.py")
        b = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(b)
        for diagonales in (False,True):
            bilan["voisins_8" if diagonales else "voisins_4"] = composantes(b,diagonales)
        bilan["origine_sha256"] = hashlib.sha256(source.read_bytes()).hexdigest()
        bilan["resultat_sha256"] = hashlib.sha256(copie.read_bytes()).hexdigest()
        sortie.parent.mkdir(exist_ok=True,parents=True)
        with sortie.open('xb') as f:
            f.write(copie.read_bytes())
        with sortie.with_suffix(".json").open('x',encoding='utf-8') as f:
            json.dump(bilan, f, ensure_ascii=False, indent=2)
            f.write('\n')
        return bilan


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("scripts", type=Path, help="Dossier scripts original de la maquette")
    p.add_argument("sortie", type=Path, help="Nouveau fichier bourg.npz")
    p.add_argument("impasses", nargs="+", type=Path, help="Fichiers impasses issus de la scène corrigée")
    args = p.parse_args()
    r = controler(args.scripts, args.sortie, args.impasses)
    print("Retraits",r["retraits"],"Îlots à quatre et huit voisins",
          len(r["voisins_4"]["ilots"]),len(r["voisins_8"]["ilots"]))
