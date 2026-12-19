# Refaire la restitution du versant sud

La scène [Midi-V51.blend](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/etude/versant-sud-v51/Films/Archives/V51/Midi-V51.blend) se télécharge à part. Pour la récupérer ou vérifier le fichier déjà téléchargé, exécuter `python3 recuperer_extrait.py`. Les deux visites se lisent directement dans Blender.

## Lancer une nouvelle construction

Conserver l’original. Vérifier le dossier V51 décompressé par `sha256sum -c SHA256SUMS` ou `shasum -a 256 -c SHA256SUMS` sur Mac. Les commandes ci-dessous écrivent de nouvelles données et de nouveaux rendus dans une copie neuve de ce dossier. Une nouvelle sauvegarde Blender peut changer l’empreinte du fichier même à géométrie identique.

Essais sous Linux avec le module bpy 4.5.17 pour Python 3.11, NumPy, Python 3.12 pour les analyses, SciPy, Pillow, ReportLab, GCC OpenMP et Node.js. Le carnet attend les polices DejaVu dans /usr/share/fonts/truetype/dejavu. Les commandes supposent que python3 accède aux modules. Dans le cas de deux environnements distincts, définir BPY avec le chemin du Python de Blender et installer NumPy dans les deux. Exécuter les tâches lourdes successivement.

```bash
set -eu
export PYTHONPATH="$PWD/Atelier"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
BPY=${BPY:-python3}
mkdir -p lot/Midi/Scenes Images Mesures
curl -fsSL 'https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/b24f6ee62012a20b767de164e7f7c3f0d2cbee0d/Films/Archives/V50/telecharger.py' -o lot/v50.py
(cd lot && python3 v50.py)
src="$PWD/lot/Occident/Scenes/Mont-V50.blend"
dst="$PWD/lot/Midi/Scenes/Mont-V51.blend"
g++ -O3 -std=c++17 -fPIC -shared -fopenmp Atelier/relief.cpp -o relief.so

"$BPY" Atelier/etat.py "$src" avant
python3 Atelier/lecture.py avant
python3 Atelier/lecture_sud.py avant
"$BPY" Atelier/integrer.py "$src" "$dst"
"$BPY" Atelier/integrer.py "$dst" --atlas
python3 Atelier/lecture.py apres
python3 Atelier/lecture_sud.py apres
python3 Atelier/ecarts.py
python3 Atelier/pose.py
"$BPY" Atelier/extrait.py "$dst"
"$BPY" Atelier/extrait.py
"$BPY" Atelier/verifier.py
"$BPY" Atelier/raccords.py
sha256sum Midi-V51.blend >Mesures/extrait.sha256
```

Le chemin interne des fichiers du Mont remonte de deux niveaux vers Tournage/Traverse-Tournage.blend. Le fichier v46.json relie les indices historiques aux noms des objets. Le fichier ign.npz conserve l’extrait du levé utilisé ici.

## Rendus et carnet

```bash
set -- Oratoire Panorama Baie Nef Arcades Infirmeries Verriere Terrasse Cour Haut Diffus
"$BPY" Atelier/epreuves.py "$src" 1120 5 V50 "$@"
"$BPY" Atelier/epreuves.py "$dst" 1120 5 V51 "$@"
"$BPY" Atelier/epreuves.py "$dst" 900 4 Etude Gaultier
"$BPY" Atelier/contrechamp.py
"$BPY" Atelier/epreuves.py "$dst" 2240 12 Grand Oratoire
"$BPY" Atelier/epreuves.py "$dst" 1800 10 Grand Gaultier
node Atelier/comparer-test.js
python3 Atelier/carnet.py
```

Cycles utilise le CPU avec AgX, trois rebonds et un ciel procédural. Les paramètres d’éclairage se trouvent dans ciel.py et regard.py. Les onze couples à 1 120 px utilisent chacun la même caméra, les mêmes conditions de lumière et la même exposition. Pour l’étude de la nef au soleil et sous ciel diffus, la puissance, la température et l’exposition varient.

Les rendus avant et après sont issus d’une sélection des maillages du Mont à l’image 398. Le cadrage écarte des objets lointains pour ménager la mémoire. Le paysage et les ombres éloignées sont partiels. L’extrait autonome contient 49 objets de contexte, les 22 ajouts, un soleil et 15 caméras. L’extraction mémorise les transformations des parents et les réapplique localement. Les 71 matrices sont vérifiées après réouverture.

## Interpréter les contrôles

- **Projections.** Le code de relief.cpp compte le premier matériau visible dans cinq vues orthographiques de 2 336 × 1 280 px à 20 px par mètre. Les occurrences du matériau photographique dans ces cadres sont comptées par vue. Une même pierre peut apparaître plusieurs fois. Les lignes de reprises.csv suivent les anciens pixels du relevé dans six zones restreintes. Un recul peut correspondre à une baie dégagée. La colonne manques compte les rayons qui atteignent le ciel après dépose.
- **Toits.** Lambert-93, origine locale E 367 760 et N 6 846 810, altitudes en mètres NGF. Pour chaque premier retour de classe bâtiment sélectionné par ecarts.py, la vue verticale donne la plus haute surface au pixel le plus proche. La grille a un pas de 5 cm. Les retours sont centimétriques. Le même nuage a servi au calage et au contrôle. Les écarts locaux aux rives demandent un examen complémentaire.
- **Baies.** sondes.csv conserve les origines, cibles et premières surfaces des 450 tirs. raccords.py reprend les mêmes segments après extraction. Les rayons testent le dégagement des arcades et la présence du verre ou des plombs.
- **Volumes et parcours.** verifier.py teste les UV, les arêtes, les faces et les trajectoires. solides.py calcule séparément le volume orienté de chaque pièce. controle.json mesure les distances aux ajouts. extrait.json tient compte des 71 maillages de l’extrait durant les 722 positions des deux visites. Ces tests ne couvrent pas toutes les intersections possibles sur le Mont.
- **Photo.** pose.py utilise seize lectures manuelles sur le cliché de Hermann Junghans affiché en 900 × 675. Un ajustement robuste estime la position, l’orientation et la focale, avec le centre optique au milieu du cadre et la caméra dans l’emprise présumée de la cour. repere.csv donne les coordonnées projetées et mesurées. Les écarts combinent incertitudes de lecture, de projection, d’objectif et de géométrie.

## Reprises réversibles

Les groupes éditables se trouvent dans **V51 • Le versant sud de la nef**. L’attribut et le modificateur **V51 • Dégagement du parement sud** écartent les faces anciennes de quatre maillages. La clé **V51 • Raccord du Saut-Gaultier** infléchit le retour pour dégager la dernière fenêtre. Le fût de la tourelle a reçu un matériau local commun à ses deux parties. La V50 reste disponible pour retrouver la totalité de l’état antérieur.

Consulter [les références](../Droits/Midi.md), [la notice IGN](../Droits/IGN.md) et les autres notices du dossier Droits avant toute diffusion.
