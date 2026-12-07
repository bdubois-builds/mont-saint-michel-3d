#!/usr/bin/env python3
"""Récupère les fichiers publics du Mont-Saint-Michel avec reprise et vérification."""
import argparse
from contextlib import contextmanager
import ctypes
import errno
import hashlib
import http.client
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import unicodedata
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen

VERSION = "v1.0.0"
URL = "https://github.com/bdubois-builds/mont-saint-michel-3d/releases/download/v1.0.0/"
CATALOGUE = Path(__file__).resolve().with_name("catalogue.json")
GROUPES = ("blender", "unreal", "geodesie", "cameras", "films", "masters",
           "son", "rushes", "exr", "references")
VERROU = ".mont-saint-michel-recuperation.lock"
BLOC = 1024 * 1024


def composants(texte):
    """Accepte des chemins relatifs également utilisables sur macOS et Windows."""
    if not isinstance(texte, str) or not texte:
        raise ValueError("Nom ou chemin vide dans le catalogue.")
    parties = texte.split("/")
    for partie in parties:
        if (not partie or partie in (".", "..") or partie.endswith((".", " "))
                or re.search(r'[\x00-\x1f\x7f<>:"\\|?*]', partie)
                or re.fullmatch(r"(?:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\..*)?",
                                partie, re.IGNORECASE)):
            raise ValueError(f"Chemin interdit dans le catalogue : {texte!r}")
    return parties


def charger():
    donnees = json.loads(CATALOGUE.read_text(encoding="utf-8"))
    if donnees["version"] != VERSION or not isinstance(donnees["fichiers"], list):
        raise ValueError("Version ou structure du catalogue incorrecte.")
    chemins = set()
    noms = set()
    repertoires = set()
    for f in donnees["fichiers"]:
        nom = f["nom"]
        if len(composants(nom)) != 1:
            raise ValueError(f"Nom de téléchargement invalide : {nom!r}")
        parties = composants(f["chemin"])
        cle = PurePosixPath(*(unicodedata.normalize("NFC", p).casefold() for p in parties))
        if (cle in chemins or any(p.endswith(".part") or p == VERROU for p in cle.parts)
                or nom in noms or f["groupe"] not in GROUPES
                or type(f["octets"]) is not int or f["octets"] < 0
                or not isinstance(f["sha256"], str) or not re.fullmatch(r"[a-fA-F0-9]{64}", f["sha256"])):
            raise ValueError(f"Entrée de catalogue invalide ou en double : {nom!r}")
        chemins.add(cle)
        repertoires.update(cle.parents)
        noms.add(nom)
    if chemins & repertoires:
        raise ValueError("Un chemin du catalogue désigne à la fois un fichier et un dossier.")
    return donnees["fichiers"]


def etat(path):
    """Refuse de traverser un lien, y compris un lien cassé ou une jonction Windows."""
    try:
        st = path.lstat()
    except FileNotFoundError:
        return None
    if stat.S_ISLNK(st.st_mode) or getattr(st, "st_file_attributes", 0) & 0x400:
        raise ValueError(f"Lien symbolique ou jonction refusé : {path}")
    return st


def fichier_ordinaire(path):
    st = etat(path)
    if st is not None and not stat.S_ISREG(st.st_mode):
        raise ValueError(f"Fichier ordinaire attendu : {path}")
    return st


@contextmanager
def verrouiller(dossier):
    path = dossier / VERROU
    fichier_ordinaire(path)
    with path.open("a+b") as fichier:
        try:
            if os.name == "nt":
                import msvcrt
                fichier.seek(0)
                msvcrt.locking(fichier.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(fichier.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise ValueError(f"Destination déjà utilisée ou verrouillage indisponible : {dossier}") from exc
        yield  # La fermeture du descripteur libère le verrou même après interruption.


def conforme(path, f):
    st = fichier_ordinaire(path)
    if st is None or st.st_size != f["octets"]:
        return False
    digest = hashlib.sha256()
    with path.open("rb") as flux:
        for bloc in iter(lambda: flux.read(BLOC), b""):
            digest.update(bloc)
    return digest.hexdigest() == f["sha256"].lower()


def publier(source, cible):
    """Promotion atomique sans écrasement, y compris sur une clé exFAT sous macOS."""
    if os.name == "nt":
        os.rename(source, cible)  # Windows refuse toute destination existante.
        return
    libc = ctypes.CDLL(None, use_errno=True)
    a, b = os.fsencode(source), os.fsencode(cible)
    if sys.platform == "darwin" and hasattr(libc, "renamex_np"):
        resultat = libc.renamex_np(a, b, 0x4)  # RENAME_EXCL
    elif sys.platform.startswith("linux") and hasattr(libc, "renameat2"):
        resultat = libc.renameat2(-100, a, -100, b, 1)  # AT_FDCWD et RENAME_NOREPLACE
    else:
        resultat = None
    if resultat == 0:
        return
    if resultat is not None:
        code = ctypes.get_errno()
        if code not in (errno.ENOSYS, errno.EINVAL, errno.EOPNOTSUPP):
            raise OSError(code, os.strerror(code), str(cible))
    os.link(source, cible)
    source.unlink()


def recevoir(url, partiel, taille):
    st = fichier_ordinaire(partiel)
    if st and st.st_nlink > 1:
        raise ValueError(f"Liens physiques multiples sur le fichier partiel : {partiel}")
    position = st.st_size if st else 0
    if position > taille:
        raise ValueError(f"Fichier partiel trop grand, à déplacer avant reprise : {partiel}")
    if taille == 0 and not st:
        partiel.touch(exist_ok=False)
    demander_plage = position > 0
    while position < taille:
        headers = {"User-Agent": "mont-saint-michel-3d/1.0", "Accept-Encoding": "identity"}
        if demander_plage:
            headers["Range"] = f"bytes={position}-"
        try:
            reponse = urlopen(Request(url, headers=headers), timeout=90)
        except HTTPError as exc:
            if exc.code == 416 and demander_plage:
                exc.close()
                demander_plage = False
                continue
            raise
        with reponse:
            if reponse.headers.get("Content-Encoding", "identity").lower() != "identity":
                raise ValueError("Encodage HTTP incompatible avec la reprise par octets.")
            if reponse.status == 206:
                plage = re.fullmatch(r"bytes (\d+)-(\d+)/(\d+)", reponse.headers.get("Content-Range", ""))
                if not plage:
                    raise ValueError("En-tête Content-Range absent ou illisible.")
                debut, fin, total = map(int, plage.groups())
                attendu = position if demander_plage else 0
                if debut != attendu or total != taille or not debut <= fin < taille:
                    raise ValueError("Plage HTTP incohérente avec le catalogue et la copie locale.")
            elif reponse.status == 200:
                debut, fin = 0, taille - 1
            else:
                raise ValueError(f"Réponse HTTP inattendue : {reponse.status}")
            longueur = fin - debut + 1
            annoncee = reponse.headers.get("Content-Length")
            if annoncee is not None and int(annoncee) != longueur:
                raise ValueError("La taille annoncée par le serveur contredit le catalogue.")
            with partiel.open("ab" if debut else "wb") as sortie:
                if sortie.tell() != debut:
                    raise ValueError("La taille du fichier partiel a changé.")
                reste = longueur
                while reste:
                    bloc = reponse.read(min(BLOC, reste))
                    if not bloc:
                        raise OSError(f"Transfert interrompu, reprise possible : {partiel}")
                    sortie.write(bloc)
                    reste -= len(bloc)
                if reponse.read(1):
                    raise ValueError("La réponse HTTP dépasse la plage annoncée.")
        position = fin + 1
        demander_plage = True


def recuperer(dossier, f):
    parent = dossier
    parties = composants(f["chemin"])
    for composant in parties[:-1]:
        parent = parent / composant
        st = etat(parent)
        if st is None:
            parent.mkdir()
        elif not stat.S_ISDIR(st.st_mode):
            raise ValueError(f"Ce chemin n’est pas un dossier : {parent}")
    cible = parent / parties[-1]
    if fichier_ordinaire(cible) is not None:
        if conforme(cible, f):
            return "Déjà vérifié"
        raise ValueError(f"Un fichier différent est déjà présent et a été conservé : {cible}")
    partiel = cible.with_name(cible.name + ".part")
    recevoir(URL + quote(f["nom"], safe=""), partiel, f["octets"])
    if not conforme(partiel, f):
        partiel.unlink()
        raise ValueError(f"Empreinte SHA-256 incorrecte, téléchargement rejeté : {f['nom']}")
    publier(partiel, cible)
    return "Téléchargé et vérifié"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lister", action="store_true", help="Afficher les fichiers sélectionnés sans téléchargement.")
    choix = parser.add_mutually_exclusive_group()
    choix.add_argument("--groupe", nargs="+", action="extend", choices=GROUPES, help="Sélectionner un ou plusieurs groupes.")
    choix.add_argument("--tout", action="store_true", help="Sélectionner l’ensemble du catalogue.")
    parser.add_argument("--destination", type=Path, default=Path("Mont-Saint-Michel"),
                        help="Dossier de restauration (par défaut : Mont-Saint-Michel).")
    args = parser.parse_args()
    if not (args.lister or args.groupe or args.tout):
        parser.error("Choisissez --lister, --groupe ou --tout.")
    try:
        fichiers = [f for f in charger() if not args.groupe or f["groupe"] in args.groupe]
        if args.groupe and set(args.groupe) - {f["groupe"] for f in fichiers}:
            raise ValueError("Un groupe demandé est absent de cette édition.")
        if not fichiers:
            raise ValueError("Le catalogue ne comporte aucun fichier sélectionné.")
        print(f"{len(fichiers)} fichiers · {sum(f['octets'] for f in fichiers):,} octets".replace(",", " "))
        if args.lister:
            for f in fichiers:
                print(f"{f['groupe']:12} {f['octets']:>14}  {f['chemin']}")
            return
        dossier = args.destination.resolve()
        dossier.mkdir(parents=True, exist_ok=True)
        with verrouiller(dossier):
            for f in fichiers:
                print(f"Vérification ou téléchargement de {f['chemin']}…", flush=True)
                print(f"{recuperer(dossier, f)} : {f['chemin']}", flush=True)
    except (OSError, ValueError, KeyError, TypeError, http.client.HTTPException) as exc:
        parser.exit(1, f"Échec — {exc}\n")
    except KeyboardInterrupt:
        parser.exit(130, "Interrompu. Relancez la même commande pour reprendre.\n")


if __name__ == "__main__":
    main()
