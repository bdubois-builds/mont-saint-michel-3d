# Le chevet à 360° · Mont-Saint-Michel

[![Le fleuron de la tour d’escalier, la balustrade et le toit du chœur](Tirages/03-Fleuron.jpg)](Carnet-Pinacles-360.pdf)

[Les dix photos 6K](Photos) · [Carnet PDF](Carnet-Pinacles-360.pdf) · [Visite hors ligne](Visite-360.html) · [Couleurs diffuses](Diffus) · [Caméras Blender](Atelier/Cameras.blend)

## Voir les pinacles

Enregistrer **Visite-360.html** sur le disque et l’ouvrir dans un navigateur récent. La visite incluse dans le dossier est allégée pour les petits écrans. Les dix JPEG de **Photos** sont les panoramas complets de 6 144 × 3 072 pixels, au format équirectangulaire 2:1 avec balises GPano. Le lecteur 6K autonome est aussi disponible [dans l’archive V34](https://github.com/bdubois-builds/mont-saint-michel-3d/raw/refs/heads/main/Films/Archives/V34/Visite-Pinacles-6K.html).

Pour tourner, faire glisser l’image. Utiliser la molette ou deux doigts pour zoomer. La touche **R** rétablit le cadre, **C** ouvre la comparaison et **P** affiche la sonde RVB. Les flèches changent de vue. En affichage comparé, la barre centrale se déplace à la souris, au doigt ou au clavier.

| Vue | À observer |
| --- | --- |
| [01 · Baie](Photos/01-Baie.jpg) | Étagement du village et des fortifications |
| [02 · Survol](Photos/02-Survol.jpg) | Rangs de pinacles, couvertures et tour centrale |
| [03 · Fleuron](Photos/03-Fleuron.jpg) | Couronnement de la tour d’escalier E03 |
| [04 · Balustrade](Photos/04-Balustrade.jpg) | Maçonneries à hauteur d’ardoise |
| [05 · Nord](Photos/05-Nord.jpg) | Pierres des arcs et ombres sur les baies |
| [06 · Sud](Photos/06-Sud.jpg) | Lichens, verrières et retombées |
| [07 · Est](Photos/07-Est.jpg) | Culées et profondeur des travées |
| [08 · Dentelle](Photos/08-Dentelle.jpg) | Crochets et balustrade devant la mer |
| [09 · Terrasse](Photos/09-Terrasse.jpg) | Suite R08, R07, R06, R05 de gauche à droite |
| [10 · Soubassement](Photos/10-Soubassement.jpg) | Rapport entre le niveau des chapelles et les murs bas |

## Lire les résultats

La page 2 du carnet situe quatre sondes sur les têtes de la terrasse. Leurs valeurs figurent dans [pierres.csv](Mesures/pierres.csv). Les médianes de l’intensité pondérée sRVB sont calculées sur 19 × 19 pixels dans la photo et 9 × 9 dans la passe diffuse. Les coordonnées sont en pixels, à partir du coin supérieur gauche. Dans la visite, le viseur affiche la moyenne instantanée des composantes RVB sur une zone plus petite. L’édition mobile comprime ses images. Pour les mesures, utiliser les deux séries originales.

La couleur diffuse exclut les ombres et les reflets. Le noir du ciel et l’assombrissement de certains verres sont normaux dans cette passe. L’exposition, le profil et la lumière du rendu sont fixes sur les dix photos. Les valeurs de la passe diffuse n’ont pas le même traitement colorimétrique que celles du rendu. Il faut comparer les variations entre objets à l’intérieur de chaque série.

Les cotes sont locales au modèle V33. Les données de [pinacles.json](Mesures/pinacles.json) viennent des maillages des 40 têtes. [axes-projetes.csv](Mesures/axes-projetes.csv) donne des directions théoriques, y compris celles que masque un premier plan. Les cinq zones publiées ont été sélectionnées sur les parties visibles. Les photos permettent une revue de cohérence des surfaces. Elles ne mesurent ni la transmission physique du verre, ni le scintillement pendant le vol.

## Refaire le calcul

1. Créer un dossier de travail. Depuis ce dossier, exécuter `python3 Atelier/charger.py` avec Python 3.11 pour restaurer les fichiers du modèle. Le téléchargement d’environ 1,05 Go vérifie les empreintes du master V33 et de sa bibliothèque V19 à la révision Git `2301806`.
2. Utiliser Blender 4.5.17 LTS sous forme de module Python, sur GPU compatible OptiX. L’environnement du calcul utilisait `bpy==4.5.17`, NumPy 1.26, Pillow et OpenEXR 3.4.4. Lancer `python3 Atelier/rendu.py test` pour les épreuves puis `python3 Atelier/rendu.py final`. Ajouter les numéros à traiter pour une reprise partielle. Les sorties complètes déjà signalées par un JSON sont conservées. Prévoir au moins 6 Go libres, hors installation.
3. Lancer `python3 Atelier/exporter.py` pour l’export dans `export/`. Le rendu intermédiaire PNG et la passe OpenEXR de calcul ne sont pas inclus dans la distribution. Leurs empreintes d’origine sont notées dans les JSON de chaque vue. Les photos distribuées sont des JPEG qualité 96, sans sous-échantillonnage de couleur. La passe diffuse, réduite de moitié en linéaire, est encodée en sRVB.
4. Les scripts de lecture utilisent **Photos**, **Diffus** et **Mesures** en dossiers frères de **Atelier**. `python3 Atelier/mesurer.py` relit les fichiers, `python3 Atelier/visite.py Visite-360.html --leger` produit la visite mobile. Retirer `--leger` pour la 6K. `python3 Atelier/carnet.py` utilise ReportLab, Open Sans et Liberation Serif. Le test hors ligne utilise Chromium et Playwright. Le registre des pinacles a été produit par `python3 Atelier/pierres.py Terrasses/Scenes/Mont-V33.blend`.
5. Dans le master V33, utiliser **Fichier → Ajouter** et sélectionner **Atelier/Cameras.blend → Collection**. La collection apporte dix caméras panoramiques horizontales. Les directions proposées à l’ouverture de la visite sont réglées séparément. Le master d’origine reste inchangé.

[Conditions des travaux en cours](DROITS.md) · [Crédits du modèle](Droits/Credits-modele.md) · [Licences](Droits/Licences-modele.md)

