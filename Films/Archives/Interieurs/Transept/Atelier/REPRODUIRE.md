# Reproduire l'étude

Exécuter les commandes depuis une copie du dossier Transept. Les scripts régénèrent les fichiers de la copie. La consultation de l'étude ne demande aucun script. Pour contrôler les octets reçus avant toute reconstruction, exécuter `sha256sum -c SHA256SUMS`.

## Entrées

- Le fichier Mont-Saint-Michel-Nord.blend de Niveaux-Nord et les neuf bibliothèques liées. Le programme restaurer_visite.py du dossier Niveaux-Nord permet d’installer cet ensemble. Conserver l’arborescence des bibliothèques. La variable MASTER_TRANSEPT permet d’indiquer le chemin absolu du master. Son SHA-256 attendu est `80b13838f0ae7ccdb8c88c6e4c840d8ab83393f0ba32b0787e7007f2abc998d8`.
- Les feuilles du dossier Documents, Sources.csv et Matrices-Atlas.json proviennent des éditions antérieures ou du dépôt à la révision `3c507bebe149a87ebbd07fc6e36aaa7b63b90737`. Les références POP sont consultables par les adresses du registre. Sans argument, sources.py vérifie les dix fichiers locaux. La compilation optionnelle du registre utilise les deux répertoires d’amont Atlas et Niveaux-Nord, ainsi que etude/sources.txt avec les deux chemins Git C18 et C19 et etude/records.csv avec le registre POP.
- Deux environnements ont été utilisés. La variable de shell BPY désigne l’exécutable Python 3.11 avec bpy 4.5.17 LTS, NumPy 1.26.4, Shapely 2.1.2 et Pillow 13. Python 3.12 utilise NumPy 2.3.5, Pillow 13, ezdxf 1.4.5, ReportLab 4.4.9 et PyMuPDF 1.26.6. Les répertoires NOTO et DEJAVU indiquent les dossiers des polices Noto Sans, Noto Serif et DejaVu Sans. Le contrôle HTML facultatif emploie Playwright et Chromium.

```sh
export PYTHONDONTWRITEBYTECODE=1
python3 Atelier/sources.py
"$BPY" Atelier/prelever.py
"$BPY" Atelier/coupes.py
"$BPY" Atelier/sondes.py
python3 Atelier/calage.py
"$BPY" Atelier/portes.py
python3 Atelier/plans.py
"$BPY" Atelier/ecorche.py
"$BPY" Atelier/controle.py
python3 Atelier/carnet.py
python3 Atelier/lecteur.py
python3 Atelier/test_web.py
```

Les intermédiaires HT.npz, HT.json et noms.json sont recréés dans calculs. La version pour GitHub Pages est calculs/transept.html. La version de livraison locale utilise les mêmes données avec des chemins relatifs. Les octets d’un rendu, d’un DXF ou d’un fichier Blender peuvent changer à la reconstruction. Les contrôles portent sur les mesures et la cohérence des données.

## Méthode et limites

1. Ouvrir la scène 00 sans exécution des scripts intégrés. Composer les matrices fixes des maillages de base depuis leurs parents. Les variantes animées, le brouillard, le mobilier et les détails écartés par les filtres de section ne sont pas un relevé du bâti. Intersecter les triangles dans le repère de la croisée. Les segments de dessin sont arrondis à 0,1 mm et simplifiés avec une tolérance de 4 mm. Le calcul des sondes utilise les triangles avant simplification.
2. Dans le repère des Hôtes, la croisée est à (11,458 m, −27,917 m). L’axe de l’église fait 9,282° avec X. Les plans horizontaux sont à Z = 73,042 m et 82,142 m. La coupe Axe passe à E = 0. Les parallèles Est, Ouest et Baies passent à +2,55 m, −2,65 m et −0,55 m. Les coupes TC et SM sont à N = +12,726 m et −12,303 m. Le dallage est celui de la croisée, 53 cm au-dessus de la nef.
3. Les pointés manuels utilisent les dimensions originales. G392 et G341 se lisent après un quart de tour horaire, B1 après un quart de tour antihoraire. Les matrices publiées des plans s'appliquent directement aux fichiers JPEG natifs, sur des vecteurs colonnes (u, v, 1). Le calage local réemploie les cinq paires CO1/CO2 ou GP1/GP2 de l’Atlas et les échelles du même dossier. Le milieu des deux appuis donne l’origine commune de calage et leur ligne est supposée transversale. L’autre calage reprend les matrices de l’Atlas sans changement. B1 est un contrôle relatif. Les quatre piles déterminent son orientation et sa portée Nord-Sud moyenne est ramenée à 10 m. Ne pas confondre B1 avec le plan de souterrains du même identifiant Gallica.
4. Les axes des deux absides sont comparés en projection sur S. On utilise les milieux des vides au droit de la corde E = +5,85 m, contrôlés de +5,55 à +6,15 m dans Cordes.csv. Sur les originaux, on pointe le milieu du tracé des absides à leur naissance. La différence d'abscisse prime sur l'écart d'ordonnée. La hauteur de section et les baies peuvent influer sur le contour. La variation entre les treize cordes ne mesure pas la précision historique.
5. Pour T478, la ligne de départ est le sol de l’église et l’échelle vaut 323 pixels pour 30 m. Profils.csv donne les fenêtres où l’on retient le plus fort éclaircissement entre deux rangées. Le contraste peut aussi réagir à un joint. Le contrôle visuel vise le bord inférieur du trait. Les deux lectures dans G341 sont prises sur les verticales propres à chaque bras. La pente de la reproduction empêche de comparer les seules ordonnées basses. Les chiffres manuscrits peu nets ne sont pas transcrits.
6. Sondages.csv couvre deux rectangles avec deux pas et six témoins. La sonde du sol sud inclut le lit de sable sous les joints des pavés. L’intrados est la première rencontre depuis Z = 72,10 m. Un arc, un piédroit ou un badigeon peut être rencontré avant le berceau. Le sommet est la première rencontre depuis 80,20 m vers le bas. Les extrema sont limités aux rectangles étudiés. La pénétration est testée avec la hauteur nominale de chaque crypte fixée par la lecture graphique. Un intervalle négatif signale le franchissement de la sous-face modélisée, indépendamment d’une éventuelle couche historique de maçonnerie.
7. Pour les portes, mesurer les deux bords du vide à Z = 71,85 m et 73,04 m respectivement. Déplacer la même largeur de la différence transversale entre l'axe dessiné et l'axe du modèle sans déplacer la référence de départ. Raccords.csv donne l’intersection ou l’écart des deux intervalles. Les portes ne sont ni élargies ni pivotées. Une reprise des murs et un nouveau passage demanderaient un contrôle volumétrique des parcours.
8. Les quatre états de caméra sont enregistrés dans l'écorché en coordonnées (E, N, Z). Les mailles sont découpées à l’est du plan E = 0 pour la présentation. Les chants et la zone rouge sont des surfaces de dessin. Utiliser les mesures du master pour toute nouvelle étude de géométrie.
