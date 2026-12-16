# Les deux absides sous le transept

**L’entraxe médian mesuré dans Blender est de 28,23 m.** Sur le plan de Corroyer de 1873, la différence passe de +0,32 m à −0,17 m lorsque l’on change de repère. Les dessins disponibles ne permettent donc pas de justifier un déplacement définitif des cryptes. La variante des voûtes et les neuf bibliothèques restent inchangées.

- [Trois planches A3](Absides.pdf) présentent les six arcs, les axes superposés et les tests d’échelle.
- Télécharger [Comparer.html](Comparer.html) et l’ouvrir localement. Le lecteur fonctionne hors ligne. Les boutons changent la feuille, le menu change la méthode de calage et les cases isolent les traits.
- [Absides.dxf](Plans/Absides.dxf) contient les calques BLENDER, D148, C16 et G392 en mètres. Il montre le calage sur huit piles. Les cercles autour des centres Blender sont symboliques. Les traits rouges en bordure des absides suivent les impacts sur les deux parements à la hauteur médiane de chaque série.
- [Distances.csv](Distances.csv) et [Regles.csv](Regles.csv) distinguent le pointé antérieur, la nouvelle lecture des arcs, le calage sur les piles et les essais de graduation. Les décimales supplémentaires facilitent les contrôles numériques.

## Ce qui change

| Document | Pointé précédent | Courbes à l’échelle de l’Atlas | Calage sur huit piles | Écart de ce calage avec Blender |
|---|---:|---:|---:|---:|
| Corroyer, D148, 1873 | 28,56 m | 28,55 m | 28,06 m | −0,17 m |
| Corroyer, C16, 1877 | 29,08 m | 29,16 m | 29,98 m | +1,75 m |
| Gout, G392, après restauration | 28,24 m | 28,18 m | 29,36 m | +1,13 m |

À échelle inchangée, la relecture des arcs déplace les résultats de 1 à 9 cm. Le calage sur les piles fait varier les distances de 50 à 117 cm environ. Les deux plans de Corroyer sont apparentés. Gout présente un état après restauration. Faire une moyenne entre ces trois sources masquerait leurs différences.

Sur G392, l’ancien point de Saint-Martin se situait à l’ordonnée 1 018 du plan redressé. L’ajustement de la courbe situe son centre vers 997. Ce déplacement longitudinal change peu la distance nord–sud. Le lecteur distingue la position de chaque axe de la distance entre les deux. Une concordance sur cette distance ne garantit pas celle des deux positions.

**Pour trancher**, relever sur un même document coté ou un même levé les parements intérieurs des deux absides et au moins deux piles identifiables. Documenter la hauteur de section. Vérifier ensuite la position de chaque abside et l’entraxe dans un repère indépendant. Le calage sur les piles du modèle est un essai de sensibilité.

## Refaire les mesures

Les références et la variante viennent du [dépôt à la révision 67fee9c](https://github.com/bdubois-builds/mont-saint-michel-3d/tree/67fee9cdd9e681b5ad2f6bb29f08e382fae8539e/Films/Archives/Interieurs). Les extraits sans perte proviennent des trois JPEG indiqués dans [Documents/Sources.csv](Documents/Sources.csv). Les droits et attributions figurent dans [DROITS.md](DROITS.md). Les images sont recadrées, G392 est tournée de 90° dans le sens horaire. Les annotations sont séparées des scans.

Les CSV Blender et les extraits sont inclus. Depuis ce dossier, utiliser Python 3.11 ou ultérieur avec NumPy, SciPy, Pillow, ezdxf, ReportLab et PyMuPDF. Les polices Noto Sans, Noto Serif et DejaVu Sans sont lues dans les dossiers système Linux. Les variables NOTO et DEJAVU peuvent désigner leurs répertoires. Le contrôle facultatif du lecteur nécessite Playwright et Chromium. CHROMIUM permet de préciser le chemin de l’exécutable.

~~~sh
sha256sum -c SHA256SUMS
python3 Atelier/mesurer.py
python3 Atelier/comparer.py
python3 Atelier/carnet.py
python3 Atelier/verifier.py --web
~~~

Pour recréer les extraits, replacer à côté du présent dossier le dossier Transept de la révision indiquée avec Etude.json, Sources.csv et les trois JPEG dans Documents. Exécuter ensuite `python3 Atelier/extraits.py` avant la mesure.

Pour régénérer Cordes.csv et Piles.csv, [restaurer la variante et ses bibliothèques](https://github.com/bdubois-builds/mont-saint-michel-3d/blob/67fee9cdd9e681b5ad2f6bb29f08e382fae8539e/Films/Archives/Interieurs/Voutes-Transept/LIRE-MOI.md). Exécuter `blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python Atelier/sonder.py` sous Blender 4.5 LTS. Par défaut, le dossier Voutes-Transept est voisin du présent dossier. La variable VOUTES accepte son chemin absolu. Le script ouvre le modèle en lecture seule. Le SHA-256 du fichier principal et ceux des neuf bibliothèques sont contrôlés.

### Géométrie et repères

1. La scène 00 de Mont-Saint-Michel-Voutes.blend fournit les maillages évalués. Les axes de la croisée définissent E vers l’est, N vers le nord et Z vertical. Dans les tableaux de comparaison et le DXF, S vaut −N. Les coordonnées sont locales.
2. Les 156 cordes de Cordes.csv proviennent de deux rayons opposés par station. La tranche centrale passe à Z = 74,57254 m aux Trente-Cierges et 73,95 m à Saint-Martin. Les tranches voisines sont distantes de 25 cm. Aux Trente-Cierges, E = 5,10 et 5,15 m sortent du parement sélectionné. Seules les 75 paires complètes de 5,20 à 6,40 m entrent dans la médiane. La comparaison à E = 5,85 m dans les tranches centrales reproduit la mesure antérieure de 28,22451 m.
3. Une coupe des fûts à Z = 73,50, 74,00 et 74,50 m fournit 24 centres par les milieux des rectangles englobants. La médiane des trois lectures fixe chaque centre témoin. Les huit piles sont numérotées depuis le nord vers le sud en suivant le rond-point. Les six courbes des absides restent exclues du calage.
4. Le programme recherche les transitions de luminance le long de rayons, puis ajuste un cercle par moindres carrés robustes. Les deux ailes sont échantillonnées de 9° à 68° et de 112° à 171°. Des secteurs voisins testent l’effet du masque central. Traces.csv conserve les 660 points retenus dans les coordonnées du scan redressé. Intrados.csv donne les centres et les résidus du dessin.
5. La méthode Atlas conserve l’échelle antérieure et l’horizontale des scans redressés. Le lecteur rattache les axes à la paire de piles sommitale de l’étude antérieure. D148 dépend de la maquette pour cette échelle. Le second calcul utilise une similitude directe sur les huit centres. Pour un vecteur ligne, (S, −E) = (u, v) × Q + T. Mesures.json conserve la précision des matrices. Similitudes.csv indique aussi les échelles déduites de deux paires prises séparément. Retraits.csv répète le calcul en omettant chaque pile à tour de rôle.
6. Les graduations de C16 et G392 sont pointées en pixels entiers. Sur les deux extraits de règles, ajouter respectivement 620 et 345 à l’abscisse pour retrouver celle du scan redressé. La variation d’un pixel à chaque extrémité est un essai de lecture. Les fourchettes de l’étude ne constituent pas des intervalles de confiance.
