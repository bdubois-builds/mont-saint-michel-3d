# L’Aumônerie du Mont-Saint-Michel

Cette restitution occupe le niveau inférieur de la Merveille, sous la salle des Hôtes. Le projet conserve les scènes existantes et ajoute deux scènes numérotées 15. Les cotes servent à la maquette et au tournage.

## Ouvrir la salle

**Aumonerie.blend** s’ouvre directement dans Blender 4.5 LTS. Les matériaux, les éclairages et les caméras sont internes. Aucun script n’est nécessaire à la lecture. Utiliser F12 pour le rendu de la vue active.

- **Aumônerie** ouvre la perspective vers le pignon est. Les douze caméras sont rangées dans **AU 10 • Cadres**. Pour changer de cadrage, sélectionner la caméra puis utiliser Ctrl et le 0 du pavé numérique.
- **Aumônerie • Parcours 15 s** enchaîne trois plans à 24 images par seconde. Le travelling longe les piles aux images 1 à 144. Le regard remonte vers le jour haut de 145 à 240. Le dernier mouvement revient vers le Cellier de 241 à 360. Les mouvements sont animés et les coupes sont attachées aux marqueurs de la scène.
- Les réglages de production sont de 2 400 × 1 500 pour les vues et de 2 560 × 1 072 pour le mouvement, à 192 échantillons maximum. La sortie PNG 16 bits se trouve sous **Rendus** après calcul. L’archive contient des images de contrôle Cycles et quatre photogrammes du parcours, sans film monté ni audio.
- **AU 09 • Éclairage** regroupe les apports intérieurs. Son sous-groupe **AU • Éclairage des tailloirs** permet d’éteindre les sources contemporaines sans changer le jour des baies. Le soleil de studio reste à part. L’éclairage évoque un jour rasant. Il ne reproduit aucune date solaire précise.

**Apercu.jpg** réunit les douze vues. Le **Carnet-Aumonerie.pdf** rapproche les images de Blender des photographies, avec des liens de source et de licence. Le document **Plan-et-coupes.pdf** montre des coupes des maillages avant biseaux. **Inventaire-3D.xlsx** indique la couverture des salles du circuit défini dans l’inventaire. Une feuille distincte recense d’autres espaces de l’abbaye hors du circuit.

## Ouvrir l’ensemble du Mont

**Master-lie.blend** contient la chapelle Saint-Étienne et l’Aumônerie. Les scènes 00 à 03 partagent les nouvelles géométries avec les deux scènes 15. Les éclairages d’appoint de l’Aumônerie sont limités aux scènes 15. La scène 00 s’ouvre sur le Mont. Pour entrer directement dans la salle, choisir **15 • Aumônerie • Vues** ou **15 • Aumônerie • 15 s** dans le sélecteur de scènes.

Le seul lien externe de ce master pointe vers le fichier du Mont avec Saint-Martin. Les deux dossiers doivent être voisins.

    Aumonerie/Master-lie.blend
    Master-Mont/Mont-Saint-Michel-Master.blend

Si la base est déjà présente, conserver la même arborescence. Sinon, depuis le dossier qui contient **Aumonerie**, une commande Python 3.9 ou plus récente permet de la récupérer depuis les archives du projet GitHub. Elle vérifie l’index, chaque bloc et le fichier final. Elle préserve une autre version déjà présente.

    python3 Aumonerie/Atelier/telecharger.py --dossier Master-Mont

### Fabriquer un master autonome

Le master complet pèse environ 811 Mo. Il est possible de le recréer hors ligne une fois la base récupérée. Le ZIP inclut la source **Aumonerie/Sources/Chapelle-Saint-Etienne.blend**. Le script sait aussi reprendre **Saint-Etienne/Chapelle-Saint-Etienne.blend** dans l’arborescence de travail d’origine. Lancer Blender 4.5 LTS depuis le dossier parent en utilisant le chemin de l’exécutable local.

    blender --background --factory-startup --python-exit-code 1 --python Aumonerie/Atelier/fusionner.py

Le résultat est écrit dans **Aumonerie/Mont-Saint-Michel-avec-Aumonerie.blend**. Les trois sources restent intactes. Pour choisir un autre nom, ajouter deux tirets puis l’option `--sortie` et un chemin de fichier libre. Pour réassembler une édition liée, ajouter aussi `--lie`. Le script vérifie l’empreinte de la base avant de la modifier en mémoire.

L’édition autonome et l’édition liée ont été enregistrées puis rouvertes dans Blender 4.5.17. Les contrôles figurent dans **Controle-master-autonome.txt** et **Controle-master-lie.txt**. L’édition autonome testée est un fichier de travail temporaire. Seule l’édition liée est distribuée ici avec le module indépendant.

## Hypothèses et limites

- Le plan J et les figures 56 et 58 d’Édouard Corroyer, publiés en 1877, guident la trame des travées, le profil des bases et la coupe des étages. Le texte des pages 153 et 154 décrit les ébrasements, les bancs et la fermeture à deux vantaux superposés.
- L’axe long de la pièce suit le corps est de la Merveille. La longueur intérieure de 34,40 m, la largeur de 9,91 m et la hauteur sous clef d’environ 7 m résultent du calage sur l’enveloppe du master. Les cotes, le bois des fermetures, la patine et les plombs sont interprétés.
- Le plan de 1877 suggère une travée sans fenêtre au bout oriental. Les vues E12 et E22 du mur actuel montrent un massif plein plus à l’ouest. La maquette conserve les six axes extérieurs du niveau bas de la façade 3D et les deux axes du pignon est. La dernière embrasure nord est donc oblique.
- Le modèle associe la salle dégagée du cliché ND 138 au badigeon et à la mise en lumière observés sur les photographies récentes. Il exclut les guichets, les cloisons commerciales et les expositions. Le départ de l’escalier s’arrête après neuf marches. Le volume du Cellier, la cour et les autres niveaux de l’escalier ne sont pas inclus dans cette salle.
- Les fenêtres sont formées de panneaux de verre de 5 mm avec transmission, ombres filtrées, plombs et traverses. Les matériaux n’émettent pas de lumière. Les fenêtres du master ont été ouvertes dans la géométrie des deux façades. Le dessus du soubassement est retiré sous la salle. Le module autonome est conçu pour la prise de vues intérieure. L’enveloppe extérieure appartient au master.
- Les vues **Facade-Nord.jpg** et **Facade-Est.jpg** isolent les objets du raccord sous un ciel de contrôle. Leur luminosité dépend du ciel, des matériaux et de la caméra. Le reste de l’île est masqué pour ces vues. Les studios intérieurs possèdent leur propre ciel procédural.

## Reproduire les calculs

L’atelier a été exécuté avec Python 3.11, bpy 4.5.17 et Shapely 2.1.2. L’assemblage du master fonctionne dans Blender sans Shapely. Les outils de documentation utilisent ReportLab, Pillow, les polices Noto, openpyxl et Poppler. La construction suivante crée un fichier séparé en partant du dossier **Aumonerie**.

    python3 Atelier/construire.py Essai.blend
    python3 Atelier/rendus.py Essai.blend Essais 1440 20 1
    python3 Atelier/rendus.py Essai.blend Essais 944 12 2 3 4 5 6 7 8 9 10 11 12
    python3 Atelier/verifier.py
    python3 Atelier/verifier_master.py Master-lie.blend

Les scripts **mouvements.py** et **facade.py** ouvrent le master lié pour produire les vues complémentaires sans enregistrer de changement dans ce master. **coupes.py** reçoit le chemin du JSON de sortie et **plan.py** relit ce JSON. **references.py** et **carnet.py** reçoivent, dans cet ordre, les deux répertoires de sources ci-dessous. Les photos sources restent dans le dépôt du projet.

    Traverse/References/par-zone/abbaye/interieur/aumonerie-citerne
    Traverse/References/par-zone/abbaye/exterieur/merveille-faces

Le script **inventaire.py** met à jour le classeur de la précédente étape. Pour réutiliser le classeur de cette édition, lui passer **Inventaire-3D.xlsx** comme premier argument après en avoir fait une copie.

**References.csv** identifie les références retenues et les documents écartés lors du tri. Le carnet reproduit des photographies sous leurs licences d’origine et des extraits de planches du domaine public. Aucun cliché de référence n’est projeté sur la géométrie de l’Aumônerie.

Base du projet vérifiée sur [GitHub](https://github.com/bdubois-builds/mont-saint-michel-3d/tree/2d266081a534b35d1191f439559275062341df84). Le ZIP contient le code source de cette édition, les notices et la somme SHA-256 de chaque fichier distribué. Les licences des autres ressources du Mont sont reprises dans **Credits-modele.md** et **Licences-modele.md**.
