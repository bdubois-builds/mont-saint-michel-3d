"""Vérifie les bornes inclusives des lots et, sur demande, l’intégrité des MOV."""
import argparse
import hashlib
import json
from pathlib import Path


def empreinte(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def verifier(dossier, film, images, rushes=None):
    if not dossier.is_dir() or any(n < 1 for n in images):
        raise ValueError("Répertoire de manifestes ou durées de plans invalides.")
    par_plan = {n: [] for n in range(1, len(images) + 1)}
    for fichier in sorted(dossier.iterdir()):
        if fichier.name.startswith(".") or fichier.suffix != ".json":
            continue
        data = json.loads(fichier.read_text(encoding="utf-8"))
        if data["film"] != film:
            continue
        plan, debut, fin = data["shot"], data["first"], data["last"]
        if any(type(x) is not int for x in (plan, debut, fin)):
            raise ValueError(f"{fichier.name} utilise des bornes non entières.")
        if plan not in par_plan or debut < 1 or fin < debut:
            raise ValueError(f"{fichier.name} contient une plage invalide.")
        if data["stem"] != fichier.stem:
            raise ValueError(f"Le nom du manifeste et son identifiant divergent dans {fichier.name}.")
        par_plan[plan].append((debut, fin, fichier, data))

    for plan, lots in par_plan.items():
        prochain = 1
        for debut, fin, fichier, contenu in sorted(lots, key=lambda lot: lot[:2]):
            if debut != prochain:
                raise ValueError(f"Plan {plan}, image attendue {prochain}, reçue {debut} ({fichier.name}).")
            prochain = fin + 1
            if rushes is not None:
                mov = rushes / (fichier.stem + ".mov")
                attendu = contenu["files"][mov.name]
                if mov.stat().st_size != attendu["octets"] or empreinte(mov) != attendu["sha256"]:
                    raise ValueError(f"Taille ou empreinte incorrecte pour {mov.name}.")
        attendu = images[plan - 1]
        if prochain - 1 != attendu:
            raise ValueError(f"Plan {plan}, {prochain - 1} images reçues sur {attendu}.")
    return sum(map(len, par_plan.values()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dossier", type=Path)
    parser.add_argument("film")
    parser.add_argument("--images", required=True, nargs="+", type=int,
                        help="Nombre prévu d’images de chacun des plans, dans l’ordre narratif.")
    parser.add_argument("--rushes", type=Path, help="Répertoire des rushes MOV à relire et hacher.")
    args = parser.parse_args()
    try:
        nombre = verifier(args.dossier, args.film, args.images, args.rushes)
    except (KeyError, OSError, ValueError, TypeError) as exc:
        parser.exit(1, f"Échec du contrôle — {exc}\n")
    detail = " Les empreintes des MOV concordent." if args.rushes is not None else ""
    print(f"{args.film} — {nombre} lots, {len(args.images)} plans, {sum(args.images)} images.{detail}")


if __name__ == "__main__":
    main()
