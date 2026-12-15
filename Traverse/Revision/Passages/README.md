# La Traversée · Pierre et passages

Cette révision reprend les maçonneries sous les pinacles au sud de l’abbatiale et la montée de la Grande Rue au Châtelet. La scène complète reste modifiable dans Blender 4.5 LTS.

- Ouvrir `Passages.html` dans un navigateur pour faire glisser la séparation entre les deux rendus. Les boutons **Photo** et **V18** affichent les documents utilisés. Le comparateur contient les images. Les liens de crédit renvoient aux originaux.
- Ouvrir `Passages.pdf` pour les planches, le plan du parcours et les limites du contrôle. Le carnet de 30 photographies se trouve dans `references/Carnet.pdf`.
- Ouvrir `Traverse-Passages.blend` dans Blender. La caméra animée est toujours active et la visite reste disponible avec le dossier `scripts`. Voir [le guide de visite](Guide.md). Les 17 caméras du groupe **Passages • caméras de contrôle** portent le préfixe **Relecture •**. Les cadrages de détail sont **D1-Oculus** et **D2-Porte**.
- La livraison complète contient les modèles, les épreuves, les photos et les données de visite. Le répertoire de révision Git conserve les programmes, notices et mesures qui les documentent. Les fichiers lourds et les photographies ne sont pas recopiés dans le correctif Git.

## Le granit de l’abbatiale

Le mur haut paraissait plus jaune que les piles devant lui. Les copies locales des matériaux du chevet conservent les cartes de couleur, de relief et de rugosité. Les variations de teinte ont été resserrées sur le granit des baies, des moulures et des appuis. Les lichens ocres restent plus présents sur les parties exposées. La modification conserve les deux chemins d’éclairage du matériau du chœur et les vitraux.

La pièce du pignon sud portant l’oculus et deux fenêtres appartenait au groupe récepteur du soleil intérieur. Sa limite dessinait une tache plus claire au milieu de la façade. Elle rejoint le groupe de l’enveloppe extérieure qui l’entoure. Une projection métrique commune oriente les lits de pierre sur les deux pièces. Les puissances et couleurs des sources, le monde, l’exposition de la caméra du film et l’étalonnage restent inchangés.

Sur le cadrage sud de 1 280 × 851 pixels, l’écart de jaune b* entre trois zones du mur haut et cinq piles passe de +8,36 à +0,21. La médiane des écarts absolus de clarté L* sur les trois raccords de l’oculus passe de 20,68 à 0,75. Les mesures sont prises sur les PNG sRGB du rendu, après affichage et débruitage. La comparaison des deux versions conserve l’optique, le soleil de la scène, l’exposition et le numéro d’image. La mesure repérée M1 moins P1 vaut −1,31 et −1,97 sur les deux photos de contrôle et environ +0,21 sur le nouveau rendu. L’ombre portée et la météo modifient fortement les rapports entre les autres zones. Les chiffres décrivent ces images et ne déterminent pas l’albédo physique du monument.

Les trois appuis E01, E02 et E03 ont été repris d’après les sections du relevé Drones-Center. Un total de 920 triangles résiduels du relevé ont été masqués sur les trois reprises. La souche de la Dentelle suit une section à cinq pans. Les éperons, crochets et gâbles correspondent à 455 volumes construits. L’écart radial dans `mesures/ecarts-culees.json` compare les impacts communs avant et après au relevé qui a servi au calage. Il ne mesure pas une précision absolue. Le calage photographique est local au chevet. La position apparente de l’oculus dans la photo conserve un décalage de perspective.

## La montée et ses passages

| Point de vue | Temps dans la V18 | Intervention |
|---|---:|---|
| 01 · Arrivée | 53,292 s | Dernier rang du soutènement, transition du talus, bardage de la maison 088 en 1 297 bardeaux. Trois anciens bacs traversaient les planches de près de 11 cm. |
| 02 · Ruelle | 54,167 s | Reprise de la pente du mur et du raccord de la voie stabilisée, avec une grille dans la chaussée. |
| 03 · Coude | 55,792 s | Ressaut du soutènement, muret bas, implantation au sol de neuf massifs d’hortensias. |
| 04 · Jardin | 57,000 s | Une couvertine jointée commune aux deux volées, reprise du giron dans le virage. |
| 05 · Palier | 57,458 s | Rives du mur de droite, grille à lames et portillon du jardin entre ses piles. |
| 06 · Châtelet | 59,042 s | Parapet de séparation des niveaux, lisses, marches du haut, avant-porte et arrière-voussure. |

Le film d’archive et la scène de travail ont des trajectoires et des cadences distinctes. Les six arrêts correspondent aux captures reçues. Les fenêtres proches du premier plan et la position de certaines marches restent sensibles à la reconstruction du champ. Les deux images de chaque paire proviennent des scènes Pinacles et Passages. Les six photogrammes de la V18 sont accessibles séparément. Le montage et la bande-son ne sont pas modifiés.

### Maçonnerie et cheminement

Les anciens tronçons sont réservés par attributs de faces et modificateurs Geometry Nodes. Les pierres du nouveau parement sont organisées par lits horizontaux, avec joints décalés, arêtes émoussées et dalles ajustées à la pente. Les 105,23 m représentent les axes modélisés en projection horizontale, en incluant les retours et les deux rives. Le sol a été repris localement sur 9 604 pavés et 853 blocs de marche. La coupe du virage, les cotes de la grille de fonte et les échantillons de hauteur figurent dans `mesures/sols.json`.

Les baies de l’avant-porte, ses piédroits et le parapet s’appuient sur les fenêtres de mesure documentées dans `mesures/avantporte.json`. Les arêtes, joints et moulures sont interprétés. Le profil latéral permet d’emprunter la desserte du modèle. Pour garder le parcours ouvert, les vantaux du jardin sont repliés et la main courante reste latérale. Des photos montrent le portillon fermé ou une rampe au milieu.

Le contrôle relit les maillages évalués, après les modificateurs. Il couvre 6 600 positions sur 138,957 m du guide, 19 800 appuis et 121 849 points de la grille du bourg. Les maillages testés et les limites figurent dans [la méthode de contrôle](atelier/passage.md) et les JSON de circulation. Aucun obstacle dû aux nouveaux objets n’a été détecté dans ce périmètre. Le test ne certifie ni le monument réel ni l’ensemble de la circulation hors de ce parcours.

## Provenance

Le point de départ est `Traverse-Pinacles.blend`, SHA-256 `842d954af376effe5952b8d048f12c3d3812448cf6172eaca9cbbea62d5fc659`. Le code parent est la révision locale `5666828`. Les pointes des branches et demandes d’intégration consultées sont dans `mesures/branches.txt`. Le [film d’archive](references/V18/source-v18.md) est issu de la branche `film/archives-v18` du dépôt. Le manifeste `references/lectures-passage.csv` met chaque photo du parcours en relation avec une capture, un lieu, une observation et son crédit.

- [AlSepPhoenix, chevet de l’abbaye](https://commons.wikimedia.org/wiki/File:Mont_Saint-Michel_-_Abbaye_-_Chevet.jpg), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- [Zairon, chœur de l’abbatiale](https://commons.wikimedia.org/wiki/File:Le_Mont-Saint-Michel_Abbaye_de_Mont-Saint-Michel_Abbatiale_Chor_1.jpg), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
- [Drones-Center pour le Centre des monuments nationaux, 2022](https://sketchfab.com/3d-models/le-mont-saint-michel-1ee28153b0954635999a2c897c0fad59), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Sections et volumes adaptés au repère du projet. Voir les empreintes du GLB et de son recalage dans `mesures/empreintes-releve.txt`.
- [Crédits du modèle](Credits-modele.md), [licences](Licences-modele.md) et [crédits du film](references/V18/Credits-V18.md). Les images de référence conservent leurs licences propres. Les nouvelles géométries de la Traversée sont proposées sous CC BY 4.0.

### Complément reçu pendant la revue

Le second relevé Git a identifié la révision [9c10f13, pinacles du chevet](https://github.com/bdubois-builds/mont-saint-michel-3d/tree/9c10f135f342b193250aa4532757080eabd9d236/Traverse/References/par-zone/abbaye/exterieur/chevet-arcs-boutants/pinacles) sur la branche `references/par-zone`. Ses cinq images historiques sont conservées dans `references/chevet` avec les crédits individuels de `sources.csv`. Elles servent à lire la morphologie. Leurs teintes ne sont pas utilisées pour régler le granit. Le relevé de contrôle vient de l’IGN, LiDAR HD 0367-6847, Licence Ouverte 2.0. Les coordonnées locales soustraient 367 760 m à l’est et 6 846 810 m au nord aux coordonnées Lambert-93. Les hauteurs sont en NGF.

Le tableau `mesures/pointes-IGN.csv` rapproche les maxima du laser et les sommets réels des maillages dans le fichier livré. Pour chaque pointe, la position en plan du modèle est la moyenne des sommets dans ses 5 cm supérieurs. Correspondances par rang et par ordre angulaire, avec C01 = E03. Neuf pointes extérieures, neuf intérieures et la tourelle sont identifiées. Le candidat isolé B10? reste hors comparaison. L’écart médian en plan atteint 30 cm. Les maxima du modèle dépassent ceux du LiDAR de 19,1 cm en médiane et de 38,4 cm pour E03. Les hauteurs définies à partir du relevé drone sont conservées. L’échantillonnage du laser sur les fleurons et les différences de calage ne permettent pas d’attribuer ces écarts à la seule forme des pinacles.

## Reproduire la révision

Utiliser Python 3.11 avec `bpy==4.5.17` et NumPy pour les scripts Blender. Pillow, ReportLab, PyMuPDF, DejaVu Sans et Serif, Noto Sans et Serif servent aux planches. FFmpeg sert à l’extraction des photogrammes. Les commandes partent du dossier extrait, avec les variables `PINACLES`, `DEPOT` et `MODELES` désignant la scène de départ, le dépôt et le dossier contenant Drones-Center.glb et recalage_Drones.json. Exécuter l’assemblage dans une copie de travail avec `scripts` disponible et une destination libre. Le programme refuse d’écraser un modèle.

```sh
python atelier/assembler.py "$PINACLES" Traverse-Passages.blend
python atelier/verifier.py "$PINACLES" Traverse-Passages.blend
python atelier/controle_sols.py "$PINACLES" Traverse-Passages.blend > mesures/sols.json
python atelier/mesure_avantporte.py "$MODELES" scripts > mesures/avantporte.json
python atelier/verifier_culees.py "$PINACLES" Traverse-Passages.blend mesures/continuite-culees.json
python atelier/ecarts_culees.py "$PINACLES" Traverse-Passages.blend "$MODELES/Drones-Center.glb" mesures/recalage_Drones.json mesures/ecarts-culees.json
python atelier/laser.py Traverse-Passages.blend
python atelier/cadres.py "$PINACLES" avant
python atelier/cadres.py Traverse-Passages.blend apres
python atelier/extraits.py "$DEPOT" references/V18
python atelier/couleur.py references/Chevet.jpg references/abbatiale-exterieur-fleche_010.jpg avant/13-AlSepPhoenix.png apres/13-AlSepPhoenix.png --sortie mesures
python atelier/raccord.py avant/13-AlSepPhoenix.png apres/13-AlSepPhoenix.png --sortie mesures
python atelier/angles.py avant apres --sortie mesures
python atelier/comparer.py
python atelier/carnet.py --local references
python atelier/album.py
python atelier/livret.py
python atelier/planche.py
```

Pour rendre une vue seule, ajouter son identifiant à la commande `cadres.py` après le dossier de destination. Les rendus figent l’image 398, la végétation et les bannières, désactivent le flou de mouvement et conservent les mêmes réglages par paire. Cycles calcule sur CPU avec une limite de texture de 2 048 pixels pour les contrôles. Le modèle enregistré garde les textures incorporées dans leur résolution initiale. Les images de contrôle sont débruitées et les détails très fins peuvent perdre en netteté. La timeline de la scène conserve ses 1 721 images à 20 images par seconde.

Le dossier `mesures` contient le journal des objets, les réglages de chaque prise, les inventaires des ressources, les contrôles de circulation et les empreintes. Les fichiers avant et après sont distingués par leur SHA-256. La compression et l’ordre interne de Blender peuvent faire varier les octets lors d’un nouvel enregistrement. Les contrôles de géométrie et d’images sont donc relancés sur la scène enregistrée.
