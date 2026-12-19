# Restituer, vérifier et comparer

Le dossier décompressé contient les résultats et les scripts. Travailler dans une copie pour conserver les résultats archivés. Les commandes s’exécutent depuis la racine du dossier V52. Le chemin b désigne le Python 3.11 doté de bpy 4.5.17 et de NumPy. Les analyses et la composition utilisent un autre environnement Python avec NumPy, SciPy, Pillow et ReportLab. Le carnet emploie DejaVu Sans et Liberation Serif. Le script de vol demande FFmpeg, FFprobe, zscale et libx264. Le test du comparateur utilise Node.js.

## Retrouver la scène

```sh
python3 telecharger.py
python3 recuperer_extrait.py
export PYTHONPATH="$PWD/Atelier"
b=/chemin/vers/environnement-bpy/bin/python
g++ -O3 -fPIC -std=c++17 -fopenmp -shared Atelier/relief.cpp -o relief.so
dst="$PWD/Cime/Scenes/Mont-V52.blend"
"$b" Atelier/integrer.py "$dst"
"$b" Atelier/extrait.py
```

Le premier contrôle vérifie le fichier complet archivé et les 2 304 positions de sa caméra. Le deuxième vérifie que Cime-V52.blend est autonome. Lors d’une reconstruction locale, les horodatages et la sérialisation de Blender peuvent modifier les empreintes. Les conserver séparément des références publiées.

## Refaire le diagnostic

Placer sous le nom depart.py le [téléchargeur V51](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/e47bcb6fb20ee382d0c6c45b830476fddcb0728e/Films/Archives/V51/telecharger.py) **dans un sous-dossier séparé** pour que son index ne soit pas confondu avec celui de V52. Lancer ce script avec le dossier V52 pour répertoire de travail, par exemple `python3 ancien/depart.py`. La bibliothèque validée est réutilisée.

```sh
src="$PWD/Midi/Scenes/Mont-V51.blend"
"$b" Atelier/sonde.py "$src" avant
python3 Atelier/lecture.py avant
python3 Atelier/pentes.py
python3 Atelier/optique.py
"$b" Atelier/integrer.py "$dst" --atlas
python3 Atelier/lecture.py apres
python3 Atelier/priorites.py
"$b" Atelier/mesures.py
"$b" Atelier/verifier.py
```

- Les coordonnées des points LiDAR et des rayons sont en mètres dans le repère du Mont, soit les coordonnées Lambert-93 abaissées de 367 760 m en est et de 6 846 810 m en nord. Les altitudes restent en NGF-IGN69. Le repère de la nef est défini par repere.py.
- pentes.py ajuste la pente principale sur les premiers retours de la tranche 116,60 à 125,48 m. Le calcul final de proximité conserve les premiers retours classés bâtiment dans un rayon de 9,60 m autour de l’origine du Mont, de 114,99 à moins de 159 m. Dans ecarts.json les listes donnent médiane, moyenne, 90ᵉ centile puis maximum en mètres. Les noms des tranches expriment une hauteur et ne classent pas individuellement les objets.
- reperes.csv documente les 17 lectures manuelles de la photographie 078, dont neuf ont servi au calage. Les huit autres évaluent la même vue sur des points différents. La focale obtenue est une focale effective sur un grand côté de 36 mm après recadrage. Le profil et la distorsion réels de l’objectif sont inconnus.
- Les tests de jonction contrôlent les passages dans les ouvertures, la présence de matière sur les pentes et la rencontre de la statue avec son support. Chaque solide doit avoir des arêtes à deux faces orientées et un volume positif. Ces essais ne suffisent pas à exclure tout chevauchement. Des emboîtements volontaires maintiennent la continuité des joints.
- La carte utilise neuf vues orthographiques à 6 pixels par mètre, dont un plan et huit vues à 26° d’élévation. Chaque pixel compte la première surface visible. priorites.csv donne les cellules de 8 m dans le repère de la nef, leur minimum, les occurrences, les vues distinctes et la position médiane. L’indicateur suit uniquement les matériaux dont le nom commence par « Granite, ardoise et jardins ». Certaines surfaces signalées peuvent être de la maçonnerie déjà construite.

## Régénérer les objets dans une copie

Le script d’intégration refuse d’écraser le fichier de sortie. Placer la nouvelle version dans un dossier situé deux niveaux sous le dossier du projet, par exemple `Essai/Scenes`. Les résultats de Mesures seront actualisés.

```sh
mkdir -p Essai/Scenes
"$b" Atelier/integrer.py "$src" "$PWD/Essai/Scenes/Mont-V52.blend"
```

Pour revenir à l’état géométrique précédent dans le master, cacher la collection « V52 • De la corniche à l’archange » en vue et en rendu. Désactiver sur « Flèche et clocher » le dernier modificateur « V52 • Dégagement de la flèche » en vue et en rendu. Remettre à zéro la translation delta de « Archange ». La bibliothèque et son maillage restent intacts.

## Régénérer les rendus

Le script extrait.py avec le chemin du master en argument fabrique l’extrait Blender. Pour le film, utiliser l’extrait téléchargé, dont l’empreinte figure dans Mesures/extrait.sha256. Si les commandes sont rejouées sur une nouvelle extraction, conserver sa propre empreinte avec la copie de travail. Renommer le film préexistant avant de lancer le montage. Le programme saute les images déjà présentes dans vol.

```sh
"$b" Atelier/epreuves.py "$src" 1152 8 V51
"$b" Atelier/epreuves.py "$dst" 1152 8 V52
"$b" Atelier/contrechamp.py
"$b" Atelier/vol.py
bash Atelier/monter.sh
python3 Atelier/film.py
python3 Atelier/carnet.py
node Atelier/comparer-test.js
```

Le carnet utilise aussi le plan après intervention produit par lecture.py. Le vol, ses contrôles et les images de l’atelier sont issus de Blender. Les photographies sont citées dans Droits/Cime.md. Les droits de chaque source sont précisés dans les notices jointes.
