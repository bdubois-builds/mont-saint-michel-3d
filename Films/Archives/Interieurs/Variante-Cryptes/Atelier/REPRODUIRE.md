# Refaire les contrôles de la variante

Les fichiers vérifiés sont livrés avec les mesures. La procédure suivante régénère les sorties dans une **copie de travail** du dossier. Garder intact le répertoire vérifié, en particulier le master Nord et le fichier de variante livré. Une nouvelle sauvegarde Blender peut avoir une empreinte différente même avec une géométrie identique.

## Dépendances et ordre

Les scripts Blender utilisent Python 3.11 avec le module bpy 4.5 LTS, NumPy et Shapely 2.1. Le processus de publication utilise Python avec NumPy, ezdxf, ReportLab, Pillow, PyMuPDF, Playwright et Chromium. Les chemins des fontes Noto et DejaVu peuvent se régler avec NOTO et DEJAVU. Depuis la racine de la copie, en désignant par PY_BPY le Python équipé de bpy, exécuter

```sh
python3 restaurer_visite.py
python3 restaurer_visite.py --verifier
"$PY_BPY" Atelier/base.py
"$PY_BPY" Atelier/assembler.py
"$PY_BPY" Atelier/controle.py
MSM_SCENE=28 "$PY_BPY" Atelier/epreuves.py
MSM_SCENE=24 "$PY_BPY" Atelier/epreuves.py
python3 Atelier/plans.py
python3 Atelier/carnet.py
python3 Atelier/test_pdf.py
python3 Atelier/lecteur.py
python3 Atelier/test_web.py
```

Pour les deux premières commandes bpy, récupérer aussi [le fichier Nord](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/434e971430385062eba6b52c963ca7d699238934/Films/Archives/Interieurs/Niveaux-Nord/Mont-Saint-Michel-Nord.blend) sous le nom `../Niveaux-Nord/Mont-Saint-Michel-Nord.blend`. L’empreinte attendue figure dans commun.py. Pour contrôler uniquement la variante publiée, sauter base.py et assembler.py. Les rendus proviennent des caméras de visite avec AgX et débruitage, 12 échantillons au nord et 9 au sud. MSM_SCENE réduit la mémoire de calcul en purgeant les autres scènes uniquement en mémoire, après chargement du master.

## Mesures

**Repère** — La matrice de la croisée donne l’est et le nord de travail. Son altitude est mise à zéro avant inversion. Les objets liés sont transformés par leur chaîne de parents. Les relevés sont exprimés en mètres. Les données intermédiaires au dix-millième servent à comparer les versions numériques, sans présumer de la précision du monument.

**Plan** — À Z 73,018 au sud. Au nord, le plan suit la rampe à Z 71,650 plus la hausse locale entre 0 et 1,443 m. Pour la coupe du seuil, on suit le sol, sans traverser les marches par un plan horizontal unique. Axes.csv recoupe les deux vides d’abside sur 13 cordes entre 5,55 et 6,15 m à l’est. La lecture antérieure du transept à Z 73,042 est conservée dans Documents/Cordes.csv. Les points de Gout utilisés sont dans Documents/Pointes.csv. Dans les colonnes S des archives un nombre positif désigne le sud. Axes.csv emploie le nord positif. Documents/Profils.csv consigne les traits originaux de la coupe.

**Verticales** — Les 145 × 101 verticales par crypte couvrent deux rectangles autour des nefs avec un pas de 5 cm. Les rayons interrogent le sol, les surfaces de voûte retenues par sondes.py et la dalle haute, sans évaluer la résistance ou la composition des massifs. Les extrémités, percements et parois hors des rectangles ne sont pas couverts.

**Caméras** — Lecture des courbes de position et de rotation après sauvegarde. Comparaison sur 1 046 images du passage commun aux scènes 24, 25, 26 et 27, avec des décalages de 0, 1 584, 3 792 et 5 088 images. Les mesures détaillées concernent les 768 images de la scène 28 et les 1 170 images du tronçon 371 à 1 540 de la scène 24. Les deux tests emploient successivement les objets de la scène de visite et de la scène générale dans la zone considérée.

**Seuils de diagnostic** — Les distances sont obtenues sur les triangles des objets maillés visibles au rendu, avant les modificateurs de finition. À chaque image, trois verticales partent du centre et de deux positions à 20 cm de part et d’autre. Une alerte signale une distance de caméra sous 29 cm, une hauteur centrale au-dessus du sol hors de 75 à 195 cm, une hauteur libre sous 195 cm, une marge verticale sous 23 cm ou une descente d’une sonde au-delà de 201 cm. Ces bornes servent à la revue de la visite virtuelle. Elles ne constituent pas une norme. Le champ gabarit sonde aussi six hauteurs entre 48 et 165 cm au-dessus du sol. Les fichiers Visees consignent le premier obstacle du rayon de visée, avec 99 pour une absence de retour dans les 18 m.

**Marches** — Les neuf fronts du degré nord sont vérifiés par sondes verticales tous les centimètres dans Escalier-master.csv et Escalier-visite.csv. Marches.csv regroupe les variations du profil de plus de 53 mm entre images consécutives dans les quatre volées. Les chanfreins et l’usure produisent des différences par rapport aux cotes nominales.

**Fichiers** — Les DXF sont en mètres et relus par ezdxf. Les profils suivent la distance horizontale cumulée. Dans Coupe-Transept, le sud est positif vers la droite. Les données embarquées dans Parcours.html alimentent aussi la version web avec des liens adaptés. Pour comparer un exemplaire publié aux fichiers livrés, lancer `sha256sum -c SHA256SUMS` depuis le dossier de l’édition originale.

