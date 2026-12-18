# Du Poulain aux logis · Mont-Saint-Michel V47

[Ouvrir le carnet PDF](Mont-V47.pdf) · [Récupérer l’atelier complet](Mont-V47-Atelier.zip) · [Examiner les volumes dans Blender](Terrasses-V47.blend) · [Vérifier le ZIP](Mont-V47-Atelier.zip.sha256)

![Le jardin et la descente des logis](Images/V47-Jardin.jpg)

## Consulter la restitution

Extraire le ZIP puis ouvrir `Comparer.html` localement. Faire glisser la séparation entre les deux versions. Six cadrages Cycles montrent les mêmes surfaces avec la même lumière par paire. L’onglet **Atlas du Mont** donne neuf orientations de la scène entière. Les images et le lecteur fonctionnent hors connexion.

Dans Blender 4.5, `Terrasses-V47.blend` contient les 16 nouveaux objets aux coordonnées du Mont, 14 images intégrées, sept caméras et un soleil. Les deux secteurs sont éloignés dans le repère du site. La caméra initiale cadre le jardin. Les façades déjà présentes, le terrain d’origine et les bâtiments voisins demandent la scène complète. La porte du jardin est fixe.

### Reconstituer la scène complète

Copier le dossier V47 sur un SSD disposant de 2 Go libres. Dans ce dossier, avec Python 3.9 ou ultérieur et une connexion à GitHub, lancer

```sh
python3 telecharger.py
python3 telecharger.py --verifier
```

Conserver ensemble `Relief/Scenes/Mont-V47.blend` et `Tournage/Traverse-Tournage.blend`. Le script vérifie les empreintes et préserve un fichier existant qui diffère. La bibliothèque de tournage V19 reste partagée. Pour consulter directement un clone, placer les dossiers d’archives V19 et V47 côte à côte avec leurs blocs. Les empreintes figurent dans [index.json](index.json). L’atelier seul tient dans le ZIP.

## Périmètre

- **Sud-ouest** · Le soutènement ouest retrouve son soubassement, un glacis dallé, des raidisseurs, des exutoires et une rive maçonnée. La galerie se prolonge sous les deux arcs conservés. Les rochers et la végétation reprennent les points d’appui de part et d’autre de la voie du Poulain.
- **Est** · La terrasse des logis suit le pli du mur avec des couvertines à coupe d’onglet. Une plate-bande et une fosse d’arbre occupent le jardin. Une double volée et trois marches basses descendent du seuil de 64,422 m à 57,731 m, avec un accès au jardin vers 61,326 m. Ces cotes décrivent le modèle en NGF-IGN69.
- **Raccords** · Deux modificateurs de masque masquent localement les surfaces photographiques conservées. Une clé de forme ajuste le terrain et le dégage sous les dalles. Pour comparer manuellement dans la scène, masquer la collection V47, désactiver ses deux modificateurs « Dépose des bords ouverts » sur les tribunes et le Châtelet, puis régler « Raccord au granite » à zéro sur « Versants et grève du Mont ». Les versions précédentes demeurent intactes.
- **Hypothèses** · Les photos et le laser contraignent l’implantation. Le détail du calepinage, le nombre de marches, l’huisserie, les garde-corps, les évacuations et les essences végétales sont interprétés. Les façades hautes au-dessus du jardin, plusieurs parements au-dessus du Poulain et certains raccords supérieurs de l’abbatiale et de la Merveille restent à reprendre.

## Contrôles et limites

[Résultats](Mesures/bilan.json) · [Coupe du degré](Mesures/coupe.csv) · [Sondages](Mesures/volées-V47.csv) · [Carte de priorités par cubes de 5 m](Mesures/zones-apres.csv) · [Atelier de calcul](Atelier/NOTICE.md)

- La scène rouverte compte 6 733 objets. La position de la caméra de tournage est vérifiée sur 2 304 images. La caméra reste à 15,77 m ou plus des nouveaux triangles aux images contrôlées. Les objets ajoutés possèdent des UV et des matériaux à nœuds. Parmi leurs 516 954 triangles, aucun doublon exact détecté après arrondi à 0,1 mm. Le test laisse possibles des recouvrements partiels ou des interférences avec les objets anciens.
- Neuf lignes, de 6,5 à 110,2 cm dans le repère latéral du degré, donnent 5 922 sondages verticaux à partir de 2,04 m au-dessus du profil prévu. Aucun écart au profil ne dépasse la tolérance de 12,1 mm prévue pour les chanfreins. Ressaut maximal de 17,2 cm. Ce contrôle porte sur les surfaces de l’escalier. Il ne certifie ni la sécurité physique ni la traversée de la porte.
- 228 échos sur la bande ont été répartis en 19 tranches de 50 cm, la dernière étant tronquée. L’écart absolu médian entre l’écho le plus bas et le profil central modélisé à la même abscisse est de 12,5 cm. Le maximum de 56,2 cm se situe à 0,93 m du départ. Le nuage sert au calage. Il comprend des retours de murs et de végétation, et ne constitue pas une validation indépendante des marches.
- Neuf projections à 6 pixels par mètre comptent la première surface opaque visible portant l’une des cinq anciennes matières photographiques. Dans les deux emprises détaillées, le total passe de 91 687 à 8 874 pixels. Pour l’ensemble des cinq matières sur le Mont il passe de 238 284 à 155 005. Les vues se recoupent, un même point peut compter plusieurs fois et les arbres peuvent cacher un mur. Ce sont des indices visuels de priorité. Une matière photographique peut aussi couvrir un maillage très détaillé comme la flèche.

## Origine des données

Scène parente [V46 · jardin haut et cour du degré](https://github.com/bdubois-builds/mont-saint-michel-3d/tree/415d6ca382299c25f0f29bb7eddd1bd32b237fd6/Films/Archives/V46). [Photographies consultées, crédits et liens](Mesures/photographies.csv) · Wikimedia Commons, vues 040, 053, 060, 064 et 070 de la collection du projet. Les images originales servent de référence visuelle. Seuls les rendus Blender et les cartes de calcul sont fournis ici.

© IGN, LiDAR HD, dalle 0367-6847, acquisition du 4 mars 2026, édition du 20 novembre 2026. [Licence Ouverte 2.0 et repère géographique](Droits/IGN.md). [Crédits du modèle](Droits/Credits-modele.md) · [Conditions des apports](DROITS.md). Les licences antérieures et les droits des tiers restent applicables.

