# Jardin sud du Mont-Saint-Michel · Les murets et le jardin clos

[**Carnet illustré · 6 pages**](Jardin-Sud.pdf) · [**Scène Blender**](Modele/Jardin-Sud.blend) · [**Comparer avant et après**](Comparer.html) · [**Plan DXF en mètres**](Mesures/Jardin-Sud.dxf)

![Vue du parapet restauré, du pré et du belvédère](Images/Muret-Corrige.jpg)

Depuis les hauteurs, le muret épouse le coude du chemin. Le couronnement reste continu au changement de pente. Au palier, le muret central sépare l’escalier du passage public comme sur la photographie de 2009. La reprise concerne le jardin sud et les abords de la maison Mal-Clos, à gauche sur la vue d’ensemble.

## Examiner les raccords

Télécharger **Comparer.html** et l’ouvrir dans un navigateur. Le fichier contient huit images et fonctionne hors ligne. Sélectionner une vue puis déplacer le trait à la souris, au doigt ou avec les flèches du clavier. L’état initial correspond à la [première étude de la PR 38](https://github.com/bdubois-builds/mont-saint-michel-3d/tree/d3e9adcaa69efbf111db34d65c9a9495ffbab64a/Films/Archives/Jardin-Sud). Les images des séries V39 et Etude gardent la trace de cette première passe.

Ouvrir **Jardin-Sud.blend** dans Blender 4.5 LTS. Les images 1 à 5 de la chronologie sélectionnent les cinq caméras. F12 calcule la vue active. Pour le feuillage et la matière du sol, passer en vue rendue. La scène autonome s’arrête aux abords du jardin.

| Image | Première étude | Correction | Détail à vérifier |
| --- | --- | --- | --- |
| 1 | [Avant](Images/Jardin-Initial.jpg) | [Ensemble](Images/Jardin-Corrige.jpg) | Le chemin au premier plan, la maison à gauche et les quatre bancs côté baie |
| 2 | [Avant](Images/Muret-Initial.jpg) | [Muret](Images/Muret-Corrige.jpg) | La ligne de dalles sur le coude du mur |
| 3 | [Avant](Images/Palier-Initial.jpg) | [Escalier](Images/Palier-Corrige.jpg) | Le limon de pierre, le mur médian et le palier arrondi |
| 4 | [Avant](Images/Clos-Initial.jpg) | [Jardin clos](Images/Clos-Corrige.jpg) | Le raccord au pignon et la clôture côté pré |
| 5 | — | [Façade](Images/Retour-Corrige.jpg) | Le portillon, les parterres, les joints des pavés et les assises |

## Le chemin et le jardin de la maison

Les anciens tronçons qui se superposaient et les faces de l’ancien pavage qui traversaient le sol sont masqués localement. Chaque muret a un noyau continu et des pierres de couverture qui partagent leur plan de coupe. Dans la [scène rouverte](Mesures/secteur.json), le contrôle des sommets sur les huit tracés confirme que les 207 jonctions entre les 215 dalles successives coïncident. Ce test porte sur le maillage. Il ne mesure pas la précision du relevé historique.

![La maison, les cinq parterres et le mur côté pré](Images/Clos-Corrige.jpg)

La photo 07 de juin 2019 montre le mur qui rejoint la maison, un sol de pierre, deux assises et des plantations. La restitution propose un portillon entre deux piliers et cinq plates-bandes. Les 882 pavés reposent sur un fond continu vérifié par lancer de rayons au centre de chaque pierre. Les joints enherbés restent visibles. La position exacte des bordures, les essences, le dessin du portillon et les dimensions de la maçonnerie sont interprétés.

La terrasse conserve les 486,6 m² de pelouse, les quatre bancs et l’allée en stabilisé de la première étude. Les quatre groupes de points du relevé aident à placer les assises. Les dimensions proposées pour chaque banc sont de 1,626 × 0,482 m pour la dalle et 0,455 m de hauteur nominale. Les mesures aux huit appuis figurent dans le contrôle de la scène.

## Références et précision

Le [registre des 20 photographies](Mesures/photos.json) donne les chemins GitHub à la révision d99c490b429821cf0342a816ca2bac8f0517cf5d, les auteurs, les licences et les liens Wikimedia Commons. Les vues 07, 08 et 15 de Zairon (CC BY-SA 4.0) et 13 de Crochet.david (CC BY-SA 3.0) servent au jardin sud. Les images 07 et 13 figurent entières dans le carnet. Les droits de ces photos et des sources tierces demeurent ceux de leurs auteurs.

Le repérage s’appuie sur l’orthophotographie IGN du projet et la dalle 0367-6847 du LiDAR HD © IGN, mission 25LHDEE du 4 mars 2026, édition du 20 novembre 2026, [Licence Ouverte 2.0](https://www.etalab.gouv.fr/licence-ouverte-open-licence/). Voir [les sources IGN](Droits/IGN.md) et [le calcul](Mesures/releve.json). Les 8 602 points classés sol retenus donnent une dénivellation centrale de 24,7 cm sur 12 m. Le résidu absolu médian du modèle quadratique est de 1,52 cm sur les points utilisés. Il ne garantit aucune précision centimétrique sur le tracé des aménagements.

Le DXF reprend 268 contours fermés sur huit calques, extraits des maillages du secteur dans les coordonnées locales du film. Pour retrouver le Lambert-93, ajouter 367 760 m à X et 6 846 810 m à Y. Les Z sont des altitudes IGN69. Le fichier contours_uvz.json emploie le repère tourné du jardin décrit dans Atelier/calage.py.

## Vérifications et reproduction

Rendus sur CPU avec Blender 4.5.17 LTS, Cycles, 1 440 × 810, 12 échantillons par pixel, débruitage OpenImageDenoise et AgX. Les quatre paires utilisent l’éclairage extérieur à l’image 398, la même caméra et la même exposition dans chaque paire. Les JSON des vues donnent les paramètres et empreintes. Les détails de l’hôtel au-dessous de la terrasse situés hors des cinq cadrages restent dans le master. Les cinq cartes de couleur de contexte de plus de 2 048 px sont réduites dans l’extrait autonome pour rester sous la limite de taille GitHub. Les comparaisons utilisent les sources de la V39 avec la limite de rendu à 2 048 px. Une [vue du fichier rouvert](Mesures/Reouverture.jpg) et le [contrôle des écarts](Mesures/comparaison.json) permettent de vérifier le résultat.

Le [test sur la V39 complète](Mesures/integration.json) a été effectué en mémoire. Les 25 nouveaux objets s’ajoutent aux 6 452 objets d’origine. Le second appel ne crée aucun doublon. Le changement d’état conserve la caméra active et l’image courante. Le [master V39](https://github.com/bdubois-builds/mont-saint-michel-3d/tree/d77c53d043230d47081f20319b0ea671098ce8a6/Films/Archives/V39) et le film restent inchangés.

Les commandes suivantes partent de ce dossier. Utiliser Python 3.11 avec bpy 4.5.17 et NumPy 1.26, et conserver la bibliothèque Tournage à sa place dans le lot V39. La première commande vérifie la compatibilité avec le master et son empreinte. La seconde enregistre, si souhaité, une nouvelle copie liée à la même bibliothèque.

```sh
python3 Atelier/integrer.py ../V39/Choeur/Scenes/Mont-V39.blend
python3 Atelier/integrer.py ../V39/Choeur/Scenes/Mont-V39.blend --copie Mont-Jardin-Sud.blend
```

Pour comparer dans la copie complète ou dans le secteur, ajouter le chemin absolu du dossier Atelier au début de sys.path dans la console Blender, puis importer afficher depuis terrasse_sud. Utiliser `afficher(bpy.context.scene, False)` pour la base et `afficher(bpy.context.scene, True)` pour la proposition. Cette commande synchronise les masques du contexte avec la collection.

Pour répéter les calculs, travailler sur une copie du dossier dans un répertoire libre. Remplacer le chemin du master si nécessaire. Les scripts intermédiaires créent un fichier objets.tsv puis une scène de calcul liée à la V39. Les vues initiales sont déjà fournies. Pour les recalculer, régler JARDIN_INITIAL sur le chemin absolu du dossier Atelier de la première étude, à la révision d3e9adcaa69efbf111db34d65c9a9495ffbab64a.

```sh
MASTER=../V39/Choeur/Scenes/Mont-V39.blend
python3 Atelier/inventaire.py "$MASTER"
python3 Atelier/extraire.py "$MASTER"
if [ -n "$JARDIN_INITIAL" ]; then
    python3 Atelier/vues.py sud39.blend Initial 1440 12 Jardin Muret Palier Clos
fi
python3 Atelier/vues.py sud39.blend Corrige 1440 12 Jardin Muret Palier Clos Retour
python3 Atelier/secteur.py sud39.blend
python3 Atelier/verifier.py --rendu
python3 Atelier/plan.py
python3 Atelier/export_dxf.py
python3 Atelier/comparer.py
node Atelier/verifier_comparateur.cjs
```

L’export DXF utilise ezdxf 1.4.5. Le comparateur utilise Pillow et NumPy. Son test sous Node.js simule les commandes du navigateur et vérifie les données des huit images. Pour réajuster le sol sur la dalle d’origine, lancer Atelier/releve.py avec le chemin du COPC LAZ, laspy et lazrs. Pour recomposer le carnet, lancer Atelier/carnet.py avec le dossier des photos 07.jpg et 13.jpg du registre, Pillow, ReportLab et les polices Open Sans et Liberation Serif.

[Conditions et droits sur les nouveaux apports](DROITS.md) · [Crédits du modèle](Droits/Credits-modele.md) · [Licences des références](Droits/Licences-references.md)
