# Les deux cryptes sous le transept

[Visite comparée](https://bdubois-builds.github.io/mont-saint-michel-3d/variante-cryptes.html) · [Carnet A3](Variante-Cryptes.pdf) · [Dossier Blender](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/Interieurs/Variante-Cryptes-Atelier.zip) · [Étude préalable](../Transept/LIRE-MOI.md)

La variante conserve les **32 scènes** du [master Nord](../Niveaux-Nord/LIRE-MOI.md). Elle déplace les deux chapelles dans le repère de l’église, reconstruit les passages et adapte les caméras. Le master Nord reste la référence. Les deux états coexistent dans le dépôt.

## Parcourir les deux accès

Ouvrir **Parcours.html** dans un navigateur. Le plan et le profil suivent chaque image mesurée. Le petit triangle donne la direction du regard. La grande vue montre le rendu Cycles le plus proche parmi les douze vues fixes. Les repères sont cliquables. Cocher « Ancien tracé » pour superposer l’état d’origine. Les plans, les données et les douze vues sont inclus dans la page. Le PDF et le ZIP sont des fichiers distincts.

Pour Blender 4.5 LTS, décompresser l’archive et garder le nom de son dossier. Depuis ce dossier, avec Python 3.9 ou plus récent, exécuter

```sh
python3 restaurer_visite.py
python3 restaurer_visite.py --verifier
```

La scène **Mont-Saint-Michel-Variante.blend** est incluse. Ses neuf bibliothèques directes et le master Notre-Dame indirect sont communs aux autres visites. Le script complète les fichiers manquants à côté du dossier, vérifie les SHA-256 et préserve les fichiers différents. Prévoir environ 890 Mo pour les bibliothèques si elles manquent, en plus du dossier. En cas de conflit, choisir une autre racine avec `--dossier`. L’ouverture du fichier .blend seul sans son arborescence donnera des éléments manquants.

| Scène Blender | Images à examiner | Parcours |
| --- | --- | --- |
| 00 | Vue générale | Variante assemblée, y compris le dégagement du Saut-Gaultier |
| 10 et ses vues | 1 à 360 pour la visite | Saint-Martin, lumières et caméras déplacées ensemble |
| 24 | 371 à 1 540 | Gros Piliers, Saint-Martin, retour ouest et Roue |
| 25 | 1 980 à 3 025 | Même mouvement sud depuis les Hôtes |
| 26 | 4 188 à 5 233 | Même mouvement sud depuis le réfectoire |
| 27 | 5 484 à 6 529 | Même mouvement sud depuis le cloître |
| 28 | 1 à 768 | Vestibule, nouveau degré et Trente-Cierges |

Les objets adaptés et les collections ajoutées portent le préfixe **V •**. La scène 28 s’ouvre à l’image 275. Pour le sud, passer à la scène 24 et examiner les images 508, 598, 625, 838, 1 052, 1 218 et 1 295. Les fichiers de visite gardent leurs durées. Les images témoins sont rendues en 1 152 × 648. Elles permettent la revue des passages avant tout nouveau tournage.

## Ce qui a changé

* **Au nord**, translation de 1,9818 m vers le nord et de 1,443 m vers le haut pour les Trente-Cierges. Le vestibule côté promenoir garde sa position. La nouvelle volée comporte neuf marches d’environ 16 cm de haut, espacées de 33 cm selon l’axe est. Les paliers rejoignent les encadrements existants. La voûte rampante et les doubleaux suivent le décalage du passage. Les trois bancs du côté nord reculent de 24 cm vers le mur.
* **Au sud**, translation de 2,0914 m le long de l’axe sud de Saint-Martin, avec une composante est de 3 mm. Les sols et les volées de 5, 9 et 15 marches restent à leur niveau. Le palier du déambulatoire et celui du retour ouest s’allongent. La reprise du mur de la cour du Saut-Gaultier dégage le passage dans la scène générale.
* **Aux deux extrémités**, les nouvelles pierres reprennent les matériaux, les joints et les teintes par assise du montage. Les éclairages accompagnent les volumes déplacés. Le mouvement de caméra est redistribué sur la longueur disponible. Dans les deux coudes du déambulatoire le regard anticipe le changement de direction.

## Ce que disent les documents

Le [plan de Gout](Documents/G392.jpg), pl. XXXV, représente l’état après restauration au niveau du promenoir. L’[étude du transept](../Transept/LIRE-MOI.md) en a déterminé un calage local sur le chœur. On reprend ses décalages transversaux, sans modifier l’échelle de l’édifice. Les trois plans comparés donnent des entraxes différents. L’accord approché avec Gout traduit le choix de cette hypothèse. Les pointages et les sources sont dans **Documents**.

La [coupe de Corroyer](Documents/T478.jpg), AD50, 1 Fi 5-478, vers 1873, donne 79 et 87 pixels de dénivellation pour 323 pixels sur 30 m. Le nord passe de 0,70 m sous le sud à 0,74 m au-dessus. On tient Saint-Martin à Z 71,05 pour préserver les escaliers en place. En calant la feuille sur Z 80,61, les deux sols devraient encore monter d’environ 1,48 m. À Saint-Martin, ce mouvement dépasserait d’environ 29 cm le plus petit intervalle mesuré sous la dalle. Il reste à relever les niveaux dans un même repère avant de choisir la version définitive. Les altitudes sont internes au modèle.

Les marches nord, les détails des voûtes et la forme des deux raccords sud sont des hypothèses de projet. La variante ne restitue pas une campagne historique déterminée. Les plans de visite représentent les objets sélectionnés pour chaque raccord. Ils omettent les ouvrages voisins hors étude.

## Vérifier

- [Carnet](Variante-Cryptes.pdf) de six feuilles A3, [table des volées](Marches.csv), [entraxe](Axes.csv), [mesures de dalle](Sondages.csv) et [contrôle de la caméra](Controle.json).
- **Plans** contient six DXF en mètres. Les calques Origine sont désactivés au chargement. Le profil suit le trajet horizontal cumulé, avec le Z interne pour ordonnée. La coupe du degré suit le centre du passage selon l’abscisse locale est.
- **Trajet**, **Visees**, **Escalier** et **Origine** conservent les valeurs image par image et les lectures de référence. La [méthode de reproduction](Atelier/REPRODUIRE.md) précise le périmètre et les limites.
- Crédits du projet [Mont-Saint-Michel 3D](Credits-modele.md), [licences des ressources](Licences-modele.md) et [provenance des deux feuilles](Documents/Sources.csv). Contribution publiée sous les conditions du projet, scripts sous GPL-3.0-or-later, créations graphiques et géométriques originales sous CC BY 4.0 dans les limites des droits détenus.

