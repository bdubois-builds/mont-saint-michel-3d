# Reprendre la construction V57

Pour consulter la maquette, suivre le [mode d’emploi](../README.md). Les opérations ci-dessous sont destinées à la fabrication et à l’audit. Travailler dans une copie du dossier V57 pour conserver les empreintes d’origine. Les résultats intermédiaires sont écrits dans le dossier courant.

## Environnement

La construction utilise Python 3.11 avec le module bpy 4.5.17 et NumPy. L’audit utilise Python avec NumPy, SciPy, Pillow, ReportLab et PyMuPDF. Le contrôle du navigateur utilise Playwright et Chromium. Les modules raster se compilent avec un compilateur C++ moderne. Le film requiert FFmpeg avec libx264 et ffprobe. Le carnet attend Open Sans et Liberation Serif dans les dossiers de polices de Debian.

Lancer depuis V57. Définir `b` avec le chemin de l’interpréteur Python qui charge bpy, `src` avec le chemin absolu de la scène V56 et `dst` avec le chemin de la scène V57. La bibliothèque commune doit se trouver à deux niveaux au-dessus de chaque scène, dans `Tournage`. Les deux commandes de téléchargement peuvent partager ce répertoire. Les empreintes de la bibliothèque sont identiques.

```sh
export PYTHONPATH="$PWD/Atelier"
export b="/chemin/vers/python-avec-bpy"
export src="$PWD/Levant/Scenes/Mont-V56.blend"
export dst="$PWD/Atlas/Scenes/Mont-V57.blend"
mkdir -p cache Reperes Images Mesures Atlas/Scenes
g++ -std=c++17 -O3 -fPIC -shared Atelier/relief.cpp -o relief.so
g++ -std=c++17 -O3 -fPIC -shared Atelier/lentille.cpp -o lentille.so
```

Le nuage réduit `ign.npz`, la table historique `v46.json`, les profils des verrières `Mesures/baies.json` et l’assise `Mesures/talus.npz` sont livrés. Les coordonnées des échos sont en centimètres. En mètres, ajouter 367 760 à x et 6 846 810 à y pour obtenir le Lambert-93. Z est une altitude NGF-IGN69. Les coordonnées `u_nef` et `v_nord` sont dans le repère tourné de l’abbatiale.

## Contrôler ou reconstruire

Pour vérifier la scène téléchargée, exécuter `"$b" Atelier/integrer.py "$dst"`. Le programme vérifie notamment la bibliothèque, les collections, les déformations des campagnes antérieures, les sept maillages rendus locaux et les 2 304 positions de caméra. Vérifier l’extrait déjà téléchargé avec `"$b" Atelier/extrait.py`.

Pour **reconstruire depuis V56** dans une autre copie, la destination doit être libre. L’entrée V56 a pour empreinte `c051de8c67a5e8b0f465a066770990240ab9ca0fe7059e62f3bd22a24f00abf3`. Le script de la [V56 figée](https://github.com/bdubois-builds/mont-saint-michel-3d/tree/cad7372f5464c784b1f54bed5368595ace46705f/Films/Archives/V56) permet de la récupérer.

```sh
"$b" Atelier/integrer.py "$src" "$dst"
"$b" Atelier/integrer.py "$dst"
"$b" Atelier/extrait.py "$dst"
"$b" Atelier/extrait.py
```

Le chemin de construction inclut le recalage radial de Gabriel et la protection des deux raccords de toiture. Les scripts `liaisons.py` et `retoit.py` décrivent les corrections opérées sur des états intermédiaires identifiés par leur empreinte. Ne pas les appliquer une deuxième fois. Une nouvelle sauvegarde Blender peut produire une empreinte binaire différente. `Mesures/master.sha256` et `Mesures/extrait.sha256` dans la distribution authentifient les fichiers publiés.

## Recalculer le diagnostic

Renseigner `glb` avec le fichier source Drones-Center de 2022, dont la taille exclut l’inclusion dans l’atelier. Sa géométrie et sa version importent pour le calage. Les résultats nécessaires à la lecture sont déjà inclus. Les vues du relevé ont leur propre [crédit](../Droits/Atlas.md).

```sh
"$b" Atelier/inspection.py "$src" avant
"$b" Atelier/integrer.py "$dst" --atlas
for phase in avant apres
do
    python3 Atelier/altitude.py "$phase"
    python3 Atelier/territoire.py "$phase"
    python3 Atelier/paralleles.py "$phase"
done
python3 Atelier/contrepoint.py "$glb"
python3 Atelier/contrepoint.py fin
python3 Atelier/disques.py fin
python3 Atelier/suivi.py
python3 Atelier/franchissements.py
python3 Atelier/verifier_solins.py
python3 Atelier/gabriel.py
python3 Atelier/rayon.py
python3 Atelier/carte.py
python3 Atelier/reperage.py
python3 Atelier/profils.py
python3 Atelier/rives.py
python3 Atelier/groupes.py
```

* Les numéros G du carnet se rapportent toujours à la première détection. Les numéros de `ecarts-apres.csv` sont propres au second classement. Utiliser `correspondance.csv` pour les rapprocher.
* `franchissements.csv` identifie les retours qui changent de côté au seuil d’un mètre. `epreuve-solins.csv` conserve les 78 points de l’essai intermédiaire, avant restitution des toitures. Dans ce seul fichier, la colonne dz_v57 décrit l’essai. `solins.csv` sépare les états dans ses colonnes dz_essai et dz_v57.
* Pour les murs, les lignes de la grille de 10 cm sont balayées selon les axes est-ouest et nord-sud. Les crêtes sont retenues sur des objets nommés et un creux d’au moins 22,4 cm. Les coupes sont groupées par proximité. Un témoin réel proche du milieu est choisi par groupe. La largeur sur cet axe peut différer de la distance perpendiculaire aux murs. Les échos sont pris à 20 cm de part et d’autre. Un creux absent du relevé peut être plus petit que sa résolution. Il faut encore voir les deux côtés du mur.

## Images, film et carnet

Les comparaisons utilisent les mêmes objectifs et directions lumineuses dans chaque paire. Pour rendre la maquette dans la mémoire disponible, le programme utilise l’union des objets visibles sur les deux états. Il écarte des détails lointains et des arbres au premier plan. La scène principale les conserve. Le premier plan du film cadre la façade sud de près. La vue fixe `Grand-Ile` inclut toute la flèche.

```sh
"$b" Atelier/visibles.py "$src" avant
"$b" Atelier/visibles.py "$dst" apres
bash Atelier/tourner.sh duos
bash Atelier/tourner.sh 1620 7 Grand Ile
for k in 0 1 2
do
    bash Atelier/tourner.sh 640 2 Vol "$k" 60
done
python3 Atelier/film.py
python3 Atelier/comparatif.py
python3 Atelier/carnet.py
python3 Atelier/controle_pdf.py
python3 Atelier/controle_visite.py
```

Les rushes déjà présents sont réutilisés. Démarrer sans dossier Rushes pour un nouveau calcul complet. Le fichier `Mesures/film.csv` donne les positions de caméra et les empreintes des 180 images de travail. Les plans de la baie et de Gabriel ont été calculés avant la dernière reprise des raccords du chevet. Le plan rapproché du chevet et les vues fixes concernées ont été relancés sur la scène définitive. Les images de référence DC sont déjà dans le dossier Images. Pour les recréer, exécuter `python3 Atelier/photogrammetrie.py "$glb" f` puis répéter avec r, m, b, g, v, s et t.

Le contrôle du lecteur sert les fichiers du dossier à une origine de test interceptée dans le navigateur sans requête vers un service externe. Les 22 paires, les 54 repères, les 75 coupes de murs et les trois chapitres restent consultables directement depuis le SSD.
