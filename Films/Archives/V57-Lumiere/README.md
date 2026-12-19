# Les heures du Mont
### Le Mont-Saint-Michel · 50 points de vue 4K · Scène V57

[Planche 1 à 25](Planche-01.jpg) · [Planche 26 à 50](Planche-02.jpg) · [Ouvrir le carnet PDF](Les-heures-du-Mont.pdf) · [Parcourir les originaux](4K/) · [Lire le tableau des comparaisons](Donnees/Comparaisons.csv)

Pour découvrir le parcours en cinq images, commencer par [les remparts](4K/B03.jpg), [l’entrée du Châtelet](4K/E03.jpg), [le cloître](4K/C02.jpg), [la salle des Hôtes](4K/I05.jpg) et [le dernier rayon sur la baie](4K/B10.jpg). Pour préparer les corrections, passer directement à la page 4 du carnet.

## Regarder et comparer

Décompresser le dossier entier, puis ouvrir **index.html**. La galerie lit les images locales. Les liens du PDF vers les JPEG 4K et les sources externes demandent une connexion.

- **Comparer** juxtapose le rendu et la photographie. La note indique l’écart de point de vue et suggère le prochain contrôle. Les flèches changent de cadre et la touche **C** alterne entre les deux modes.
- **Agrandir**, puis **100 %**, permet d’examiner les matériaux dans le JPEG original. Cliquer sur le détail voulu puis faire glisser l’image. Dans la visionneuse, **C** alterne entre la photo et le rendu.
- **Lumière** en bas de la galerie ouvre cinq cadres avec un curseur de comparaison. Il superpose le rendu et sa couleur diffuse sur la même caméra. Les fiches techniques figurent aux pages 58 à 62 du carnet.
- **Situer** montre la position de la caméra et la direction de visée dans le plan horizontal. Le cône donne l’ouverture horizontale indicative, sans calcul d’occultation. Les hauteurs sont celles de la scène.
- **Planche** filtre les lieux et les avis. **Garder** signale une proposition de cadrage, **Vérifier** un point à documenter, **Reprendre** une correction recommandée avant un plan rapproché.
- Marquer un favori avec le cœur ou la touche **F**, puis ouvrir **Favoris** et choisir **Exporter** pour obtenir la liste des plans. Le stockage des favoris dépend du navigateur.

Si le navigateur bloque les fichiers locaux, lancer `python3 -m http.server 8000 --bind 127.0.0.1` dans le dossier et ouvrir [la galerie sur cet ordinateur](http://127.0.0.1:8000/index.html). Arrêter le serveur avec Ctrl+C.

## Contenu et méthode

| Dossier | Contenu |
| --- | --- |
| `4K/` | 50 JPEG RVB, 3 840 × 2 160 pixels natifs, 16:9, qualité Blender 100. |
| `Photos/` | 50 photographies et extraits de référence. Correspondance et crédits dans [References.csv](Donnees/References.csv). |
| `Matieres/` | Cinq passes techniques 4K distinctes des cinquante tirages. Les 15 zones mesurées sont consignées dans [Matieres.csv](Donnees/Matieres.csv). |
| `Planches/` | Vignettes de navigation. Le PDF utilise aussi des reproductions allégées. |
| `Donnees/` | Comparaisons, réglages des caméras, statistiques des tirages, orthoprojection de la scène et catalogue JSON. |
| `Atelier/` | 50 cadrages, paramètres de lumière, contrôles d’intégrité et scripts de rendu. Les deux fichiers Blender se récupèrent séparément. |
| `Droits/` | Attributions et conditions des contributions et ressources antérieures. |

La [scène V57](https://github.com/bdubois-builds/mont-saint-michel-3d/tree/45305d74c71fffe626095cc3577212b488091869/Films/Archives/V57) est celle de la [PR 58](https://github.com/bdubois-builds/mont-saint-michel-3d/pull/58), avec la bibliothèque de tournage V19, 7 015 objets, image 398. Les portions issues de photogrammétrie restent présentes. La géométrie et les matériaux sont conservés. La caméra, le soleil et le ciel changent. Les éclairages d’appoint du modèle sont conservés. Chaque tirage vient de Cycles en une prise fixe, sans agrandissement, retouche générative ni composition de la photo de référence dans l’image.

Blender 4.5.17 LTS, RTX 6000 Ada et OptiX. Échantillonnage adaptatif, au moins 24 échantillons, jusqu’à neuf rebonds, OpenImageDenoise en qualité haute, AgX avec contraste moyen fort. Les valeurs de [Cameras.csv](Donnees/Cameras.csv) précisent le plafond d’échantillons de chaque vue et son exposition. Sept ambiances emploient six [ciels HDRI](Droits/Ciels.md). Les noms d’heure décrivent un choix de lumière. Ils ne fixent aucune date ni marée.

Le classement est un avis visuel. Le moment, la focale, la marée, les plantations et l’état des travaux peuvent différer sur les photographies. Les correspondances de détail servent à comparer une surface ou une silhouette. Elles ne suffisent pas à mesurer des cotes, à déduire une couleur de texture ni à valider un raccord LiDAR. Les valeurs de gris de [Controle.csv](Donnees/Controle.csv) sont lues dans le JPEG final sur 8 bits. Les extrêmes indiquent la proportion de pixels noirs et blancs.

### Interpréter la couleur diffuse

Le module `couleurs.py` de l’atelier donne la sortie DiffCol du moteur Cycles avec huit échantillons, sans débruitage, au profil Standard et à exposition nulle. Le point de vue et les paramètres optiques sont ceux du tirage associé. La sortie représente la composante diffuse du matériau, y compris les éventuelles variations déjà inscrites dans la texture. Les matériaux réfléchissants ou transmissifs, le ciel et les fenêtres ne sont pas de bons témoins de la couleur de la pierre.

Les coordonnées de `Matieres.csv` sont en pixels dans une image 3 840 × 2 160, origine en haut à gauche. Chaque carré de côté indiqué est centré sur (x, y). Le bord inférieur et le bord droit sont exclus. Les valeurs R, V, B et Y sont les médianes arrondies des canaux et du niveau de gris (0,299 R + 0,587 V + 0,114 B) dans chaque JPEG. Les comparaisons portent sur des plages du même fichier. Il serait trompeur de soustraire directement les valeurs des vues AgX et Standard ou d’en déduire une mesure physique de lumière.

### Retrouver les objets dans Blender

[Reperage.csv](Donnees/Reperage.csv) réunit 36 rayons sur huit vues. La colonne « repere » indique le détail visé au départ. Pour identifier ce qui se trouve réellement au centre du pixel, lire « objet » et « materiau ». Le script utilise la première intersection de la scène évaluée et recherche la face voisine sur le maillage après application des modificateurs. Feuillages et surfaces transparentes peuvent intercepter le rayon. Les coordonnées sont exprimées en mètres dans le repère de la maquette. Les indices de face dépendent de cette version.

- **A07**. Sur la toiture claire en bas à droite, le point (2 867, 1 969) touche « Merveille » et le point voisin (2 754, 1 962) touche « Descente • murs, lumière et ferronneries ». Examiner cette limite de maillage dans une coupe avant de supprimer des faces.
- **F02**. Les deux sondages dans le pinacle E03 utilisent « Dentelle V37 • granite et patine de versant ». Le mur en retrait utilise « V39 • granite appareillé des baies ». Distinguer les deux surfaces lors de l’étalonnage.
- **J01 et J02**. Le grand parement V29, le retour du coude et les murets du village sont des objets distincts. Un rayon ne permet pas de conclure à un mur en double.
- **I01**. Les trois sondages dans le dallage de la nef trouvent le même matériau. L’écart de luminosité est beaucoup plus marqué dans le rendu avec éclairage.

## Copie sur SSD

Copier le dossier complet et, depuis ce dossier sur le Mac, contrôler l’intégrité des tirages et des annexes avec `shasum -a 256 -c SHA256SUMS`. Le manifeste exclut son propre fichier et le programme de récupération.

Pour récupérer uniquement cette étude depuis GitHub, enregistrer [sur_ssd.py](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/etude/lumiere-v57/Films/Archives/V57-Lumiere/sur_ssd.py), puis indiquer le dossier voulu. Le script contrôle les empreintes et préserve les fichiers différents déjà présents.

```sh
python3 sur_ssd.py --dossier "/Volumes/MonSSD/Les-heures-du-Mont"
```

L’option `--images` limite le transfert aux 50 JPEG 4K et au manifeste. Dans ce cas le programme vérifie directement les fichiers téléchargés. La galerie nécessite le lot complet.

## Refaire un rendu

Consulter les paramètres avec `python3 Atelier/rejouer.py --liste`. Pour le calcul, utiliser une machine de rendu Linux avec Python 3.11, le module `bpy==4.5.17`, NumPy et un GPU NVIDIA compatible OptiX. Le Mac peut servir à la consultation et à la sauvegarde indépendamment de cette configuration.

Depuis un dossier neuf, les commandes suivantes récupèrent et vérifient les blocs de la scène et sa bibliothèque, puis rendent deux vues. Les ciels sont téléchargés auprès de Poly Haven au premier usage et vérifiés par empreinte. Le résultat d’un rendu peut varier légèrement selon les versions des pilotes et du débruiteur.

```sh
mkdir Reprise
cd Reprise
python3 ../Atelier/telecharger.py
python3 ../Atelier/rejouer.py B03 C01
```

Pour calculer les cinquante vues à la suite, utiliser `python3 ../Atelier/rejouer.py --serie` dans un dossier préparé sans tirages existants. Le programme refuse d’écraser une image ou ses paramètres. Prévoir le temps de calcul et les frais éventuels sur une machine louée.

Pour recalculer les cinq passes de contrôle après le premier tirage, exécuter `python3 ../Atelier/couleurs.py` depuis le même dossier. Le programme crée les fichiers dans `Controle/`.

Pour rejouer les 36 sondages, exécuter `python3 ../Atelier/sondages.py` dans le dossier où se trouvent les scènes. Ce contrôle utilise le processeur.

## Provenance

Projet Mont-Saint-Michel 3D, bdubois-builds. Prises de vues, éclairage et étude comparative adaptés à partir de la V57. Extérieurs en partie dérivés de [Le Mont Saint Michel](https://sketchfab.com/3d-models/le-mont-saint-michel-1ee28153b0954635999a2c897c0fad59), Drones-Center pour le Centre des monuments nationaux, 2022, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.fr). Recalage et remodélisation partielle du projet. Données © IGN, [Licence Ouverte 2.0](https://www.etalab.gouv.fr/licence-ouverte-open-licence/), et © [contributeurs d’OpenStreetMap](https://www.openstreetmap.org/copyright), ODbL 1.0. Ciels Poly Haven sous CC0.

Les photographies proviennent du [fonds par zone](https://github.com/bdubois-builds/mont-saint-michel-3d/tree/8a6e83c4f9f4e4a5991df14d5159719834753a8d) et des dossiers d’étude du projet. Leurs attributions, licences, transformations et sources figurent dans le registre et dans le carnet. Consulter la [notice du projet](DROITS.md), les [crédits du modèle](Droits/Credits-modele.md) et les [attributions de l’atlas](Droits/Atlas.md). Les licences antérieures et les droits des tiers restent en vigueur.
