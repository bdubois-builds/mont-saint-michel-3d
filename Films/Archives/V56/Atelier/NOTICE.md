# Reproduire le calage et les films du levant

Partir d’une copie du répertoire V56 obtenu en décompressant `Mont-V56-Atelier.zip`. Le script de lecture et les contrôles réécrivent les tableaux de mesures. Conserver l’archive d’origine. Les fichiers Blender sont indépendants du ZIP.

## Environnement et scènes

Le calcul utilise Python 3.11 avec bpy 4.5.17 et NumPy pour les scripts Blender. Définir `b` comme le chemin absolu de cet interpréteur. Pour les autres traitements, prévoir Python 3.11 ou ultérieur avec NumPy, SciPy, Pillow et ReportLab, les polices DejaVu Sans et Liberation Serif, g++, Bash, Node, FFmpeg avec zscale et libx264 et ffprobe. Le répertoire des polices peut être indiqué par `DOSSIER_POLICES` dans l’arborescence utilisée par `carnet.py`.

```bash
export PYTHONPATH="$PWD/Atelier"
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1
g++ -O3 -fPIC -std=c++17 -fopenmp -shared Atelier/relief.cpp -o relief.so
python3 telecharger.py
python3 recuperer_extrait.py
dst="$PWD/Levant/Scenes/Mont-V56.blend"
"$b" Atelier/integrer.py "$dst"
"$b" Atelier/extrait.py
```

La scène complète conserve le chemin relatif de la bibliothèque partagée `Tournage/Traverse-Tournage.blend`. L’extrait autonome rassemble les 40 objets de la collection V56, huit objets de contexte, 14 images intégrées, douze caméras fixes et deux trajectoires lentes à 24 images par seconde. Pour les vues larges, privilégier la scène complète. La caméra de traversée V27 de cette scène suit son parcours d’origine à l’ouest. Les plans du levant sont tournés séparément.

## Calage et contrôles

Enregistrer le [programme de récupération V55](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/6d0ded07a7cfcff8167b89546a042dc0ade912ee/Films/Archives/V55/telecharger.py) dans `V55/telecharger.py` et l’exécuter depuis le répertoire racine de cet atelier. Le chargeur vérifie la bibliothèque commune déjà en place. Utiliser un dossier de travail vierge de données de projection antérieures.

```bash
python3 V55/telecharger.py
src="$PWD/Poulain/Scenes/Mont-V55.blend"
"$b" Atelier/secteur.py "$src" avant
"$b" Atelier/integrer.py "$dst" --atlas
for etat in avant avant-levant apres apres-levant
do
    python3 Atelier/lecture.py "$etat"
done
python3 Atelier/priorites.py
python3 Atelier/axonometrie.py
"$b" Atelier/mesures.py
"$b" Atelier/coutures.py
"$b" Atelier/peau.py
"$b" Atelier/verifier.py
```

Les coordonnées sont en mètres, les hauteurs en NGF. Dans le repère général, x suit la nef et y croît vers le nord. Dans `axe.py`, u suit la façade vers le Châtelet et d croît vers la baie. `v46.json` conserve l’identification des ouvrages d’origine. `ign.npz` contient le nuage de travail.

* `Mesures/lidar.csv` donne la distance au triangle le plus proche dans cinq emprises fixes. Les classes IGN 6 et 1 sont distinguées. Le terrain et les plantations sont écartés. Cette mesure inclut des surfaces intérieures. Elle sous-estime parfois l’écart visible, en particulier sur la couverture.
* `Mesures/peau.csv` donne la hauteur du premier contact en partant du ciel, moins celle de l’écho. Le test retient les trois pans principaux à distance des arêtiers et des extrémités. Sur 1 830 sondes, les deux versions ont 1 823 contacts communs. Les sept autres manquent dans la V55. La médiane et le 90ᵉ centile portent sur les écarts absolus de l’ensemble commun. Ces points ont aussi servi à régler les pentes.
* `Mesures/coutures.csv` donne les premiers contacts d’une grille au pas de 5,2 cm. Quatre bandes sont projetées vers la façade et la dernière verticalement. Les 201 contacts avec l’ancien objet « Châtelet et logis » se situent sur la bordure du comble, au-delà de la coupe de restitution. Un contact ne garantit ni l’étanchéité ni l’absence de doublon plus loin.
* `Mesures/baies.csv` teste 17 zones, dont les parties hautes et basses des quatre croisées. Chaque zone reçoit 48 visées. La validation porte sur la nature du premier matériau et sur son retrait. Ce contrôle ne vérifie pas la circulation intérieure.
* `Mesures/levant.json` et `Mesures/visibilite.json` comptent les pixels issus du relevé dans cinq vues rapprochées et neuf vues générales. Les directions peuvent voir plusieurs fois la même surface. Les nombres dépendent des masques choisis.
* `Mesures/volumes.csv` porte sur les solides relus dans l’extrait. `Mesures/controle.json` décrit les images incorporées, les matières et les distances des caméras à la géométrie contrôlée.

Les cinq projections de contrôle se recalculent avec `python3 Atelier/photogrammetrie.py chemin/vers/Drones-Center.glb`. Le modèle source de 2022 et les observations photographiques sont répertoriés dans [les crédits du levant](../Droits/Levant.md).

## Distinguer la matière et le relief

Le contrôle réemploie la caméra Logis, la focale, le recadrage, le format 1 040 × 832, la transformation AgX et l’exposition de la V56. La passe Diffuse Color de Cycles représente la part diffuse des matériaux. Elle exclut les effets d’éclairage direct et indirect. La passe Relief emploie un matériau mat uniforme, sans carte de relief, avec l’éclairage du rendu de jour. Les deux opérations ont lieu dans la scène temporaire du moteur de rendu.

Les rectangles de 64 × 40 pixels dans `Mesures/teintes.csv` commencent aux abscisses 742 et 838 et aux ordonnées 465, 558 et 677, depuis le coin haut gauche. Les pixels JPEG sont lus comme sRGB et convertis en CIELAB avec le blanc D65. Chaque valeur est la médiane par composante dans un rectangle. `teintes.json` soustrait la valeur du mur voisin à celle du mur des logis à chaque hauteur, puis résume les trois différences par leur médiane. Ces valeurs décrivent les images affichées et les zones choisies. Les ombres éventuellement intégrées aux anciennes textures restent présentes dans leur couleur. Le dispositif ne mesure pas la réflectance réelle du granit.

L’essai Accord multiplie la couleur linéaire des huit granits et du mortier V56 par les coefficients RVB 1,314, 1,312 et 1,147 dans des nœuds dédiés. Il conserve les masques de patine, les normales, les ouvertures et les autres bâtiments. Le facteur zéro rétablit le branchement initial. Cette variante se régénère uniquement en mémoire par la commande Accord. Les fichiers Blender livrés et les films gardent les matériaux de référence.

La planche 15 donne les écarts signés. La planche 16 utilise la médiane des trois écarts absolus de clarté L*. Elle tient compte du changement de signe entre haut et bas et évite qu’ils se compensent. Les plages ont été choisies sur des pierres, en retrait des percements. Ce contrôle porte sur une seule jonction en lumière de jour.

## Étudier une variante

Depuis la V55, lancer `"$b" Atelier/integrer.py "$src" "$PWD/Levant/Scenes/Variante.blend"` vers une destination absente. Travailler sur une copie des manifestes. Pour en faire un extrait, mettre de côté l’ancien fichier autonome, puis exécuter `"$b" Atelier/extrait.py "$PWD/Levant/Scenes/Variante.blend"` et `sha256sum Levant-V56.blend >Mesures/extrait.sha256`. Faire correspondre les contrôles à la variante retenue.

Pour neutraliser visuellement le lot dans la scène complète, masquer la collection « V56 • Arcatures et croupe du levant », désactiver dans la vue et au rendu les trois modificateurs « V56 • Dégagement de la façade » et ramener à zéro la clé de forme « V56 • Réserve des tableaux ». La V55 reste la référence exacte avant subdivision des faces. Le dégagement de la paroi de la salle des Gardes est local et son effet côté intérieur reste à vérifier.

## Rendus, survols et carnet

Les vues comparatives emploient le même cadrage, la même lumière et la même image de contexte 398 dans les deux scènes. Le film Cycles du levant ajoute à l’extrait huit objets du modèle complet pour préserver l’environnement en bord de champ. Le passage du premier plan au second se fait à trois secondes.

Avant de recalculer, mettre de côté les deux MP4 livrés et tout dossier `vol` existant. Les encodeurs refusent d’écraser un fichier. Le script `trois.py` récupère les films V54 et V55 et vérifie leur empreinte si on ne les a pas déjà fournis dans ce répertoire.

```bash
angles="Logis Arcatures Chatelet Gardes Oculus Retour Gable Fenetres Corniche Croupe Epi Couverture Porte Profil Diffus Matin Pavillon Cheminee"
"$b" Atelier/epreuves.py "$src" 1040 6 V55 $angles
"$b" Atelier/epreuves.py "$dst" 1040 6 V56 $angles
"$b" Atelier/epreuves.py "$dst" 1610 10 Grand Logis Arcatures Croupe
"$b" Atelier/epreuves.py "$dst" 1040 6 Analyse Relief Couleur
"$b" Atelier/epreuves.py "$dst" 1040 6 Accord Logis Chatelet Diffus Matin
python3 Atelier/teintes.py
export MONT_COMPLET="$dst"
"$b" Atelier/vol.py
bash Atelier/monter.sh
python3 Atelier/film.py
python3 Atelier/trois.py
python3 Atelier/montage-test.py
python3 Atelier/carnet.py
node Atelier/comparer-test.js
node Atelier/survol-test.js
```

La compilation de 18 secondes aligne les trois survols à 960 × 540, avec des coupes à 6 et 12 secondes. Les deux premiers ont été agrandis depuis leurs formats d’origine. Le tableau `Mesures/lecture-montage.csv` compare, image par image, le montage décodé et les sources remises à la même taille. L’indice SSIM évalue la fidélité de l’encodage. Les quatre fichiers et leurs dimensions sont identifiés dans `Mesures/trois-survols.json`. Les quatre fichiers `Etape-*.jpg` sont les vues d’ensemble des ateliers V54 et V55 pour le lecteur `Survol.html`. Ils conservent les empreintes d’origine. Le dossier de restitution conserve les projections du relevé, les sources de calcul et les résultats numérisés. Les intermédiaires de rendu se régénèrent avec les commandes ci-dessus.
