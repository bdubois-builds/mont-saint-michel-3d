# Six arrêts dans la montée du village

La [projection V18](https://github.com/bdubois-builds/mont-saint-michel-3d/blob/8be29f87518c5dc5c0ba16e0c24473f35b952f63/Films/Archives/V18/Projection-V18.mp4) mesure 1 436 × 600 pixels à 24 images par seconde. Elle permet de retrouver les plans fournis et de séparer les effets de mouvement des défauts de géométrie. Elle représente un état antérieur du modèle. Les photos au sol sont les témoins du monument.

| Capture | Indice depuis zéro | Temps | Repère de cadrage |
|---|---:|---:|---|
| 1 | 1279 | 53,292 s | Enseigne à droite et angle du muret |
| 2 | 1300 | 54,167 s | Lanterne, volet vert, pignon au fond et départ des marches |
| 3 | 1339 | 55,792 s | Ressaut de pierre à gauche de la volée |
| 4 | 1368 | 57,000 s | Double ligne de couvre-murs au centre |
| 5 | 1379 | 57,458 s | Deux chaperons au premier plan à gauche, retour du mur à droite |
| 6 | 1417 | 59,042 s | Crénelage sous les deux drapeaux du Châtelet |

Les trames ont été reconnues visuellement puis extraites par indice avec FFmpeg. Une seconde extraction par temps de présentation donne six fichiers JPEG identiques octet par octet. Les crédits figurent dans [la notice V18](https://github.com/bdubois-builds/mont-saint-michel-3d/blob/8be29f87518c5dc5c0ba16e0c24473f35b952f63/Films/Archives/V18/Credits.md).

L’archive V18 fournit le film. Les positions des six caméras sont donc reconstituées pour la scène des Pinacles. Les premiers axes suivent les positions du parcours du bourg. Sur un extrait de la géométrie avant modification, les arêtes visibles et leur profondeur permettent d’associer des coordonnées du modèle à des repères dans la projection. Plusieurs ajustements par moindres carrés robustes et un calage visuel final fixent la position, l’orientation et le champ de chaque prise. Les focales supposent un capteur de 36 mm en cadrage horizontal. Elles reproduisent approximativement le champ dans Blender. La perspective des fenêtres proches et des pierres en bord de cadre reste incertaine, en particulier à droite de la première vue. Les extraits du film conservent le flou de mouvement original.
