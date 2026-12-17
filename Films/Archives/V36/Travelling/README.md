# Le chevet en mouvement · V36

[Film muet](Chevet-V36.mp4) · [Carnet de cinq pages](Chevet-V36.pdf) · [Comparateur local](Comparer.html) · [Mesures](Mesures/bilan.json)

Décompresser l’archive avant d’ouvrir le lecteur. Dans le film, choisir le plan, passer en vitesse réduite ou mettre en pause et utiliser les flèches gauche et droite. Les deux autres onglets donnent accès aux témoins à l’éclairage de production et en couleur diffuse.

| Temps | Images incluses | Sujet | Détail à suivre |
| --- | --- | --- | --- |
| 0 à 2,5 s | 1 – 60 | Versant sud-est | Jonction aux souches et direction des ardoises |
| 2,5 à 5 s | 61 – 120 | Fleuron E03 | Feuilles, patine, silhouette sur le ciel |
| 5 à 7,5 s | 121 – 180 | Baie sud | Réseau de plomb et reflet derrière le contrefort |
| 7,5 à 10 s | 181 – 240 | Logis et corniche | Couverture de la tourelle, petites arcades, glacis |

## Modèle

`Atelier/accords.py` complète le masque des ardoises sur 1 183 faces du relevé. La direction et la phase des rangs viennent du plan voisin lorsqu’il est compatible. Les croupes courtes sans référence utilisent une projection commune par orientation. Sur 3 326 faces de maçonnerie, les assises reprennent le matériau et l’échelle du logis V35. Pas de filtre de couleur global. Les teintes du lichen, du verre et de la pierre de taille sont conservées.

Pour rétablir les deux fichiers Blender, se placer dans le dossier parent de `Travelling` et lancer `python3 Travelling/telecharger.py`. Le master `Travelling/Scenes/Mont-V36.blend` garde les 2 304 images de la timeline du film d’origine. La bibliothèque liée est `Tournage/Traverse-Tournage.blend`. Dans une copie de travail, ajouter depuis `Travelling/Scenes/Travellings.blend` la collection « V36 • travellings » et affecter sa caméra pour examiner ce parcours. Le programme de rendu fixe également le monde, l’exposition et la mer à l’état de contrôle. Ajouter la caméra seule ne remplace pas ces réglages.

`Mesures/master.json` contient les empreintes des sommets de 72 maillages dont les 40 pinacles, l’état des textures et des caméras à neuf instants. La scène a été enregistrée avec Blender 4.5.17, rouverte et comparée à la V35. Aucun fichier image absent lors de la vérification. Les poses de contrôle sont dans `Mesures/poses.json`. Les chronologies réellement lues par Blender figurent dans les quatre fichiers `Plan-*.json`.

## Conditions de lecture

* Quatre travellings de 60 images. Cycles et OptiX sur NVIDIA L40S et RTX 5090, 1 536 × 864, 24 i/s, échantillonnage adaptatif de 8 à 24 échantillons, graine 34, débruitage OptiX. Le mouvement de caméra est volontairement sans flou pour examiner les bords.
* Éclairage de la série V35 à l’image 398, exposition +0,20, gamma 1, AgX Medium High Contrast. Les 240 lectures d’exposition, de champ et de position ont été vérifiées. Le film H.264 est assemblé par copie de flux en Rec.709. Son intégrité a été contrôlée par décodage intégral.
* Les JPEG du milieu des plans proviennent des PNG, avant l’encodage vidéo. Les témoins V35 et V36 des images 30 et 210 sont cadrés de façon identique. Les vues diffuses sont des conversions sRGB de la passe DiffCol linéaire, sans éclairage. Le noir du ciel est attendu. Cette passe ne renseigne pas sur la transparence.
* Dans `Mesures/bilan.json`, les zones sont repérées par x, y, largeur, hauteur en pixels depuis le coin supérieur gauche. Les relevés RVB sont des médianes par canal sur JPEG. Le bleu résiduel est compté lorsque le bleu dépasse le rouge de plus de 15 niveaux. Les seuils 10 et 20 accompagnent ce résultat. Les zones ont été choisies sur des défauts repérés visuellement. Ces chiffres locaux ne sont pas une calibration de l’ensemble du Mont.
* Les mesures temporelles sont faites sur les PNG de rendu. Entre deux images adjacentes d’un plan, les points caractéristiques sont suivis par Lucas-Kanade pyramidal. Le retour doit rejoindre le départ à moins de 0,5 pixel. La luminosité codée Y′ est calculée avec les coefficients Rec.709, puis légèrement lissée spatialement (écart type de 2 px). Le bilan utilise la médiane des 59 médianes absolues et le maximum des 59 centiles 95. Le mouvement, la parallaxe, les reflets et le bruit contribuent à ces valeurs. Aucun lissage n’est appliqué au film.
* `Baie.json` mesure un cadre large de 128 × 180 px que la pierre vient masquer. `Verre.json` suit une bande visible de 20 × 96 px décalée vers la gauche, par interpolation de repères visuels. Cette seconde mesure est celle du carnet. La luminosité moyenne varie de 75,70 à 79,95 sur 255. Sur 59 écarts, le maximum de 1,21 se trouve entre les images 123 et 124. Ce test ne garantit pas l’absence de scintillement fin sur une autre trajectoire, à une autre heure ou en 4K.
* Quelques fragments clairs restent visibles près d’arêtiers. Les premières comparaisons à refaire au format de diffusion concernent ces arêtes, le réseau du verre et les pointes en contre-jour. Aucun nouveau mixage sonore ou recalcul du long film n’est inclus.

## Reproduire les contrôles

Le dossier `Atelier` regroupe les scripts. Les données d’origine sont fixées par empreinte dans `charger.py`. Utiliser un espace de travail séparé, avec Python 3.11, le module bpy 4.5.17, NumPy 1.26, Pillow, opencv-python-headless 4.10, OpenEXR, imageio-ffmpeg, ReportLab, FFmpeg, ffprobe et les fontes Open Sans et Liberation Serif. Pour les rendus, prévoir un GPU compatible et de l’espace pour les PNG et les EXR. Les passes brutes intermédiaires sont régénérables.

Depuis le dossier contenant `Travelling`, dans une copie propre, les commandes suivantes permettent de refaire le premier plan à partir du master V35. Le script applique les corrections en mémoire. Pour les autres plans, changer les numéros de début, de fin et du plan ainsi que les noms des répertoires de sortie.

```sh
python3 Travelling/Atelier/charger.py
DEST=final PREMIERE=1 DERNIERE=60 TAILLE=1536 SPP=24 python3 Travelling/Atelier/rendre.py final
DEST=final SORTIE=export python3 Travelling/Atelier/analyser.py 1
```

Les scripts `baie.py` et `losange.py` utilisent le répertoire `final` du plan 3. Pour reproduire les deux témoins avec `rendre.py final`, définir `TEMOIN=V35 DEST=temoins PREMIERE=30 DERNIERE=210 PAS=180 SPP=24` puis appeler `temoins.py`. L’assemblage du master se fait avec `assembler.py` suivi du chemin V35 et d’un chemin V36 libre conservant le même niveau de répertoire. Les empreintes du fichier Blender peuvent varier à la réécriture.

Les quatre films intermédiaires sont réunis dans le MP4 livré. Les fichiers texte de `Mesures` décrivent les transferts des sorties GPU de cette session. `monter.py` vérifie ces sorties d’origine avant concaténation et nécessite encore les quatre segments. Pour recalculer seulement les statistiques et le carnet à partir des éléments fournis, exécuter `python3 Travelling/Atelier/bilan.py`, puis `python3 Travelling/Atelier/carnet.py`.

[Conditions de consultation](DROITS.md) · [Crédits du modèle](Droits/Credits-modele.md) · [Bibliothèque V19](Droits/Credits-V19.md)
