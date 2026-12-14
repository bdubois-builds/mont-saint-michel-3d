"""Publier sur GitHub Releases les vidéos restaurées, sans les réencoder.

Simulation locale    python3 publier.py Films
Envoi et contrôle    python3 publier.py Films --publier
Prérequis de l'envoi : gh authentifié sur github.com avec les droits du dépôt.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

REPO = "bdubois-builds/mont-saint-michel-3d"
TAG = "entre-pierre-lumiere-v9"
URL = "https://github.com/" + REPO + "/releases/tag/" + TAG
TITRE = "Mont-Saint-Michel · Entre la pierre et la lumière · Vidéos V9"
MARQUE = "<!-- mont-saint-michel:films:entre-pierre-lumiere-v9 -->"


def empreinte(flux):
    h = hashlib.sha256()
    for buf in iter(lambda: flux.read(1048576), b""):
        h.update(buf)
    return h.hexdigest()


def preparer(index, dossier):
    catalogue = json.loads(Path(index).read_text(encoding="utf-8"))
    racine = Path(dossier).resolve(strict=True)
    if catalogue["version"] != 1 or not catalogue["files"]:
        raise ValueError("Index absent, vide ou inconnu")
    videos, noms, connus = [], set(), set()
    for v in catalogue["files"]:
        nom, sha = v["name"], v["sha256"]
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*\.(?:mp4|mov)", nom, re.I):
            raise ValueError("Nom de vidéo invalide " + nom)
        if nom.casefold() in noms or sha in connus:
            raise ValueError("Doublon dans le catalogue " + nom)
        if not re.fullmatch(r"[0-9a-f]{64}", sha):
            raise ValueError("Empreinte invalide " + nom)
        noms.add(nom.casefold())
        connus.add(sha)
        fichier = (racine / v["group"] / nom).resolve(strict=True)
        if racine not in fichier.parents or not fichier.is_file() or fichier.name != nom:
            raise ValueError("Emplacement invalide " + nom)
        with fichier.open("rb") as flux:
            if fichier.stat().st_size != v["bytes"] or empreinte(flux) != sha:
                raise ValueError("Taille ou empreinte SHA-256 incorrecte pour " + nom)
        videos.append({**v, "fichier": fichier})
    return videos


def notes(videos):
    lignes = [MARQUE, "## Entre la pierre et la lumière", "",
              "Chaque fichier vidéo se télécharge séparément. Les rushes muets permettent de refaire le mixage.", "",
              "| Version | Fichier | Définition | Images par seconde | Durée |",
              "|---|---|---|---:|---:|"]
    for v in sorted(videos, key=lambda v: (v["group"], v["name"])):
        lignes.append(f"| {v['group']} | [{v['name']}](https://github.com/{REPO}/releases/download/{TAG}/{v['name']}) | "
                      f"{v['width']} × {v['height']} | {v['fps']:g} | {v['seconds']:g} s |")
    lignes += ["", "<details><summary>Empreintes SHA-256</summary>", "", "```text"]
    lignes.extend(v["sha256"] + "  " + v["name"] for v in videos)
    lignes += ["```", "", "</details>", "",
               "Projet Mont-Saint-Michel 3D · bdubois-builds. Extérieurs adaptés du relevé de Drones-Center pour le Centre des monuments nationaux (CC BY 4.0). Données IGN et contributeurs d’OpenStreetMap. Voir les crédits et les licences du projet."]
    return "\n".join(lignes)


class GitHub:
    """L'authentification est intégralement gérée par GitHub CLI."""
    def __init__(self):
        self.gh = shutil.which("gh")
        if not self.gh:
            raise OSError("Installer GitHub CLI puis lancer gh auth login --hostname github.com")
        self.env = dict(os.environ, GH_HOST="github.com", GH_PROMPT_DISABLED="1", GH_PAGER="cat")

    def appel(self, *args, cwd=None):
        return subprocess.check_output([self.gh, *args], env=self.env, cwd=cwd, text=True)

    def pages(self, chemin):
        for i in range(1, 10001):
            items = json.loads(self.appel("api", f"repos/{REPO}/{chemin}?per_page=100&page={i}"))
            if not isinstance(items, list):
                raise ValueError("Réponse inattendue de GitHub")
            yield from items
            if len(items) < 100:
                return
        raise ValueError("Trop de pages GitHub")

    def edition(self):
        editions = [r for r in self.pages("releases") if r["tag_name"] == TAG]
        if len(editions) > 1:
            raise ValueError("Plusieurs éditions utilisent ce tag")
        return editions[0] if editions else None

    def assets(self, ident):
        return list(self.pages(f"releases/{int(ident)}/assets"))

    def creer(self, videos):
        self.appel("release", "create", TAG, "-R", REPO, "--draft", "--title", TITRE,
                   "--notes", notes(videos))

    def envoyer(self, v):
        # Le répertoire parent peut contenir des espaces ou un dièse.
        self.appel("release", "upload", TAG, "-R", REPO, "./" + v["name"],
                   cwd=v["fichier"].parent)

    def publier(self):
        self.appel("release", "edit", TAG, "-R", REPO, "--draft=false", "--latest=false")

    def telecharger_sha(self, ident):
        # Les anciens assets ne portent pas toujours une empreinte dans l'API.
        cmd = [self.gh, "api", f"repos/{REPO}/releases/assets/{int(ident)}",
               "-H", "Accept: application/octet-stream"]
        with subprocess.Popen(cmd, stdout=subprocess.PIPE, env=self.env) as proc:
            h = empreinte(proc.stdout)
            if proc.wait():
                raise RuntimeError("Impossible de vérifier le fichier distant")
        return h


def manquants(gh, ident, videos, cache):
    attendus = {v["name"].casefold(): v for v in videos}
    tailles = {v["bytes"] for v in videos}
    par_sha = {v["sha256"]: v["name"] for v in videos}
    absents = dict(attendus)
    for a in gh.assets(ident):
        nom = a["name"]
        cle = nom.casefold()
        if cle not in attendus and a["size"] not in tailles:
            continue
        if cle in attendus and (cle not in absents or a["state"] != "uploaded"
                              or nom != attendus[cle]["name"] or a["size"] != attendus[cle]["bytes"]):
            raise ValueError("Fichier distant incompatible, aucun écrasement de " + nom)
        if a["state"] != "uploaded":
            continue
        digest = a.get("digest") or ""
        if re.fullmatch(r"sha256:[0-9a-fA-F]{64}", digest):
            sha = digest[7:].lower()
        else:
            key = (a["id"], a.get("updated_at"), a["size"])
            if key not in cache:
                cache[key] = gh.telecharger_sha(a["id"])
            sha = cache[key]
        if cle in attendus:
            if sha != attendus[cle]["sha256"]:
                raise ValueError("Empreinte distante différente, aucun écrasement de " + nom)
            absents.pop(cle)
        elif sha in par_sha:
            raise ValueError("Contenu déjà en ligne sous un autre nom, aucun doublon de " + nom)
    return list(absents.values())


def transferer(gh, videos):
    edition = gh.edition()
    if not edition:
        gh.creer(videos)
        edition = gh.edition()
    if not edition:
        raise RuntimeError("Le brouillon créé reste introuvable. Relancer pour reprendre.")
    if edition["draft"] and MARQUE not in (edition.get("body") or ""):
        raise ValueError("Ce tag correspond à un autre brouillon. Aucune modification.")
    ident = edition["id"]
    cache = {}
    reste = manquants(gh, ident, videos, cache)
    print(len(videos) - len(reste), "vidéos déjà en ligne et vérifiées.")
    for i, v in enumerate(reste, 1):
        print(f"[{i}/{len(reste)}] {v['name']}", flush=True)
        gh.envoyer(v)
    if manquants(gh, ident, videos, cache):
        raise RuntimeError("Envoi incomplet. Relancer le script pour reprendre.")
    etat = gh.edition()
    if not etat or etat["id"] != ident:
        raise RuntimeError("L’édition a changé pendant le contrôle")
    if etat["draft"]:
        if MARQUE not in (etat.get("body") or ""):
            raise RuntimeError("Le brouillon a changé pendant le contrôle")
        gh.publier()
        etat = gh.edition()
        if not etat or etat["id"] != ident or etat["draft"]:
            raise RuntimeError("La publication n’est pas confirmée")
    print(len(videos), "vidéos publiées et vérifiées.", URL)


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("dossier", type=Path, nargs="?", default=Path("Films"))
    cli.add_argument("--index", type=Path, default=Path(__file__).resolve().with_name("index.json"))
    cli.add_argument("--publier", action="store_true", help="Envoyer les originaux sur " + URL)
    options = cli.parse_args()
    videos = preparer(options.index, options.dossier)
    print(len(videos), "originaux vérifiés,", sum(v["bytes"] for v in videos), "octets.")
    if not options.publier:
        print("Simulation locale sans envoi. Pour publier, ajouter --publier.")
        return
    transferer(GitHub(), videos)


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as exc:
        sys.exit(f"GitHub CLI a signalé une erreur (code {exc.returncode}). Vérifier la connexion et les droits sur {REPO}, puis relancer.")
    except (OSError, ValueError, RuntimeError, KeyError) as exc:
        sys.exit(str(exc))
