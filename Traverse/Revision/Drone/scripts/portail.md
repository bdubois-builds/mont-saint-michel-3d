# Collatéraux de la nef et pignon des anciennes infirmeries

Le relevé passait devant le verre de la baie .007, côté nord, à environ 26 à 32 mm de sa surface. Deux assises de la première travée sud masquaient aussi le pied de .001. Le relevé recouvrait une partie de .002 et s’arrêtait au milieu du contrefort, sans raccord avec la maçonnerie restituée.

Le modificateur `Nef • dégagement des trois baies` retire ces faces localement de la géométrie évaluée. Il préserve les maillages sources et les matériaux des vitres. Deux glacis, des assises de granite, les écoinçons et le second tableau reprennent la façade au droit de ces retraits. Les vantaux, les volumes de circulation et les fenêtres d’origine sont conservés.

Au-dessus de la porte des anciennes infirmeries, à gauche du portail sur la capture 4, un parement continu suit le berceau du toit. Le bandeau de base est au-dessus du passage. La forme du jour de comble et celle des claveaux sont une interprétation du profil visible du relevé. Le petit jour est une niche grillée à fond de bois. Une frange du relevé en suspension sur la rive droite est masquée.

## Contrôles géométriques partiels dans Blender 4.5

Les projections des trois vues du contrôle photographique ont été reprises sur les triangles évalués des objets du secteur, sans simulation de la lumière.

| Vue | Pixels des alertes | Première surface atteinte après reprise |
|---|---|---|
| 008 | (160, 416) et (177, 416) | Verre de .007 |
| 009 | (167, 396) et (167, 399) | Même pierre du contrefort |
| 016 | (334, 231) et (334, 233) | Parement de la travée sud |

La grille au pas de 4 cm couvre 1 906 points de .007 et 4 706 points de chacune des deux baies sud. Des rayons de 1,20 m ont été lancés vers l’extérieur à partir de la face du verre. Les contacts sont comptés par surface, un rayon pouvant toucher plusieurs objets.

| Baie et surface testée | Avant | Après |
|---|---:|---:|
| .007 · relevé | 1 208 | 0 |
| .001 · mur du portail | 784 | 0 |
| .002 · relevé | 4 079 | 0 |
| .002 · mur du portail | 72 | 0 |
| .002 · retour de Saut-Gaultier | 505 | 505 |

Aucun des 11 318 rayons ne touche les deux nouveaux objets. Le retour de Saut-Gaultier demeure visible devant une partie de la base de .002. Ces sondes ne mesurent pas la transmission optique.

Les deux nouveaux maillages totalisent 4 319 faces. Les vérifications ne trouvent aucune arête non-manifold et aucune face d’aire UV nulle.

Le contrôle des dégagements reprend la grille de 8 cm et les trajectoires de `Construction/sonder_degre.py`. Sur 77 491 positions, 2 134 sont proches des volumes de la reprise. Aucun rayon vertical de 0,205 à 2,03 m au-dessus du sol ne heurte ces ajouts. Aucune surface ajoutée ne se situe à moins de 12,5 cm des sondes à 0,38 et 1,54 m.
