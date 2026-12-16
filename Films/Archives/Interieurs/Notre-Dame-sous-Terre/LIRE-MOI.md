# Notre-Dame-sous-Terre · Le Mont-Saint-Michel

## Ouvrir la salle

Le fichier **Notre-Dame-sous-Terre.blend** contient les deux scènes de l’église, leurs textures et leurs caméras. Il s’ouvre dans Blender 4.5 LTS, sans bibliothèque à reconnecter. La caméra **ND 02 • Les deux chœurs** montre le panneau peint à gauche et l’autel du rocher à droite. Les vues 01 et 05 parcourent chaque nef dans sa longueur. La vue 08 regarde vers le passage occidental.

Le master autonome **Mont-Saint-Michel-Notre-Dame.blend** est distribué séparément. Il s’ouvre sur la scène générale. Dans le sélecteur de scènes, choisir **17 • Notre-Dame-sous-Terre • Vues** ou **17 • Notre-Dame-sous-Terre • 15 s** pour voir le nouvel intérieur éclairé. Le décor de l’église est partagé avec les scènes 00 à 03. Les 34 sources du studio en restent exclues. Le fichier de départ Mont-Saint-Michel-Cellier.blend est inchangé.

## Lire les documents

- **Apercu.jpg** rassemble les douze angles fixes. Les images Cycles sont dans **Rendus**.
- **Carnet-Notre-Dame.pdf** rapproche cinq photographies de leurs vues Blender, donne les écarts visibles et montre les six images de contrôle du parcours. Les crédits renvoient aux notices.
- **Plan-et-coupes.pdf** présente un plan et trois sections A3 extraits des triangles du modèle avant biseaux. Les chiffres concernent la restitution.
- **Inventaire-3D.xlsx** distingue les 16 étapes du parcours et les espaces hors circuit. Notre-Dame-sous-Terre figure au deuxième onglet, ligne 8. Le dernier onglet rassemble ses sources.
- **References.csv** décrit 23 photographies, 4 dessins et 11 clichés POP, dont plusieurs documents renseignent des éléments hors périmètre. Les empreintes SHA-256 correspondent aux fichiers consultés dans la branche de références.
- **Controle-eglise.txt** et **Controle-master.txt** donnent les résultats des tests après réouverture. Les sondes de cadrage échantillonnent la visibilité des surfaces. Elles ne remplacent pas un contrôle visuel intégral.

## Intentions et limites

La maquette évoque l’état restauré visible aujourd’hui. Les dessins d’Édouard Corroyer et de Paul Gout et les clichés anciens du fonds Mas aident à interpréter l’implantation et les transformations. Le plan des états de construction de 2025 guide les largeurs et les décalages. Les photographies récentes servent à distinguer les deux autels, à régler la lumière et à dessiner les surfaces.

Le niveau du pavement dans le master, les hauteurs, les épaisseurs et les détails de taille sont des estimations. Les asymétries du gros œuvre ont été simplifiées aux jonctions des berceaux. Le décor privilégie la vision depuis les nefs. Il ne reproduit ni la distribution extérieure des maçonneries, ni l’escalier de liaison, ni les tribunes comme pièces à visiter. Les fragments peints présentés à part et l’inscription du sol sont hors périmètre. La géométrie est conçue pour le rendu et n’est pas un solide pour fabrication.

Les schistes modélisés au sud et la granodiorite évoquent l’aspect des pierres. Leur composition n’a pas été analysée. L’éclairage est une proposition pour le film. Les quatre jours et la baie occidentale emploient un verre dépoli transmissif sans émission. Leur teinte, la profondeur des puits de lumière et les lampes de soutien sont interprétées.

## Parcours de 15 secondes

| Images à 24 i/s | Durée | Mouvement |
| --- | --- | --- |
| 1 à 144 | 6 s | Progression depuis les bancs de la nef sud |
| 145 à 240 | 4 s | Travelling parallèle au chevet, du panneau peint au rocher |
| 241 à 360 | 5 s | Approche de la pierre et de la table sud |

La caméra du deuxième plan se décale de 4,75 m. La pile passe au centre de l’image. La peinture et la roche sont centrées au départ et à l’arrivée. Le dégagement minimal mesuré sur les positions entières de la séquence est de 0,548 m. Le mouvement est enregistré dans Blender. Six photogrammes ont été rendus pour contrôle, aux images 72, 150, 192, 232, 300 et 360. Il reste à calculer la séquence complète et à contrôler sa stabilité temporelle avant montage.

## Calcul et vérification

Les scènes sont configurées pour Cycles avec AgX, PNG RVB 16 bits, débruitage OpenImageDenoise et un maximum de 192 échantillons. Les vues fixes sont réglées sur 2 400 × 1 500 et le parcours sur 2 560 × 1 072. Les JPEG fournis sont des aperçus, à 1 344 × 840 pour la vue 02, 960 × 600 pour les onze autres et 800 × 335 pour les photogrammes. Prévoir un autre volume disposant de suffisamment d’espace avant de lancer le calcul des 360 images.

Les scripts de l’atelier s’exécutent en Python 3.11 avec le module bpy 4.5.17 et Shapely 2.1.2. Pour les documents, utiliser ReportLab, Pillow, openpyxl, les polices Noto Sans et Noto Serif et pdftoppm. Aucune de ces dépendances Python n’est nécessaire pour ouvrir les fichiers dans Blender.

En se plaçant dans le dossier de la salle, les commandes suivantes vérifient les deux fichiers et reconstruisent les dessins. Le nom du master est à adapter si nécessaire.

```sh
python Atelier/verifier.py
python Atelier/verifier_master.py ../Mont-Saint-Michel-Notre-Dame.blend
python Atelier/coupes.py traits.json
python Atelier/plan.py traits.json
python Atelier/carnet.py
python Atelier/planche.py vues.pdf
pdftoppm -singlefile -scale-to 1800 -jpeg -jpegopt quality=94 vues.pdf Apercu
```

Pour reconstruire une copie, utiliser un nouveau chemin de sortie. La fusion vérifie la version d’entrée par son empreinte et refuse d’écraser un fichier existant.

```sh
python Atelier/construire.py Eglise-copie.blend
python Atelier/fusionner.py --base ../Mont-Saint-Michel-Cellier.blend --salle Eglise-copie.blend --sortie ../Mont-copie.blend
python Atelier/rendus.py Eglise-copie.blend Essais 1344 20 2
python Atelier/rendus.py Eglise-copie.blend Essais 960 11 1 3 4 5 6 7 8 9 10 11 12
```

Le script **mouvements.py** reçoit le chemin du master et remplace les six JPEG de contrôle dans Rendus. Le script **inventaire.py** reçoit l’inventaire du Cellier puis le nouveau master en arguments. Le classeur d’origine du Cellier reste dans le dossier de la livraison précédente.

## Provenance et licences

Base du projet [Mont-Saint-Michel 3D, bdubois-builds](https://github.com/bdubois-builds/mont-saint-michel-3d/tree/2d266081a534b35d1191f439559275062341df84). Fonds [references/par-zone](https://github.com/bdubois-builds/mont-saint-michel-3d/tree/a919ed59b50e3a87ca2fe5c782f5f1978692e6ce). Le master autonome du Cellier sert de point de départ pour les développements locaux après cette base. Voir Credits-modele.md et Licences-modele.md pour les conditions du projet.

Les fichiers fournis dans Source correspondent aux références suivantes. Noms, liens, licences et empreintes sont détaillés dans References.csv.

- P01, P12, P13, P18, AlSepPhoenix, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). L’image [Gauche Chœur](https://commons.wikimedia.org/wiki/File%3AMont_Saint-Michel_-_Abbaye_-_ND_Sous_Terre_-_Gauche_Ch%C5%93ur.jpg) est intégrée au fichier Blender. Des coordonnées UV isolent le panneau peint, sur lequel s’appliquent le matériau et l’éclairage de la scène.
- P02, GoginkLobabi, et D04, plan CEM 2025 publié par Wikipierremarc, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Ces documents sont reproduits entiers. 
- P23, Crochet.david, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
- D01 à D03, Édouard Corroyer et Paul Gout, domaine public, numérisations signalées dans le catalogue.
- Les notices de la base POP Mémoire, ministère de la Culture, renvoient à la série AP59P02286 à AP59P02296 d’Emmanuel-Louis Mas. Aucune de ces photographies n’est redistribuée dans le dossier.
