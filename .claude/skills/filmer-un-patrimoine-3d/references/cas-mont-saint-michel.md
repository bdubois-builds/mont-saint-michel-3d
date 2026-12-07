# Carnet de reprise du Mont-Saint-Michel

Les valeurs ci-dessous décrivent la production livrée. Adapter les échelles, budgets, focales et seuils à la précision des sources et à la diffusion demandée sur un autre site.

## Du relevé à la scène

| Étape réalisée | Résultat et manière de le vérifier |
|---|---|
| Base aérienne | Le maillage texturé de Drones-Center compte 5 288 463 triangles dans la première scène. La dalle COPC LAZ de la mission IGN 25LHDEE compte 14 791 744 échos décodés. Le carré local de 380 m autour du Mont en contient 3 096 184. |
| Repère et ajustement | Une unité Blender vaut un mètre. Ajouter 367 760 m à X et 6 846 810 m à Y pour retrouver le Lambert-93. Z conserve l’altitude NGF-IGN69. Après une estimation par le sommet et l’azimut, le calage de similitude exploite 40 000 échos classés en bâti. Sur 39 999 autres points, la distance médiane au triangle le plus proche est de 6,3 cm. Le 90ᵉ centile atteint 19,1 cm. Cette mesure décrit l’accord relatif sur les surfaces testées. |
| Portail et nef | La médiane de 81 échos devant le portail vaut 80,08 m. Le sol de la nef a été relevé de 1,72 m en conservant le niveau du cloître. Le seuil bénéficie d’une contrainte extérieure. La descente de dix marches entre deux portes de la maquette et les intérieurs des six maisons relèvent de la restitution. |
| Sols et végétation | Les rangs de dallage suivent les colonnades, les rigoles suivent les rues. Aux lisières traitées, les bas-côtés ont été réajustés aux hauteurs de voirie. Les brins proches du chemin utilisent des instances plus denses au rendu que dans la vue interactive. |
| Assemblage | Dans la livraison de travail, `Traverse/Traverse.blend` rassemble le site et ses matériaux avec `Traverse/scripts` pour la marche. Les scripts des deux passes d’assemblage et leurs contrôles figurent dans `Traverse/Construction/`. `Traverse/Sources.md` et `Traverse/Documentation` expliquent les hypothèses par zone. Le secteur Unreal couvre le portail et l’abbatiale. Les deux films finaux ont été rendus sous Blender 4.5 LTS. |

Le scan, le LiDAR, la cartographie et les textures ont des provenances distinctes. Les photos ont aussi un registre par œuvre. Les relevés terrestres intérieurs d’Art Graphique & Patrimoine ont été repérés comme piste documentaire. La maquette livrée utilise d’autres sources pour restituer les intérieurs. [Modèle de Drones-Center](https://sketchfab.com/3d-models/1ee28153b0954635999a2c897c0fad59) · [LiDAR HD IGN](https://geoservices.ign.fr/lidarhd) · [Parcours officiels du monument](https://www.abbaye-mont-saint-michel.fr/decouvrir/s-orienter-dans-le-monument)

## Du site aux deux films

- **Sous le chœur.** Six plans de 10, 13, 13, 14, 15 et 19 secondes à 24 i/s. La promenade suit la baie, la Grande Rue, le Grand Degré et le portail. À 65 secondes, la colonnette du chœur et le pilier de la crypte occupent presque la même position dans le cadre. Le son de la marche change de réverbération au seuil. Le carton final apparaît pendant les quatre dernières secondes du dernier plan.
- **Vol sacré.** Sept plans de 14, 6, 9, 8, 7, 9 et 7 secondes. Une orbite de 360° situe le Mont avant un zoom de 32,5 à 100,5 mm. La caméra parcourt la rue, entre dans une auberge et ressort d’un fournil après une coupe. Dans l’édition publique « Vol sacré — ambiances », une cloche synthétisée accompagne l’approche de l’église à 44 secondes. La caméra franchit le portail vers 47,7 secondes. Le dernier plan monte vers les voûtes.
- **Rendu.** Les deux films livrés comptent 3 456 images en 1920 × 1080 natif. Les 13 caméras de `Films/Atelier/Cameras-des-deux-films.blend` contiennent leurs actions. Le pilote `rendre.py` replace chaque caméra dans la maquette, règle la lumière et rend sur OptiX. L’obturateur est de 0,42 image sur la promenade et de 0,34 sur le vol. Les 33 lots utilisent 20 ou 24 échantillons Cycles, avec débruitage. Les archives contiennent les images linéaires OpenEXR demi-précision DWAA. Les rushes sont en ProRes 422 10 bits, puis le montage titré est exporté en ProRes 422 HQ Rec.709 avec PCM 24 bits stéréo à 48 kHz. La copie MP4 contient de la vidéo H.264 et de l’AAC.
- **Contrôle.** Les six plans de la promenade totalisent 2 016 images et 4 032 000 échantillons par canal. Le vol compte 1 440 images et 2 880 000 échantillons par canal. Le décodage complet, les comparaisons de raccord entre lots et la comparaison du PCM avec le mixage ont été réalisés sur les fichiers montés. Les copies de sauvegarde des masters et des MP4 ont été vérifiées par SHA-256.

## Mise en situation pour un agent de montage

**Demande.** « Reprends le trajet du bourg au sanctuaire et monte une visite de 45 secondes sans nouveau calcul. »

1. Depuis la racine du dépôt, suivre le `README.md` pour restaurer les groupes `rushes` et `son`. Dans `Films/`, lire `Les-deux-films.md`, `Credits.md` et `Atelier/Reprendre-les-films.md`. Dans `Plans`, choisir les rushes par film, numéro de plan et plage locale. Les bornes reprennent à 1 à chaque plan. Les masters existants incluent les titres.
2. À 24 i/s, fixer une durée de 1 080 images. Dans les rushes de la promenade, un découpage possible utilise la Grande Rue (plan 2, images 1 à 216), le Grand Degré (plan 3, 25 à 264), le seuil (plan 4, 1 à 288) et le chœur (plan 5, 25 à 360). Ces quatre plages inclusives donnent respectivement 9, 10, 12 et 14 secondes. Tenir une liste des entrées/sorties réelles pour que le montage se rejoue.
3. Repartir des pistes disponibles dans `Audio`. Poser les pas et la réverbération selon les nouveaux franchissements, puis reconstituer le mixage. Vérifier les droits du son choisi pour la diffusion envisagée. Pour cet exemple, produire les nouveaux fichiers dans un dossier d’édition distinct.
4. Vérifier les 1 080 images, les coupes et les 2 160 000 échantillons stéréo à 48 kHz du master de 45 s. Donner au commanditaire le montage, le son et le compte rendu mesuré. Un agent distant doit recevoir effectivement les rushes et les documents, ou un accès au volume qui les contient.
