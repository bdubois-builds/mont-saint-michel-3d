# Refaire les coupes et la visite

Le dossier Raccord-TC doit être voisin de [Trente-Cierges](../../Trente-Cierges/LIRE-MOI.md) pour extraire de nouveau la scène 00 du [commit e54be83](https://github.com/bdubois-builds/mont-saint-michel-3d/commit/e54be8390df8bf8eff0b77dc7ff454d1e896e087). Les deux fichiers Blender, les DXF, le lecteur et les PDF publiés s’ouvrent indépendamment. Pour refaire les extractions, restaurer les neuf bibliothèques avec la disposition de l’édition précédente et conserver les fichiers du ZIP, en particulier Sources. Les originaux sont référencés dans Sources.csv. Les trois plans déjà recalés sont ceux de Trente-Cierges/Plans. Les trois coupes originales sont aussi fournies.

Utiliser une copie de travail. Les scripts régénèrent les fichiers de sortie. Le cache calculs contient les triangles extraits et les tests intermédiaires. Il est exclu de la publication. Le repère TC a son origine de hauteur au niveau théorique de 70,35 m du modèle. X va vers le chevet, Y vers le nord de la maquette. Intersections.json donne la matrice vers le monde, les axes locaux et les identifiants des objets. Le profil longitudinal est développé sur une ligne brisée distincte du trajet animé.

## Calcul

Depuis Raccord-TC, définir B vers Python 3.11 avec bpy 4.5.17, numpy 1.26 et shapely 2.1. L’autre Python utilise numpy, ezdxf, reportlab, Pillow et PyMuPDF. Le test du lecteur utilise Playwright et Chromium. NOTO peut désigner le dossier des TTF Noto Sans et Serif en Regular et Bold.

```sh
python3 Atelier/sources.py
python3 Atelier/calage.py
"$B" Atelier/prelever.py
"$B" Atelier/profil.py
"$B" Atelier/traversee.py
"$B" Atelier/branche.py
"$B" Atelier/ecorche.py
"$B" Atelier/epreuves.py Traversee 1120 16 Rendus 1 145 219 329 449 549 594 674 731 810 970
"$B" Atelier/epreuves.py Coupe-D 1440 16 Rendus 1
```

La scène 27 fournit les positions et directions des images 8 641 à 8 785. Le raccord utilise une interpolation cubique de Hermite sur 96 intervalles et une variation adoucie de focale, de 18,8 à 22 mm. Les 768 poses de la scène 28 commencent à l’image 241. Une correction transversale progressive de 16 cm au plus ménage le virage devant les bancs. La lumière du promenoir est recomposée pour cette branche. Le master source est ouvert en lecture et son empreinte est vérifiée.

## Deux contrôles distincts

- Parcours.csv et Verification.json étudient une approche de diagnostic suivie de la caméra initiale, jusqu’à X = 9,84 m. À chaque centimètre environ, treize points couvrent un segment de 60 cm perpendiculaire au trajet. Cinq hauteurs sont contrôlées latéralement. Les indices des essais de déplacement du fût concernent les 768 images de la scène 28 seule. Le fût est assimilé à un cylindre plein hors base.
- Camera.csv et Trajet.json détaillent le mouvement de la nouvelle visite. À chaque pose, 48 directions à huit hauteurs, plus le sol et la sous-face en 49 points, testent le voisinage de l’axe. La recherche horizontale s’arrête à 3 m. La comparaison avant et après emploie les mêmes rayons sur les mêmes images, de 650 à 759. Ce sont des tests discrets avant modificateurs sur les mailles visibles au rendu du master. Ils ne garantissent ni un volume continu libre à toute hauteur ni l’accessibilité du monument.

Les fichiers Pointes.csv et Calage.json donnent les coordonnées image, les transformations de l’atlas, les résidus avec retrait successif d’un appui, puis une similitude de sensibilité. Le point PR4 de C16 est écarté car peu lisible. Le registre Niveaux.csv emploie les coordonnées en pixels depuis le haut gauche des originaux. La sensibilité déplace les deux traits de sol de deux pixels en sens contraires à échelle fixe. Elle ne couvre ni les déformations du papier ni les changements d’état.

## Édition sans réextraire le master

Les commandes suivantes peuvent être exécutées à partir de la seule archive Raccord-TC, avec les images, les tableaux et les intersections déjà fournis.

```sh
python3 Atelier/dessins.py
python3 Atelier/carnet.py
python3 Atelier/releve.py
python3 Atelier/lecteur.py
python3 Atelier/controle.py
python3 Atelier/test_lecteur.py
```

Contrôle de l’édition téléchargée avant toute régénération avec `sha256sum -c SHA256SUMS`. Les rendus et les identifiants internes de Blender ou de DXF peuvent différer après régénération.
