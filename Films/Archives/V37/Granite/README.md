# La pierre et l’ombre · Le chevet du Mont-Saint-Michel

[Film 4K](Chevet-4K.mp4) · [Carnet de restitution](Chevet-V37.pdf) · [Lecteur local](Comparer.html) · [Télécharger l’ensemble](https://github.com/bdubois-builds/mont-saint-michel-3d/raw/refs/heads/main/Films/Archives/V37/Granite-V37.zip)

Extraire le ZIP avant d’ouvrir `Comparer.html`. Placer le curseur au milieu de la corniche, passer du rendu à la vue sans soleil principal puis à la couleur diffuse. Cliquer sur « Fût » pour comparer les deux parties du pinacle situées au-dessus du raccord avec l’abbaye. Les liens sous l’image ouvrent les photographies verticales en 2 160 × 3 840.

## Où se trouvait la différence

Le pinacle E03 s’élève de 102,24 à 112,80 m dans le repère du modèle. Le soubassement que l’on voit sous le fût appartient à l’escalier de Dentelle. Sur cette vue, deux effets se superposaient.

* **Sur le pinacle**, le relief et l’orientation modifient la lumière. Après correction, le bas du fût est 6,10 % plus lumineux que la pointe. En éteignant le soleil principal, cet écart tombe à 0,01 %. Les deux effets, matière et éclairage restant, se compensent presque dans ce test. Le fleuron, dont le dessous est en retrait, reste environ 40 % plus sombre que la pointe dans le rendu éclairé.
* **Au raccord avec l’abbaye**, le fût et l’appui partageaient l’image de granite et son échelle, avec des réglages différents. L’appui utilisait le matériau de la façade occidentale. Une copie locale du granite des glacis réunit désormais les 40 pinacles et la pierre de leurs 11 supports. Les dépôts sont modulés par position et inclinaison. La façade occidentale, les vitraux et l’éclairage du master conservent leurs réglages. Les ombres portées restent intactes.

| Comparaison de luminance sur E03 | Avant V36 | Après V37 |
| --- | ---: | ---: |
| Bas du fût par rapport à la pointe, soleil actif | +4,73 % | +6,10 % |
| Bas du fût par rapport à la pointe, soleil principal éteint | −1,09 % | +0,01 % |
| Appui par rapport au fût, soleil actif | +14,26 % | −3,06 % |
| Soubassement par rapport à la pointe, soleil actif | +19,28 % | +4,01 % |
| Soubassement par rapport à la pointe, soleil principal éteint | +17,63 % | +3,60 % |
| Soubassement par rapport à la pointe, couleur diffuse | +25,45 % | +8,81 % |

Sur les couleurs représentatives du rendu éclairé, l’écart sur l’axe jaune–bleu du soubassement par rapport à la pointe passe de +3,10 à +0,12 en b*. L’écart de couleur total ΔE76 passe de 5,17 à 0,95. Les médianes sRGB par canal de la pointe et du soubassement passent respectivement de (148, 136, 123) et (162, 146, 128) à (148, 136, 123) et (151, 138, 125).

## Prises de vue

| Temps | Images | Plan | Photographie |
| --- | --- | --- | --- |
| 0 à 2,5 s | 1 à 60 | Versant sud-est, ardoises et raccord aux souches | [Image 30](Images/Vue-01.jpg) |
| 2,5 à 5 s | 61 à 120 | Fleuron du pinacle E03 | [Image 90](Images/Vue-02.jpg) |
| 5 à 7,5 s | 121 à 180 | Plombs de la verrière sud derrière le contrefort | [Image 150](Images/Vue-03.jpg) |
| 7,5 à 10 s | 181 à 240 | Corniche du logis et tourelle | [Image 210](Images/Vue-04.jpg) |

Les trajectoires reprennent la V36. Le film de contrôle dure 10 secondes, sans piste sonore. La séquence longue du master garde ses 2 304 images et ses caméras. Seuls les quatre plans du chevet ont été tournés à nouveau. Les essais de lumière sont des vues fixes.

* Blender 4.5.17 LTS, Cycles, RTX 4090 et OptiX. Résolution native de 3 840 × 2 160 à 24 i/s, échantillonnage adaptatif de 8 à 24 échantillons, seuil 0,038, graine 34 constante. Le mouvement est lisible image par image, sans flou de caméra.
* Ciel, éclairage et marée de l’image 398, exposition +0,20, gamma 1, AgX Medium High Contrast. La prise « Ciel » coupe le soleil sud-est uniquement. Le monde et la réverbération nord restent actifs. « Pierre » montre la passe DiffCol linéaire convertie en sRGB. Les surfaces sans composante diffuse peuvent être noires.
* Les vues médianes viennent des PNG natifs. L’encodage H.264 Rec.709 4:2:0 est effectué par tronçons de 30 images à qualité constante réglée sur CRF 16 avec un plafond de débit. Le montage assemble les huit flux par copie. Les 240 images décodées sont comparées une à une au décodage des tronçons. Les temps, l’ordre, les doublons exacts et le cadrage sont contrôlés.

## Comment lire les mesures

Les valeurs de [l’état initial](Mesures/avant.json) et de [l’état corrigé](Mesures/apres.json) sont calculées sur deux couples de rendus EXR multicouches 32 bits, de même cadrage et de même exposition. Le champ « n » compte les pixels retenus. Les deux états utilisent des critères identiques. Pour chaque état, seules les surfaces portant le même indice d’objet avec et sans le soleil principal sont retenues. Les plages d’altitude, d’orientation de la normale vers la caméra et de distance à l’axe excluent une partie des arêtes. La pose, la projection et les seuils sont enregistrés.

* Y, Ysans et Ydiff sont les médianes de 0,2126 R + 0,7152 V + 0,0722 B en données linéaires, respectivement sur le rendu éclairé, sa variante sans soleil principal et la couleur diffuse. Les pourcentages représentent 100 × (zone étudiée / référence − 1). La couleur diffuse décrit le matériau. Les ombres, l’occlusion et les reflets restent dans les deux rendus éclairés.
* [Teintes](Mesures/teintes.json) utilise les médianes de chaque canal des PNG sRGB ou de la conversion DiffCol, puis une conversion CIELAB sous D65. La distance euclidienne entre ces deux couleurs est ΔE76. Ces grandeurs décrivent les zones centrales visibles sur E03. Elles ne constituent pas un étalonnage photographique de toutes les façades.
* Les quatre fichiers Plan-XX.json indiquent les images, les poses, les réglages, les temps cumulés et la zone examinée en fractions de largeur et hauteur. Les paires de points suivis par Lucas-Kanade pyramidal sur les PNG sont retenues pour une erreur de retour inférieure à 0,5 pixel. L’analyse suit 59 paires d’images par plan. Elle mesure l’écart absolu de luma sur 255 après un lissage spatial de mesure de 2 pixels. Le mouvement, les reflets et la parallaxe interviennent dans ces écarts. Aucun de ces lissages ne modifie les images livrées.
* Sur la baie sud, la bande de 50 × 240 pixels suit un repère projeté décalé pour éviter le contrefort. Le relevé « vitre » indique l’image, le centre horizontal, le repère vertical, la moyenne et l’écart type. La bande commence 65 pixels au-dessus du repère vertical. Les variations entre images portent sur la moyenne de la bande. Un reflet ponctuel peut y être peu visible.
* [Bilan](Mesures/bilan.json), [caméras](Mesures/cameras.txt) et [intégrité du film](Mesures/film.json) regroupent les résultats. Le ZIP contient les photos JPEG, la vidéo, les mesures et les recettes. Les EXR, PNG et huit tronçons de calcul intermédiaires ne sont pas archivés.

### La plage ocre devant la baie

Sur la photographie [150](Images/Vue-03.jpg), la petite surface rectangulaire au premier plan se situe à droite de la verrière. Le [sondage par rayons](Mesures/glacis.json) identifie deux faces contiguës sur l’arc-boutant 02. À x = 2 690 px, l’inclinaison par rapport à l’horizontale passe de 50,99° à 83,86° entre les lignes 1 290 et 1 320. Le même matériau recouvre ces deux faces. Son masque de lichen réagit à l’inclinaison, et la lumière varie avec l’orientation. Cette plage se trouve sur la pierre devant le verre.

## Modèle et limites

Le master a été enregistré puis rouvert. La vérification porte sur les empreintes des sommets de 83 maillages, neuf instants de la scène longue, la présence des bibliothèques et des images. La retouche touche les affectations de matériau, y compris les affectations propres aux objets qui priment sur les maillages. Elle rétablit aussi la direction et le matériau de 25 petites faces d’ardoise sur l’abbatiale et le logis.

Les [contacts](Mesures/contacts.json) sont contrôlés par recoupement de triangles après évaluation des modificateurs. Tous les pinacles rencontrent leur appui. Les 40 pinacles et le support d’E03 sont fermés avec des faces orientées de façon cohérente. L’aire UV par mètre carré est voisine de 1 pour les triangles de plus de 0,005 m² aux 10e, 50e et 90e centiles sur E03 et l’escalier.

Neuf autres arcs-boutants comportent des bords libres identiques en V36 et V37. [Leur inventaire](Mesures/aretes.json) et [les sondages](Mesures/bords.json) portent sur cinq points intérieurs par arête, à 0,5 mm de tolérance. La [projection](Mesures/visibilite.json) échantillonne les surfaces à un pixel de chaque côté dans les 240 poses et la vue verticale. Le test emploie les 54 objets listés et signale un saut de profondeur supérieur à 25 cm si un côté se trouve à moins de 10 cm du bord. Une silhouette, un retrait de corniche et un jour peuvent tous déclencher ce test. La valeur 999 indique une absence d’impact dans ce sous-ensemble. Les compteurs portent sur les échantillons projetés, avec jusqu’à six exemples par vue. Ils ne dénombrent pas des trous. Une inspection des revers reste utile avant une trajectoire plus proche. Aucune fermeture automatique de ces contours n’a été faite.

## Blender et vérification

Depuis le répertoire qui contient `Granite`, exécuter `python3 Granite/telecharger.py` pour reconstituer le master et sa bibliothèque. L’option `--verifier` contrôle les empreintes sans créer les fichiers. La scène s’ouvre dans Blender 4.5 LTS à l’emplacement `Granite/Scenes/Mont-V37.blend`. Conserver `Tournage/Traverse-Tournage.blend` à côté du dossier Granite.

Dans une copie de la scène, ajouter la collection « V37 • travellings » de `Scenes/Travellings.blend` ou l’objet caméra de `Scenes/E03.blend`. Les poses du film emploient un capteur horizontal et la vue verticale un capteur vertical. Le réglage de lumière et de marée est reproduit par `Atelier/plateau.py`.

Depuis le dossier extrait `Granite`, la commande suivante vérifie les fichiers du lot avec la bibliothèque standard de Python 3.

```sh
python3 Atelier/verifier.py
```

Avec FFmpeg installé, l’option `--decoder` relit également les 240 images et compare leurs empreintes aux images décodées lors du montage.

### Refaire les calculs dans un dossier de travail séparé

Les scripts de rendu utilisent Python 3.11, bpy 4.5.17 et NumPy avec un GPU compatible Cycles. La sortie emploie Pillow, OpenEXR, OpenCV et imageio-ffmpeg. La validation locale utilise FFmpeg et ffprobe. ReportLab, Open Sans et Liberation Serif servent au PDF.

1. Dans un répertoire vide, lancer `python3 /chemin/Granite/Atelier/charger.py` pour récupérer les deux fichiers sources V36 et V19. Les scripts appliquent la reprise V37 à cette base en mémoire. Le master publié est déjà corrigé.
2. Pour la comparaison, lancer successivement `ETAT=avant LARGEUR=2160 SPP=24 python3 /chemin/Granite/Atelier/coupe.py`, puis la même commande avec `ETAT=apres`. Lire les EXR avec `python3 /chemin/Granite/Atelier/mesurer.py avant` et `python3 /chemin/Granite/Atelier/mesurer.py apres`.
3. Pour le premier travelling, lancer `PREMIERE=1 DERNIERE=60 SPP=24 python3 /chemin/Granite/Atelier/tourner.py` puis `python3 /chemin/Granite/Atelier/sortir.py 1`. Répéter avec les bornes 61–120, 121–180 et 181–240 et les numéros 2 à 4. Employer un répertoire de calcul distinct pour chaque plan. Pour les plans 3 et 4, fournir respectivement les dossiers de photographie avant et après si ces sorties sont regroupées avec la vidéo.
4. Les manifestes de sortie correspondent aux fichiers réellement utilisés pour le montage. `monter.py` vérifie les huit segments contre ces manifestes, puis le montage décodé contre les segments. Une nouvelle production réclame ses propres manifestes, car les empreintes peuvent différer entre GPU ou versions des bibliothèques.
5. Pour recalculer les tableaux sur une copie de travail, utiliser dans l’ordre `Atelier/teintes.py`, `Atelier/resultats.py`, `Atelier/lecteur.py` et `Atelier/carnet.py` avec Python. Le dossier `Droits` conserve les crédits.

[Conditions d’utilisation](DROITS.md) · [Historique des archives sur GitHub](https://github.com/bdubois-builds/mont-saint-michel-3d/tree/main/Films/Archives)
