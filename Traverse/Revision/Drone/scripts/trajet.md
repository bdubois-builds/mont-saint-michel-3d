# Contrôle des caméras

Dans Blender 4.5, ouvrir la copie corrigée, placer le dossier `scripts` sur le chemin d’import et appeler `trajet.verifier()` avant tout retrait des animations. La fonction renvoie des données sérialisables en JSON. Elle conserve l’image courante et la caméra active.

Le mouvement de « Traversée • plan-séquence » va du parvis à la croisée et en revient. Ses 1 721 positions sont évaluées sur les trois courbes de translation. Les vues « Plan » et « Drone » sont des caméras fixes. Le script teste leurs positions séparément. Si les caméras de l’album sont absentes, il reprend les postes de `prises.json`.

Pour chaque position, le test recherche la surface la plus proche parmi les maillages évalués dont les noms figurent dans `ouvrages`. Entre deux images séparées par un déplacement de longueur L, une borne inférieure de la distance sur le segment est la moitié de la somme des distances aux extrémités moins la moitié de L. Le rapport signale chaque segment dont la borne est inférieure à 15 cm et chaque poste fixe situé à moins de 15 cm d’une surface testée.

La couverture du réfectoire fait l’objet d’une mesure séparée qui porte sur les versants en ardoise et le faîtage en plomb. Un écart vertical négatif dans `postes_aplomb` indique que le poste est sous le toit, comme pour les vues intérieures. Le minimum oblique est la distance à la couverture dans l’espace.

Le test porte sur le centre optique et les segments entre images entières, avec les bâtiments dans leur état à l’image indiquée. Il ne contrôle ni le cadrage, ni les mouvements entre sous-images, ni les objets extérieurs à la liste, ni l’appartenance d’un poste au volume intérieur d’un solide fermé.
