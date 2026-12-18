# Le jardin des quatre bancs

Étude du versant sud du Mont-Saint-Michel. Les vues de juin 2019 de la [PR 29](https://github.com/bdubois-builds/mont-saint-michel-3d/pull/29) guident les formes du jardin. Le plan se cale sur le relief du Mont dans la [V39](https://github.com/bdubois-builds/mont-saint-michel-3d/tree/d77c53d043230d47081f20319b0ea671098ce8a6/Films/Archives/V39).

[Lire le carnet de restitution](Jardin-Sud.pdf) · [Fichier Blender](Modele/Jardin-Sud.blend) · [Comparateur hors ligne](Comparer.html) · [Plan 3D en mètres](Mesures/Jardin-Sud.dxf)

![Jardin sud depuis les hauteurs du Mont](Images/Jardin-Etude.jpg)

## Parcourir le secteur

Télécharger **Jardin-Sud.blend** et l’ouvrir dans Blender 4.5 LTS. Les textures sont intégrées. Les images 1 à 4 de la chronologie changent de caméra. F12 calcule la vue active. Les feuillages à transparence et la matière des sols demandent la vue rendue. Les limites de la découpe du quartier sont visibles à l’horizon. Le film et le master V39 restent inchangés.

Pour comparer les deux états sans Blender, télécharger le fichier **Comparer.html** et l’ouvrir dans un navigateur. Il contient les huit images et fonctionne hors ligne. Déplacer le trait à la souris, au doigt ou avec les flèches du clavier.

| Caméra | Modèle initial | Étude | Point à examiner |
| --- | --- | --- | --- |
| 1 | [V39](Images/Jardin-V39.jpg) | [Jardin](Images/Jardin-Etude.jpg) | Les quatre arrondis de l’allée et le dégagement de la pelouse |
| 2 | [V39](Images/Allee-V39.jpg) | [Allée](Images/Allee-Etude.jpg) | Le recul des plantations et les assises |
| 3 | [V39](Images/Banc-V39.jpg) | [Banc](Images/Banc-Etude.jpg) | Les appuis de la dalle, les gravillons, les joints et les lichens |
| 4 | [V39](Images/Bosquet-V39.jpg) | [Contrechamp](Images/Bosquet-Etude.jpg) | Le raccord avec les massifs et le retour de la haie |

## Ce qui est restitué

- Le modèle présente 486,6 m² de pelouse, une allée en stabilisé et quatre bancs. Le muret suit environ 30,5 m de rive. Les 694 moellons biseautés et les 40 dalles de couronnement sont modélisés individuellement.
- Les quatre groupes de retours du relevé correspondent aux assises visibles sur les photos de 2009 et 2019. Des retours hauts, possiblement dus à la fréquentation, empêchent de déduire toutes les cotes des bancs. La dalle de 1,626 × 0,482 m et la hauteur nominale de 0,455 m sont des propositions. Les hauteurs contrôlées sur le maillage, à chacun des deux pieds, figurent dans [secteur.json](Mesures/secteur.json).
- Les trois massifs fleuris, la haie et l’arbre élancé reprennent les silhouettes observées en juin. Les espèces, la saison, la taille des pierres et les tracés fins restent interprétés. Trois arbres de la V39 et 968 points de semis sont masqués dans la variante. Les 470 faces de l’ancien muret ne sont plus affichées sur l’emprise et un décalage local du terrain évite les superpositions. Ces modifications sont désactivables.
- La terrasse du chevet, les autres jardins et le parcours de Saint-Pierre relèvent d’études distinctes.

## Références et précision

Le [registre des 20 photographies](Mesures/photos.json) donne les chemins GitHub à la révision d99c490b429821cf0342a816ca2bac8f0517cf5d, les auteurs, les licences et les liens Wikimedia Commons. Les vues 07, 08 et 15 de Zairon (CC BY-SA 4.0) et 13 de Crochet.david (CC BY-SA 3.0) servent au jardin sud. Les images 07 et 13 figurent entières dans le carnet. Les droits de ces photos et des sources tierces demeurent ceux de leurs auteurs.

Le repérage s’appuie sur l’orthophotographie IGN du projet et la dalle 0367-6847 du LiDAR HD © IGN, mission 25LHDEE du 4 mars 2026, édition du 20 novembre 2026, [Licence Ouverte 2.0](https://www.etalab.gouv.fr/licence-ouverte-open-licence/). Voir [les sources IGN](Droits/IGN.md) et [le calcul](Mesures/releve.json). Les 8 602 points classés sol retenus donnent une dénivellation centrale de 24,7 cm sur 12 m. Le résidu absolu médian du modèle quadratique est de 1,52 cm sur les points utilisés. Il ne garantit aucune précision centimétrique sur le tracé des aménagements.

Le DXF reprend les contours des maillages du secteur dans les coordonnées locales du film. Pour retrouver le Lambert-93, ajouter 367 760 m à X et 6 846 810 m à Y. Les Z sont des altitudes IGN69. Le fichier contours_uvz.json emploie le repère tourné du jardin décrit dans Atelier/calage.py.

## Vérifications et reproduction

Rendus sur CPU avec Blender 4.5.17 LTS, Cycles, 1 440 × 810, 12 échantillons par pixel, débruitage OpenImageDenoise et AgX. Les quatre paires utilisent l’éclairage extérieur à l’image 398, la même caméra et la même exposition dans chaque paire. Les JSON des vues donnent les paramètres et empreintes. Les cinq cartes de couleur de contexte de plus de 2 048 px sont réduites dans l’extrait autonome pour rester sous la limite de taille GitHub. Les comparaisons utilisent les sources de la V39 avec la limite de rendu à 2 048 px. Une [vue du fichier rouvert](Mesures/Reouverture.jpg) et le [contrôle des écarts](Mesures/comparaison.json) permettent de vérifier le résultat.

Le [test sur la V39 complète](Mesures/integration.json) a été effectué en mémoire. Les 14 nouveaux objets s’ajoutent aux 6 452 objets d’origine. Le second appel ne crée aucun doublon. Le changement d’état conserve la caméra active et l’image courante.

Les commandes suivantes partent de ce dossier. Utiliser Python 3.11 avec bpy 4.5.17 et NumPy 1.26, et conserver la bibliothèque Tournage à sa place dans le lot V39. La première commande vérifie la compatibilité avec le master et son empreinte. La seconde enregistre, si souhaité, une nouvelle copie liée à la même bibliothèque.

```sh
python3 Atelier/integrer.py ../V39/Choeur/Scenes/Mont-V39.blend
python3 Atelier/integrer.py ../V39/Choeur/Scenes/Mont-V39.blend --copie Mont-Jardin-Sud.blend
```

Pour comparer dans la copie complète ou dans le secteur, ajouter le chemin absolu du dossier Atelier au début de sys.path dans la console Blender, puis importer afficher depuis terrasse_sud. Utiliser `afficher(bpy.context.scene, False)` pour la base et `afficher(bpy.context.scene, True)` pour la proposition. Cette commande synchronise les masques du contexte avec la collection.

Pour répéter les calculs, travailler sur une copie du dossier dans un répertoire libre. Remplacer le chemin du master si nécessaire. Les scripts intermédiaires créent un fichier objets.tsv puis une scène de calcul liée à la V39.

```sh
MASTER=../V39/Choeur/Scenes/Mont-V39.blend
python3 Atelier/inventaire.py "$MASTER"
python3 Atelier/extraire.py "$MASTER"
python3 Atelier/vues.py sud39.blend V39 1440 12 Jardin Allee Banc Bosquet
python3 Atelier/vues.py sud39.blend Etude 1440 12 Jardin Allee Banc Bosquet
python3 Atelier/secteur.py sud39.blend
python3 Atelier/verifier.py --rendu
python3 Atelier/plan.py
python3 Atelier/export_dxf.py
python3 Atelier/comparer.py
```

L’export DXF utilise ezdxf 1.4.5. Le comparateur utilise Pillow et NumPy. Pour réajuster le sol sur la dalle d’origine, lancer Atelier/releve.py avec le chemin du COPC LAZ, laspy et lazrs. Pour recomposer le carnet, lancer Atelier/carnet.py avec le dossier des photos 07.jpg et 13.jpg du registre, Pillow, ReportLab et les polices Open Sans et Liberation Serif.

[Conditions et droits sur les nouveaux apports](DROITS.md) · [Crédits du modèle](Droits/Credits-modele.md) · [Licences des références](Droits/Licences-references.md)
