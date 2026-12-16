# L’Aquilon et le promenoir des moines

## Ouvrir la visite dans Blender 4.5 LTS

**Aquilon-et-Promenoir.blend** est autonome. Il contient les deux salles, les niveaux de l’escalier, le seuil occidental et une courte amorce de galerie. Les matériaux de l’Aquilon sont procéduraux. Ouvrir la scène **18 • Aquilon • Vues** pour les treize caméras fixes, ou **18 • Aquilon • Traversée 32 s** pour le mouvement complet. La vue caméra se bascule avec la touche 0 du pavé numérique. Lancer la lecture à l’image 1. Utiliser le rendu Cycles pour juger de l’éclairage et du verre.

**Mont-Saint-Michel-Aquilon.blend** est le master de visite. Ses 24 scènes reprennent le Mont et les studios précédents. Le fichier utilise deux bibliothèques relatives. Conserver cette arborescence après décompression. Le grand fichier de l’étape 17 est déjà dans l’espace de travail et se distribue séparément.

```text
Mont-Saint-Michel-Notre-Dame.blend
Aquilon/
    Aquilon-et-Promenoir.blend
    Mont-Saint-Michel-Aquilon.blend
```

Les scènes 00 à 03 partagent la nouvelle géométrie et les passages ouverts. Les studios 10 à 17 restent disponibles avec leurs réglages d’origine. Pour une visite éclairée, choisir l’une des trois scènes animées dans le sélecteur de scènes.

| Scène | Mouvement | Durée à 24 images/s |
| --- | --- | --- |
| 18 | Du promenoir, descente de trois volées, traversée de la nef sud, neuf hauteurs vers le seuil bas et amorce de la galerie 7 | 32 s |
| 19 | Du Cellier vers les deux nefs de l’Aumônerie, seuil dégagé | 9 s |
| 20 | De la chapelle Saint-Étienne à la Roue, sept marches et passage sous l’arc biais | 10 s |

Chaque mouvement est continu dans son secteur. Les trois secteurs ne sont pas encore reliés entre eux. Ces scènes contiennent les animations de caméra à 2 560 × 1 440. Les JPEG sont des rendus de travail à résolution réduite. Aucun film définitif n’a été encodé. Avant tout calcul long, choisir un nouveau dossier de sortie sur un volume disposant de suffisamment d’espace.

## Architecture et sources

Le projet évoque la salle dans son état visible sur les photos récentes. Les planches XV et XVIII de Paul Gout donnent deux états du niveau de l’Aquilon. La planche XVI renseigne le promenoir à l’étage. La figure 292 concerne l’autre Aumônerie, dans la Merveille. Elle sert au rapprochement avec la scène 19. La figure 433 montre l’escalier du XVIIᵉ siècle. La coupe de Corroyer, figure 31, éclaire la superposition des salles.

Le niveau du promenoir a été conservé. Le dénivelé de 6,36 m, les trois groupes de 14, 9 et 13 hauteurs en descendant, la taille des pierres, le modelé des chapiteaux et l’éclairage sont des choix de restitution. Les deux arcades du nord restent obturées. Le jour vers Notre-Dame-sous-Terre n’est pas franchissable. Le tronçon occidental de galerie et sa descente de 1,53 m sont une hypothèse de raccord, fermée aux deux extrémités. Ces valeurs décrivent la maquette et ne constituent pas un relevé de l’édifice.

## Retrouver les contrôles et poursuivre les raccords

- **Apercu.jpg** réunit les treize cadrages. **Rendus** contient ces vues et seize photogrammes des animations. **Carnet-Aquilon.pdf** rapproche le modèle, les photographies et les dessins anciens.
- **Plan-et-coupes.pdf** montre la projection du parcours en plan et en coupe sur les maillages avant biseaux. Les cotes et l’échelle sont celles de la maquette.
- **Inventaire-3D.xlsx** et **Passages.json** répertorient 19 liaisons ou jonctions à examiner. L’état de chaque ligne permet de séparer les passages ouverts, les restitutions et les liaisons restant à étudier. Les coordonnées des seuils renseignés s’expriment en mètres dans le repère Blender indiqué. Pour les convertir en coordonnées du Mont, appliquer la matrice monde du repère à chaque point local.
- **Controle-salle.txt** porte sur les surfaces évaluées dans le module autonome. **Controle-master.txt** porte sur les triangles des maillages de la scène générale. Des rayons lancés sur trois lignes vérifient l’appui au sol et la hauteur libre. D’autres sondes contrôlent les obstacles latéraux et la progression. Ces tests concernent les parcours échantillonnés. Ils ne garantissent pas la circulation dans les autres parties de l’abbaye.
- **References.csv** identifie 57 documents et leurs usages, dont 33 notices POP Mémoire. Les liens renvoient aux notices ou aux archives. Les fichiers de référence restent dans le fonds documentaire du projet. Le carnet cite séparément les illustrations reproduites.
- La prochaine liaison à documenter est l’escalier nord-sud sous la terrasse ouest. Repérer les deux paliers entre Saint-Étienne et le promenoir, comparer la coupe aux altitudes des sols du master, puis ouvrir et tester le parcours. Poursuivre par les Chevaliers et le Cellier. Les vides entre ces repères ne sont pas extrapolés.

## Reconstituer et contrôler

Les scripts sont dans **Atelier**. L’ouverture des scènes existantes ne demande aucun script. Les commandes ci-dessous s’exécutent depuis le dossier Aquilon avec Python 3.11, bpy 4.5.17, Shapely 2.1 et NumPy. Les sorties portent un nouveau nom. Pour l’assemblage, le programme vérifie l’empreinte du master de l’étape 17.

```sh
python3 Atelier/controle.py Aquilon-et-Promenoir.blend
python3 Atelier/verifier_master.py Mont-Saint-Michel-Aquilon.blend
python3 Atelier/assembler.py --autonome --sortie Mont-complet.blend
python3 Atelier/verifier_master.py Mont-complet.blend
```

Le fichier **Controle-autonome.txt** documente la réouverture réussie de la variante autonome du Mont. L’essai de 839 Mo a été réalisé sur stockage temporaire. Pour le reproduire, choisir une destination offrant la place d’une nouvelle copie du grand fichier. Sans l’option `--autonome`, le programme assemble une copie légère liée. Pour reconstruire la salle à partir du promenoir d’origine, utiliser les commandes suivantes.

```sh
python3 Atelier/construire.py Salle-test.blend ../Promenoir/Promenoir-des-moines.blend
python3 Atelier/controle.py Salle-test.blend
python3 Atelier/rendus.py Salle-test.blend Epreuves 976 10 1 3 13
```

Pour sortir à nouveau les photogrammes dans **Rendus**, exécuter `python3 Atelier/images_parcours.py Mont-Saint-Michel-Aquilon.blend 18 19 20`. Pour mettre à jour les planches, travailler sur une copie du dossier. Les scripts de mise en page utilisent ReportLab, les polices Noto Sans et Noto Serif, Pillow et PyMuPDF.

```sh
python3 Atelier/coupes.py /tmp/coupes.json
python3 Atelier/plan.py /tmp/coupes.json
python3 Atelier/planche.py
python3 Atelier/carnet.py /chemin/vers/les/references
python3 Atelier/inventaire.py
```

Le carnet attend les originaux P17.jpg, D25.jpg et C31.jpg ou leur arborescence décrite dans **References.csv**. Le script d’inventaire utilise openpyxl et le classeur de l’étape précédente dans **../Notre-Dame-sous-Terre/Inventaire-3D.xlsx**. Les crédits et droits du projet sont rappelés dans **Credits-modele.md**, **Licences-modele.md** et **GPL-3.0.txt**. Les droits des documents historiques et des photographies sont précisés à part dans le catalogue.
