# Les lancettes du versant sud · V55

[Film de six secondes](Drone-V55.mp4) · [Vue d’ensemble](Images/Grand-Infirmeries.jpg) · [Détail des baies](Images/Grand-Lancettes.jpg) · [Carnet PDF](Mont-V55.pdf) · [Atelier hors ligne](Mont-V55-Atelier.zip) · [Extrait Blender](Poulain-V55.blend)

La restitution porte sur le mur sous les anciennes infirmeries, la loge, les trois lancettes, le renfort à grille, le petit massif et l’empierrement au bord de la voie du Poulain. Le lierre, les graminées et les arbustes sont en relief. Un second groupe d’arbustes complète le pied de l’éperon occidental de la V54.

## Voir les changements

Décompresser l’atelier et ouvrir `Comparer.html`. Les 18 paires de vues sont synchronisées avec une séparation mobile. Pour faire défiler les points de vue, utiliser les flèches. Les deux plans du film montrent d’abord les appuis et le jour bas, puis les embrasures. La scène autonome s’ouvre dans Blender 4.5. Elle comprend deux trajets lents de 15 secondes dans le secteur des baies. Les deux fichiers Blender sont disponibles séparément du ZIP.

## Vérifications

| Échantillon IGN | Mesures | Médiane V54 | Médiane V55 | Écarts au-delà de 50 cm |
| --- | ---: | ---: | ---: | ---: |
| Bâtiment | 729 | 6,21 cm | 3,24 cm | 3 → 0 |
| Sol | 1 377 | 6,91 cm | 2,60 cm | 157 → 0 |
| Non classés | 332 | 3,78 cm | 1,66 cm | 11 → 1 |

Sur les quatre zones sondées, 18 rayons sur 93 091 restaient sans contact dans la V54. Tous trouvent maintenant une surface. Les contreforts masquent la base des deux lancettes latérales sur 30 des 288 visées. Les profils des plombs, les menuiseries, l’intérieur de la loge et les plantations restent des hypothèses. Ces contrôles locaux utilisent le même nuage pour le réglage et la vérification.

La scène complète compte 6 883 objets. Les 26 ajouts comprennent 38 646 pièces fermées et 1 331 882 triangles. La traversée initiale garde ses 2 304 positions. Les modifications des ouvrages antérieurs utilisent des masques et une clé de forme réversibles.

## Retrouver la scène intégrale

Exécuter `python3 telecharger.py` dans un dossier de travail. Conserver la position relative de `Poulain/Scenes/Mont-V55.blend` et `Tournage/Traverse-Tournage.blend`. Pour le seul fichier local, utiliser `python3 recuperer_extrait.py`. Les deux programmes vérifient leurs téléchargements par empreinte.

[Notice technique](Atelier/NOTICE.md) · [Crédits et photographies](Droits/Poulain.md) · [Conditions d’usage](DROITS.md)
