# Les voûtes sous le transept du Mont-Saint-Michel

Variante de travail, assemblée à partir de la révision 893297d de la variante des cryptes. Le fichier de référence et ses bibliothèques restent intacts. Les reconstitutions numériques sont des hypothèses de travail. La [comparaison avec les archives](../Confrontation-Transept/LIRE-MOI.md) chiffre les écarts de lecture et précise les limites du calage.

## Consulter le dossier

- Ouvrir **Comparer.html** pour déplacer la limite entre les deux coupes, isoler le nord ou le sud et afficher le profil précédent en superposition. La page fonctionne hors ligne.
- **Voutes-Transept.pdf** contient les coupes et le calage. Imprimer à 100 % sur A3 paysage pour les échelles indiquées.
- Télécharger le [dossier de travail](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/Interieurs/Voutes-Transept-Atelier.zip) qui inclut la variante Blender, les scripts, trois DXF, neuf vues Cycles, les extraits documentaires et les mesures. Décompresser dans un dossier disposant de 2 Go libres pour la restauration.
- Exécuter `python3 restaurer_visite.py` depuis le sous-dossier Voutes-Transept pour rétablir les neuf bibliothèques à côté de ce dossier. L’outil utilise les fichiers du dépôt lorsqu’ils sont disponibles et télécharge les éléments manquants depuis les révisions indiquées dans le script. Il refuse les conflits. Conserver cette arborescence lors des transferts.
- Vérifier les bibliothèques hors ligne avec `python3 verifier_liens.py`. Ouvrir ensuite **Mont-Saint-Michel-Voutes.blend** avec Blender 4.5 LTS. La commande `sha256sum -c SHA256SUMS` vérifie l’édition complète depuis son dossier.

## Lire les scènes

| Scène | Contenu à examiner |
| --- | --- |
| 00 | Ensemble, 6 794 objets. Rechercher « VT • » dans l’Outliner pour le lit de pose, les blocages, l’escalier et les seuils. |
| 01 à 03 | Plancher du transept et ouvrages présents dans ces montages. |
| 10 | Saint-Martin. Le repère déplace ensemble les objets, les lumières et les caméras de ces deux scènes. |
| 24 | De la crypte des Gros Piliers à la Roue par Saint-Martin. Examiner les images 598, 625, 838 et 1 098. |
| 25 à 27 | Même raccord dans les trois montages, avec les décalages de 1 584, 3 792 et 5 088 images. |
| 28 | De l’avant-salle à la chapelle des Trente-Cierges. Examiner les images 299, 456 et 552. |

Les groupes Geometry Nodes « VT • Naissances » reprennent les assises sous les arcs. Ils restent éditables. La surface du transept est conservée. Le support des deux bras est approfondi de 85 mm avec une transition de 45 cm. Deux volumes fermés de raccord suivent la voûte au droit des travées courantes. Leurs limites évitent les absides et les organes voisins. Leur contact nominal avec le mortier est de 6 mm. La peau unique de l’about oriental reçoit un traitement séparé pour éviter un dépassement visible ou deux surfaces confondues.

## Référence et incertitude

Le modèle est dans son propre repère, en mètres. Les cotes Z ne sont pas rattachées au nivellement national. Les coupes DXF représentent le sud vers la droite, à 2 m à l’ouest, sur l’axe décalé de 2 mm pour éviter les ambiguïtés de coupe, et à 2 m à l’est. Les calques AVANT de la coupe axiale reprennent la variante source. Les plans voisins, les éléments de décor et les baies hors coupe sont omis.

Le plan horizontal reste calé sur Paul Gout, planche XXXV. La coupe de Corroyer vers 1873, AD50 1 Fi 5-478, fournit une règle de 30 m pour 323 pixels. Les deux détails PNG sont des extraits du fichier référencé dans Documents/Sources.csv, depuis les pixels (1218,1066) et (1322,1942). Les quatre traits de sol de Documents/Profils.csv donnent 79 et 87 pixels sous le niveau supérieur. Les niveaux conventionnels passent de 71,793 à 73,273 m au nord et de 71,050 à 72,530 m au sud. Les décimales servent à reproduire le calcul. La lecture de deux pixels représente déjà 19 cm.

Les naissances sont abaissées relativement aux nouveaux sols de 7,9 cm au nord et de 90,4 cm au sud. Ces valeurs suivent les premières lignes franches des berceaux, vers les pixels 1234,5 et 1235,5. Les doubles traits et les ombres de la reproduction empêchent de fixer une hauteur historique au centimètre. Un relevé coté des niveaux actuels est nécessaire avant de considérer ces valeurs comme documentées. Le nombre de marches, le détail des assises et le remplissage entre voûtes et plancher sont des choix de restitution. Aucun calcul de structure n’est effectué.

## Contrôles

- **Controle.json** reprend 768 poses au nord et 1 170 au sud dans la scène de visite puis dans la scène générale. Les recherches par triangles utilisent les maillages de construction avant les petits biseaux. Le contrôle n’inclut pas les 32 montages en totalité. Les trajectoires communes sont comparées image par image de 396 à 1 441 inclus. Les CSV Visees donnent la cible rencontrée devant la caméra.
- **Sondages.csv** contient les deux grilles de 145 × 101 points au pas de 5 cm, centrées sur les travées. L’intervalle minimal mesuré entre dessus de la voûte et dessous du support est occupé par le remplissage. Les hauteurs de clé nominales se lisent en travée. Les autres rayons peuvent rencontrer des piédroits ou des doubleaux.
- **Relecture.json** contrôle les 4 456 sommets du dallage et les deux raccords à 45 144 points complémentaires, décalés de 25 mm sur chaque axe, sur une emprise élargie. Les cinq colonnes des statistiques sont l’intervalle du dessus de la voûte au support, l’écart entre le raccord et le support, l’écart entre le fond du raccord et l’extrados, la distance du fond à l’intrados et la cote du pavement haut. Aucun dépassement sous l’intrados ni lacune supérieure à 10 mm n’est détecté à ces points. Les échantillons ne garantissent pas chaque point continu de la maçonnerie.
- **Escalier-master.csv** et **Seuils.csv** décrivent les volées. Les nez de marche sont relevés sur le parcours à 1 cm d’intervalle. Au sud, les deux lignes latérales sont décalées de 32 cm. Le contrôle des pas de caméra utilise séparément des sondes à 20 cm.
- **Livraison.json** indique la version de Blender, les objets absents et l’empreinte du fichier rouvert dans l’arborescence finale. Les sondages comparent les profils aux 506 669 sommets évalués dans Blender. Les rendus de visite ont été réalisés avant la dernière retouche des faces cachées du remplissage, sans modification des caméras ni des maillages visibles des scènes de visite.

## Reproduire

Pour une reconstruction complète, placer la variante source dans le dossier frère Variante-Cryptes ou indiquer le chemin dans SOURCE_VARIANTE. L’empreinte exigée figure dans Atelier/commun.py. Travailler dans une copie du dossier, les scripts de construction et de rendu réécrivent les sorties. Utiliser Python 3.11 avec bpy 4.5, NumPy et Shapely 2 pour les scripts Blender, puis Python avec NumPy, ezdxf, ReportLab et PyMuPDF pour les documents. Les caractères sont composés avec les familles Noto et DejaVu.

```sh
python Atelier/assembler.py
python Atelier/controle.py
python Atelier/relecture.py
python Atelier/integrite.py
MSM_SCENE=28 MSM_CHOIX=299,456,552 MSM_LARGEUR=896 python Atelier/epreuves.py
MSM_SCENE=24 MSM_CHOIX=598,625,838,1098 MSM_LARGEUR=896 python Atelier/epreuves.py
MSM_SCENE=28 MSM_LARGEUR=1056 MSM_SAMPLES=12 python Atelier/ensemble.py
MSM_SCENE=24 MSM_LARGEUR=1056 MSM_SAMPLES=12 python Atelier/ensemble.py
python3 Atelier/sections_dxf.py
python3 Atelier/comparer.py
python3 Atelier/carnet.py
python3 Atelier/verifier_pdf.py
python3 Atelier/verifier_comparaison.py
python3 Atelier/archiver.py
```

La vérification facultative de la page locale utilise Playwright et Chromium. Les mentions d’origine et licences de l’édition source figurent dans Credits-modele.md, Licences-modele.md et GPL-3.0.txt. DROITS.md précise le périmètre des apports réservés. Les droits déjà accordés et ceux des tiers sont conservés.
