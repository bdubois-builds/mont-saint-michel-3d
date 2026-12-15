# Traverse • révision des extérieurs de l’abbaye

Les modules de `scripts` s’appliquent au fichier complet issu du contrôle 150 ou à celui de la revue 360. La commande reconstruit les reprises dans une **nouvelle copie**. Le fichier Blender d’origine du dépôt, en amont de ces étapes, doit d’abord passer par les révisions précédentes. Les sources et les mesures de cette révision figurent dans `Traverse/Revision/Drone`. Les images, les ressources de marche et les livrables sont réunis dans l’archive de la revue.

## Reconstruire la scène

Exécuter les commandes depuis le dossier qui contient ce fichier. Utiliser Python 3.11 avec le module `bpy` 4.5.17 et NumPy. Adapter les chemins d’entrée. Pour préserver les comptes rendus de la livraison, travailler dans un répertoire distinct. Le script contrôle les empreintes des entrées et refuse d’écraser la sortie. Les opérations se font successivement, avec une seule scène en mémoire. Il faut compter environ 13 Gio en cours de rendu sur CPU.

```sh
mkdir -p essai/mesures
cp mesures/inventaire-avant.json essai/mesures/
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1
python scripts/integrer.py /chemin/Traverse-150-lancette.blend essai/Traverse-Drone.blend
python scripts/valider.py essai/Traverse-Drone.blend
```

On peut aussi donner en entrée `Abbaye-360/Traverse/Traverse.blend`. Dans ce cas, le script dégage d’abord la lancette est du réfectoire. La copie du contrôle 150 contient déjà cette clé de forme. Les empreintes autorisées figurent dans `integrer.py`. Les bas-reliefs sont fournis dans `sculptures.npz`. Le script `tailler.py` en décrit la construction, sans intervenir au chargement de la maquette. Le résultat de chaque module est inscrit dans `essai/mesures/reprises.json`. Les fichiers Blender sauvegardés lors de deux exécutions peuvent avoir des empreintes différentes.

La grille du bourg livrée avec la révision contient les altitudes des nouvelles marches de Saint-Pierre. Pour la reconstruire depuis les sources, copier le **dossier de marche de la revue 360** dans le répertoire d’essai. Le fichier `bourg.npz` d’entrée a pour empreinte SHA-256 `00f3279470166c710f78b0fb50d36c131349d3e01993b8485fc5f6eb0121e56e`. Donner des chemins différents pour la grille précédente et la grille corrigée. Les commandes suivantes utilisent une copie des ressources de circulation.

```sh
base=/chemin/Abbaye-360/Traverse
mkdir -p essai/Revision essai/Construction
cp -R "$base/scripts" essai/
cp "$base/Construction/"*.py "$base/Construction/trajet.npz" "$base/Construction/passages.cpp" essai/Construction/
cp "$base/Revision/verifier_instances.py" essai/Revision/
python scripts/parvis.py essai/Traverse-Drone.blend "$base/scripts/bourg.npz" essai/scripts/bourg.npz
python scripts/geotest.py essai essai/Traverse-Drone.blend
```

Pour vérifier directement **l’archive livrée** après extraction, exécuter `python scripts/geotest.py . Traverse-Drone.blend` depuis sa racine. Le test compile `passages.cpp` avec un compilateur C++17 et travaille dans une copie temporaire.

## Refaire les images

Pour un contrôle isolé, donner les identifiants souhaités en fin de ligne. Le script utilise le moteur Cycles, la caméra et l’exposition de chaque prise à l’image 398. Le premier argument est la scène. Le deuxième est le répertoire de sortie. La scène reste inchangée.

```sh
python scripts/cameras.py essai/Traverse-Drone.blend essai/test 01-mer 02-ouest 03-haut 04-degre
```

Pour reconstruire tout le dossier, travailler dans une **copie de l’archive complète**. Les commandes suivantes remplacent les PNG, les mesures et les deux documents de cette copie. Les fichiers de la livraison dans `photos`, `mesures/etape`, `mesures/references.json`, `mesures/inventaire-apres.json` et `mesures/film.json` sont nécessaires pour la publication. Pour publier une autre intégration, actualiser aussi les mesures issues de `valider.py`. La copie du contrôle 150 est nécessaire pour recalculer le témoin exact.

```sh
python scripts/cameras.py /chemin/Traverse-150-lancette.blend avant
python scripts/cameras.py Traverse-Drone.blend apres --campagne
python scripts/soleil.py Traverse-Drone.blend eclairage
python scripts/viser.py Traverse-Drone.blend
python scripts/mesurer.py
python scripts/album.py
python scripts/livret.py
```

Les trois dernières commandes utilisent NumPy, Pillow et ReportLab. Le livret emploie les polices DejaVu Sans et Serif du répertoire Linux `/usr/share/fonts/truetype/dejavu`. Le HTML incorpore les PNG et les photos du dossier sans passer par un service distant. Chaque paire a le même cadrage, le même nombre d’échantillons et la même exposition. Les fichiers JSON conservent notamment les positions en mètres, les quaternions et les focales en millimètres. Les mesures de signal sont faites après la transformation d’affichage.

## Repères

- Les notes des modules décrivent les hypothèses de restitution. Lire en priorité `refectoire.md`, `cloitre_ext.md`, `transept.md`, `grisaille.md`, `beffroi.md`, `lumiere.md` et `rose_sud.md`.
- `prises.json` et `legendes.txt` décrivent les 61 points de vue. Les cadrages du vol sont des estimations à partir des silhouettes visibles sur les captures transmises.
- `mesures/references.json` conserve le diagnostic **antérieur**, l’auteur, la source, la licence et l’empreinte de chaque cliché. Les observations sur les versions révisées sont dans les légendes.
- Conserver la licence et les crédits du projet Traverse et des photographies avec toute redistribution.
