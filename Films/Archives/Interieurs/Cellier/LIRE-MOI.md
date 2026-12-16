# Le Cellier de la Merveille

Le fichier **Cellier.blend** contient la salle et le contrechamp vers l’Aumônerie. Ouvrir avec Blender 4.5 LTS ou une version compatible. L’intégralité des matériaux est dans le fichier. Aucune installation Python ni connexion réseau n’est nécessaire pour le visiter.

Dans Blender, sélectionner la scène **Cellier** pour les douze cadrages fixes. La caméra 01 ouvre sur l’Aumônerie. Les caméras 09 et 10 montrent l’ébrasement et la résille de plomb. Sélectionner la caméra dans la collection **CL 10 • Cadres** puis utiliser Ctrl + 0 du pavé numérique pour rendre ce point de vue actif. F12 calcule une image avec Cycles.

La scène **Cellier • Parcours 15 s** contient trois mouvements de caméra à 24 images par seconde. La première prise avance dans la nef centrale de l’image 1 à l’image 144. La deuxième suit la fenêtre de 145 à 240. La dernière rejoint le seuil de l’Aumônerie de 241 à 360. La définition du parcours est de 2 560 × 1 072. Le film complet et le mixage ne sont pas compris dans cette livraison. Quatre photogrammes du parcours sont disponibles dans Rendus.

## Lire la restitution

- **Carnet-Cellier.pdf** rapproche les photographies des rendus et contient les liens vers les sources.
- **Plan-et-coupes.pdf** réunit le plan à 1,74 m, la coupe longitudinale et la section transversale des maillages avant biseaux. Les cotes décrivent la maquette.
- **Apercu.jpg** réunit les douze cadrages fixes. Les fichiers Rendus/Facade montrent une portion du master isolée sous un éclairage de contrôle.
- **Inventaire-3D.xlsx** recense les douze salles fermées du circuit étudié. Cinq sont parcourues dans la visite V21. Le master intègre sept autres salles. L’escalier nord-sud, plusieurs liaisons et les espaces hors circuit restent à traiter.
- **References.csv** identifie les 21 documents classés pour le Cellier, dont onze notices POP Mémoire. Certaines vues anciennes peuvent être des tirages proches. Les documents ministériels restent sur leurs sites d’origine.
- **Pistes-POP.csv** réunit 89 notices supplémentaires sélectionnées par leurs légendes pour de futures vérifications. Ce sont des pistes documentaires. Les anciennes attributions sont isolées et le projet AP76N00341 n’a fourni aucune cote. Les notices ne représentent pas 89 photographies recalées.

## Principes architecturaux

La description de Corroyer, page 155, détermine les trois nefs, les piles carrées, les cinq fenêtres en ogive et la position du degré. Sa figure 59 montre la superposition du Cellier et des Chevaliers. Le tracé suit le plan après restauration de Gout, figure 303, ajusté aux supports et aux contreforts du Mont existant. La figure 304 et les photographies renseignent les retombées, le portail et le seuil oriental.

La salle s’étend sur environ 25,74 × 11,77 m entre parements. Les vingt et une voûtes d’arêtes ont un intrados à 8,02 m au-dessus du niveau du sol à la clef. Le modèle est calé sur les colonnes des Chevaliers et sur le niveau de l’Aumônerie. L’entrée occidentale reste fermée et seules cinq marches du degré sont représentées. Le modèle réunit un sol inspiré de la vue de René-Jacques de 1952, les enduits clairs et trois suspensions modernes, en laissant la boutique de côté. La teinte fine, les hauteurs, la menuiserie et les losanges des vitres appellent une vérification métrique ou photographique complémentaire.

## Dans la maquette du Mont

Le **master autonome Mont-Saint-Michel-Cellier.blend** est fourni séparément. Il ouvre sur **00 • Le Mont • master**. Les scènes **16 • Cellier • Vues** et **16 • Cellier • 15 s** présentent la nouvelle salle. Les scènes 00 à 03 conservent la porte fermée pour préserver les prises précédentes. Les scènes 16 remplacent temporairement les vantaux par le revers ouvert de l’arc. Les autres surfaces du contrechamp sont partagées avec les scènes 15 de l’Aumônerie. Les 24 lampes du Cellier sont réservées aux scènes 16 dans le master.

Le fichier **Master-lie.blend** dans le dossier de travail est la variante légère du master. Il a besoin de la bibliothèque voisine Master-Mont/Mont-Saint-Michel-Master.blend. Conserver les dossiers Cellier et Master-Mont côte à côte. Pour récupérer la base depuis le dépôt GitHub si elle est absente, lancer cette commande depuis le répertoire contenant Cellier.

```sh
python3 Cellier/Atelier/telecharger.py --dossier Master-Mont
```

Le script contrôle le manifeste, chacun des blocs et l’empreinte finale. La base vérifiée a pour empreinte SHA-256 caf60ee384c77b035e218daa5956cf900497fd2d90d470c750ef041c49018ff3. Elle contient les quatre premiers modules complémentaires. Saint-Étienne, l’Aumônerie, le Cellier et les percements adaptés sont locaux dans la variante liée.

## Contrôles et scripts de travail

Les scripts de l’atelier emploient Python 3.11 avec bpy 4.5.17, NumPy 1.26 et Shapely 2.1.2. Le plan et les fiches utilisent ReportLab, les polices Noto Sans et Noto Serif, Pillow et openpyxl. Les scripts peuvent être relancés séparément dans une copie du dossier. Exemple depuis le répertoire contenant Cellier.

```sh
python3 Cellier/Atelier/verifier.py
python3 Cellier/Atelier/rendus.py Cellier/Cellier.blend Essai 944 12 1 6 9 10
python3 Cellier/Atelier/coupes.py sections.json
python3 Cellier/Atelier/plan.py sections.json
python3 Cellier/Atelier/verifier_master.py Cellier/Master-lie.blend
```

Les contrôles par rayons échantillonnent le décor, les appuis, le sol, les vitrages et le passage dans les deux états de la porte. Le contrôle des volumes vérifie les intersections possibles des maillages étrangers dans le corps de la salle. Le test de caméra vérifie les positions du parcours. Ces tests ne garantissent ni l’exactitude archéologique ni la qualité de chacune des 360 images finales.

Le script construire.py accepte en premier argument un chemin Blender de sortie et en second le fichier Aumonerie.blend de l’étape précédente. Le script fusionner.py accepte --base, --salle et --sortie. La base attendue est le master lié ou autonome de l’étape Aumônerie. Le fichier de sortie doit être nouveau. Le dossier Aumonerie de l’archive de travail contient la salle, le master lié et l’inventaire de l’étape précédente pour permettre la reconstruction. Il est facultatif pour ouvrir le Cellier seul ou le master complet. Pour éviter de remplacer des versions de travail, décompresser l’archive dans un nouveau dossier. La branche de référence consultée est references/par-zone, révision a919ed59b50e3a87ca2fe5c782f5f1978692e6ce.

Les conditions de réutilisation et crédits sont détaillés dans Credits-modele.md, Licences-modele.md et GPL-3.0.txt. Les photographies et plans cités conservent leurs crédits propres.
