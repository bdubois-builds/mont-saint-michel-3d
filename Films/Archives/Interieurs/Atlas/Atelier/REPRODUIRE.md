# Reproduire l’atlas

## Vérifier l’édition reçue

Depuis le dossier Atlas décompressé, utiliser `sha256sum -c SHA256SUMS` ou un outil équivalent. Les 13 DXF et le lecteur sont autonomes. Les contrôles utilisent Python 3.12, Node.js et les dépendances ci-dessous. Le test du lecteur simule les commandes et le canevas, sans requête réseau.

```sh
python3 -m pip install numpy==2.3.5 Pillow==13.0.0 reportlab==4.4.9 ezdxf==1.4.5 PyMuPDF==1.26.6 openpyxl==3.1.5
python3 Atelier/verification.py
```

Le contrôle compare les sommets des DXF et des polylignes JSON, les matrices et les décalages tabulés, les dimensions du PDF, la structure du tableur et les grilles de sondage. Il vérifie aussi les empreintes des originaux quand Archives est disponible. Ces contrôles décrivent cette révision précise. Réexaminer les seuils et les annotations si le modèle évolue.

## Régénérer depuis les sources

1. Travailler sur une copie. Utiliser le dépôt **bdubois-builds/mont-saint-michel-3d** à la révision `408b6902f1eb3055cf5effa7c22b8c007f9fffad` ou une copie qui contient cet objet Git. Avec un clone partiel, les planches manquantes seront relues au même identifiant sur GitHub.
2. Reconstituer le master et ses bibliothèques en suivant le [guide de restauration](https://github.com/bdubois-builds/mont-saint-michel-3d/blob/408b6902f1eb3055cf5effa7c22b8c007f9fffad/Films/Archives/Interieurs/Restitutions.md). L’empreinte SHA-256 du fichier Mont-Saint-Michel-Cloitre.blend est `6829de1a55f5de01bd595fc632f2ed39a6a0afd9291be59fb6e32e275b8561dc`. La visite autonome de la scène 27 ne contient pas toutes les géométries requises.
3. Employer un environnement Python 3.11 séparé pour le module Blender. Installer les polices Noto Sans Regular et Bold, Noto Serif Regular et Italic. La variable NOTO peut préciser le dossier de ces fichiers TTF.
4. Depuis Atlas, définir REPO et MASTER puis lancer les commandes suivantes.

```sh
REPO=/chemin/vers/mont-saint-michel-3d
MASTER=/chemin/vers/Cloitre/Mont-Saint-Michel-Cloitre.blend
python3.11 -m venv .blender
BP=.blender/bin/python
"$BP" -m pip install bpy==4.5.17 numpy==1.26.4 shapely==2.1.2
python3 Atelier/sources.py "$REPO"
"$BP" Atelier/repere.py "$MASTER"
"$BP" Atelier/coupes.py "$MASTER"
"$BP" Atelier/sondes.py "$MASTER"
"$BP" Atelier/descente.py "$MASTER"
python3 Atelier/registre.py
python3 Atelier/dessins.py
python3 Atelier/classeur.py
python3 Atelier/lecteur.py
python3 Atelier/atlas.py
python3 -u Atelier/verification.py > Controle.txt
```

Les originaux regroupés dans Archives sont des copies de travail des fichiers de Traverse. Conserver les sources référencées par Provenance.csv et leurs conditions de réutilisation. Le lecteur et le PDF incorporent des versions réduites des fonds. Leurs fichiers binaires peuvent changer à chaque export, notamment avec la date d’enregistrement.

## Choix de mesure

- **Géométrie.** Le repère HT provient de la scène 27. Les mailles non masquées au rendu sont lues dans la scène 00 avant les modificateurs. Les matrices de base et les parentages donnent la pose fixe. La méthode ne rejoue ni les animations ni les contraintes. Les segments sont fusionnés et simplifiés à 4 mm. Les traits de 6 mm ou moins sont omis. Le filtrage des collections et des noms dans coupes.py sert au dessin.
- **Plans.** Les points de la maquette proviennent de lectures des files, des emprises et des parements. Les axes ne sont pas tous des centres d’objets. Les coordonnées de mesures.py permettent de reprendre chaque choix. Dans Matrices.json, multiplier la ligne [u, v, 1] par vers_HT. Le coin supérieur gauche est l’origine des pixels. Tourner d’abord G388 et G392 d’un quart de tour horaire. Les échelles des plans D sont estimées à partir des appuis. Celles de C et G viennent des barres graphiques. Stabilite.csv montre ce que devient chaque distance en retirant successivement un appui. Cette amplitude ne constitue pas un intervalle de confiance.
- **Coupes.** Les paramètres de registre.py indiquent les repères, le sens de lecture et les ordonnées des sols. L’étage intermédiaire sert d’ancrage. Niveaux.csv compare des intervalles entre sols. Les positions exactes des traits de coupe historiques peuvent différer des stations Blender.
- **Sondages.** Trois grilles 9 × 9, espacées de 4 pixels sur C16 soit environ 34 cm, de +7,80 à −0,96 m HT. Un impact signale la première surface, quelle que soit sa fonction. Un vide représente l’absence de surface sur le segment testé, sans valider tout le volume de la pièce.
- **Descente.** La direction est perpendiculaire à l’arête du premier palier du maillage. Cinq lignes à −35, −17,5, 0, +17,5 et +35 cm de l’axe sont sondées tous les 2,5 cm. Le sol attendu suit les marches et les sols nominaux. Depuis 1 m au-dessus, deux rayons cherchent un appui et un obstacle haut. Une case vide en haut indique l’absence de retour dans les 3 m supérieurs. Les hauteurs mesurées sont comparées à un gabarit de 1,95 m, avec 5 cm de tolérance sur le sol. Le volume « Atmosphère de l’abbatiale » est ignoré. Cette série ne teste ni un volume continu ni les virages de la caméra.
