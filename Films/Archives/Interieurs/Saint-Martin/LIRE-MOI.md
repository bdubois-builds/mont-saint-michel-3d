# La crypte Saint-Martin du Mont-Saint-Michel

## Regarder la salle

Ouvrir **Crypte-Saint-Martin.blend** avec Blender 4.5 LTS. Ce fichier est autonome. Il s’ouvre sur la vue du sanctuaire. Utiliser F12 pour voir les matières, le jour à travers le verre et l’éclairage de l’abside. Le mode Solide donne les volumes et les couleurs de travail.

Les douze caméras sont dans **SM 07 • Cadres**. Sélectionner une caméra dans l’arborescence et la définir comme caméra active avec Ctrl + pavé numérique 0. Pour voir la salle au milieu de l’abbaye, utiliser le master fourni séparément.

La seconde scène **Saint-Martin • Parcours 15 s** contient trois mouvements modifiables, en 2 560 × 1 072 à 24 images par seconde.

| Images | Sujet | Focale |
|---|---|---|
| 1 à 144 | Découverte du sanctuaire depuis l’entrée | 19,7 mm |
| 145 à 240 | Boucles de plomb de la baie orientale | 49 mm |
| 241 à 360 | Du berceau à l’autel | 20 mm |

La séquence est préparée dans Blender. Le dossier contient des images fixes sans montage vidéo ni audio. Les paramètres Cycles pour le rendu de la salle montent à 192 échantillons avec débruitage. Les JPEG de contrôle sont calculés à des résolutions et nombres d’échantillons réduits.

## Restitution

La figure 16 d’Édouard Corroyer (1877), repère B′, donne les proportions en plan sous le bras sud du transept. Les figures 54 et 244 publiées par Paul Gout (1910) documentent les faces ouest et est. Sur les 24 fichiers photographiques du dossier, 15 ont été retenus pour le corpus. Huit montrent la chapelle Saint-Étienne. Un autre montre une travée à ogives. Le plan de Notre-Dame-sous-Terre a également été écarté. Le fichier **References.csv** donne les crédits, les liens et les empreintes des 28 sources examinées. **Carnet-Saint-Martin.pdf** rapproche les vues du modèle et les photographies.

La salle mesure 7,78 × 8,58 m hors abside dans le modèle. La hauteur libre sous le berceau atteint environ 7,86 m. L’abside, d’un rayon intérieur de 1,935 m, est décalée de 32 cm. Le départ du passage comporte cinq marches de 15,2 cm. La dalle de l’autel mesure 1,54 m de large. Le sol est à la cote 71,05 m dans le repère du Mont. Ce sont des choix de restitution. Les dimensions et les élévations ne bénéficient pas de la précision d’un relevé laser intérieur.

Le mur, le doubleau, les ébrasements et le cul-de-four ont leurs propres assises. L’attribut **assise** varie la couleur de chaque pierre. Les nœuds de matériau gèrent le grain du granit, l’usure et la patine de la chaux. Les joints sont en profondeur. Les blocs sont regroupés par partie de l’édifice pour faciliter l’édition. Pour modifier une pierre seule, sélectionner sa géométrie liée en mode Édition.

Les cinq fenêtres ont des verres à deux faces et des plombs distincts. La baie de l’abside reprend les boucles et les trois traverses visibles sur la photographie de Dennis G. Jarvis. Les quatre variantes de verre soufflé ont un indice de réfraction de 1,51. Le verre ne comporte pas d’émission. Les sources surfaciques sont exclues des rayons de caméra, de réflexion et de transmission. Le verre utilise une transmission simplifiée pour les rayons d’ombre. Le jour froid et les éclairages chauds au pied de l’abside sont une interprétation des photographies.

**Plan-et-coupes.pdf** présente le plan et deux sections extraites des triangles du fichier autonome avant les biseaux. La coupe A traverse l’axe de l’autel. La coupe B montre le profil transversal du berceau à l’ouest du doubleau. Le mur du fond de cour est un élément de décor. Seuls les premiers mètres des circulations sont restitués.

## Contrôles et fabrication

**Controle.txt** réunit les mesures de la voûte, des marches et des cadrages, ainsi que les dégagements des trois trajectoires. Les 3 276 sondes sont un échantillonnage des douze cadres. **Inventaire-3D.xlsx** distingue les salles du parcours existant et les modules implantés dans le master. Les départs de circulation sont modélisés. La visite continue vers les salles voisines reste à compléter.

Aucune installation de Python n’est nécessaire pour ouvrir les fichiers Blender. Pour reconstruire la géométrie, utiliser Python 3.11 avec le module bpy 4.5.17 et Shapely 2.1.2. Depuis le dossier parent de Saint-Martin, utiliser une destination distincte pour la reconstruction.

```sh
python Saint-Martin/Atelier/construire.py /tmp/Crypte-essai.blend
python Saint-Martin/Atelier/verifier.py
python Saint-Martin/Atelier/coupes.py /tmp/Coupes-SM.json
python Saint-Martin/Atelier/plan.py /tmp/Coupes-SM.json
python Saint-Martin/Atelier/rendus.py Saint-Martin/Crypte-Saint-Martin.blend /tmp/Rendus-essai 1024 32 1 3 4 6
```

Le vérificateur lit le fichier fourni à côté du dossier Atelier. Pour régénérer le carnet et les références, passer aux scripts **carnet.py** et **references.py** le chemin de `Traverse/References/par-zone/abbaye/interieur/crypte-saint-martin` dans le fonds documentaire. Le carnet utilise Pillow, ReportLab et les polices Noto Sans et Noto Serif. L’inventaire utilise openpyxl, le classeur antérieur de la Roue et le master.

Les licences et les crédits sont détaillés dans **Credits-modele.md**, **Licences-modele.md**, **GPL-3.0.txt** et **References.csv**. Les photographies conservent les licences de leurs auteurs.
