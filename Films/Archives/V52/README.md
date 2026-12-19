# Mont-Saint-Michel · De la corniche à l’archange

[Film de 8 secondes](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/etude/fleche-v52/Films/Archives/V52/Drone-V52.mp4) · [Carnet de 16 pages](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/etude/fleche-v52/Films/Archives/V52/Mont-V52.pdf) · [Extrait Blender](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/etude/fleche-v52/Films/Archives/V52/Cime-V52.blend) · [Atelier hors ligne](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/etude/fleche-v52/Films/Archives/V52/Mont-V52-Atelier.zip)

![Les arcatures, les têtes de gargouilles et le balcon de la flèche](Images/V52-Lanternon.jpg)

## Regarder le survol

La caméra monte du comble au garde-corps entre 0 et 4 s. Le second plan passe à hauteur des baies, puis remonte devant les clochetons. Le film est un contrôle de géométrie et de matière en lumière du jour. Les plans sont calculés sur la tour et son couronnement, avec un ciel d’étude. Pour le reste du versant sud, voir le [vol V51](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/e47bcb6fb20ee382d0c6c45b830476fddcb0728e/Films/Archives/V51/Vol/Drone-V51.mp4).

- Après décompression de [Mont-V52-Atelier.zip](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/etude/fleche-v52/Films/Archives/V52/Mont-V52-Atelier.zip), ouvrir **Comparer.html** dans un navigateur. La page fonctionne hors ligne. Les 14 paires permettent d’isoler le changement de géométrie à cadrage et éclairage identiques. Activer le curseur pour le déplacer avec les flèches du clavier.
- Dans le [carnet](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/etude/fleche-v52/Films/Archives/V52/Mont-V52.pdf), les pages 13 à 15 montrent le rapprochement avec une photo de Zairon, le bilan LiDAR et la carte des surfaces à revoir. Voir aussi [le détail du balcon](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/etude/fleche-v52/Films/Archives/V52/Images/Grand-Lanternon.jpg) et [la vue ouest](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/etude/fleche-v52/Films/Archives/V52/Images/Grand-Ouest.jpg).
- Le MP4 muet contient 192 images Cycles à 24 i/s, 768 × 432. Les textures sont plafonnées à 2 048 px dans le film. Les deux échantillons par pixel et le débruitage rapide peuvent adoucir les joints fins ou faire scintiller les reflets. Les images fixes ont 8 ou 12 échantillons par pixel.

## Ouvrir dans Blender 4.5

**La tour seule.** Télécharger séparément [Cime-V52.blend](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/etude/fleche-v52/Films/Archives/V52/Cime-V52.blend) (97,3 Mo), ou lancer `python3 recuperer_extrait.py` dans l’atelier. La scène incorpore 14 images. Lancer la lecture de la caméra active « Visite • Du toit à la statue » ou sélectionner « Visite • Le balcon à jour ». Chaque mouvement dure 15 s. Les 14 caméras fixes indiquent dans leurs propriétés le rapport largeur sur hauteur. Les réglages de lumière sont dans Atelier/ciel.py.

**Tout le Mont.** Exécuter `python3 telecharger.py` avec Python 3.9 ou ultérieur dans un dossier disposant de 2 Go libres. Garder l’arborescence **Cime/Scenes/Mont-V52.blend** et **Tournage/Traverse-Tournage.blend**. La seconde scène est la bibliothèque partagée du projet. Le programme vérifie les empreintes et préserve les fichiers différents. L’option `--verifier` permet de contrôler les données sans les assembler. Le trajet de caméra de 2 304 images est conservé.

## Lire les écarts

La nouvelle collection comprend 21 objets éditables et 20 matériaux. Les quatre lucarnes, huit baies, quarante jours du garde-corps, huit clochetons et deux rangs de gargouilles sont construits en volume. La statue existante se décale horizontalement de 55,7 cm pour rejoindre la hampe. La pierre de la tour demeure en place.

Sur les 3 037 premiers échos classés bâtiment autour du sommet, la distance médiane à la surface la plus proche passe de 9,0 à 2,0 cm. Le 90ᵉ centile passe de 19,3 à 8,9 cm. Les mêmes données ont servi au réglage. Deux échos à la base restent éloignés de 1,65 m et 1,20 m. Les têtes sculptées, les crochets, la répartition des joints et la charpente intérieure restent des interprétations. Le profil du haut de la statue et du gâble de la hampe mérite une deuxième vue de contrôle.

Dans les neuf projections du Mont, les dernières traces de l’ancienne texture sur cet objet se limitent à la tour sous 114,99 m. La carte et **Mesures/priorites.csv** localisent les autres secteurs où le matériau photographique reste visible. La densité dépend du point de vue et ne donne pas une proportion de modélisation terminée.

[Recette et réversibilité](Atelier/NOTICE.md) · [Photographies et auteurs](Droits/Cime.md) · [IGN, LiDAR HD, mission 25LHDEE](Droits/IGN.md) · [Conditions d’utilisation](DROITS.md)

© IGN, LiDAR HD, dalle 0367-6847, acquisition du 4 mars 2026, édition du 20 novembre 2026. Licence Ouverte 2.0. Les licences et les droits des éléments antérieurs sont conservés.
