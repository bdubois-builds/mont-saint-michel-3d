# Reproduire la V60

Après la [restauration du dossier](../README.md), utiliser la racine du dossier V60 comme répertoire courant. Les scripts emploient Blender comme module Python. La version de travail est Python 3.11 avec bpy 4.5.17 LTS, NumPy 1.26, SciPy, Shapely 2.1.2 et Pillow. Les essais et tirages utilisent Cycles avec OptiX.

## Construire puis rouvrir

Les nouvelles scènes se placent dans le même répertoire que Village.blend. La régénération du contrôle écrit dans Controle. Travailler sur une copie du dossier pour conserver la livraison et ses empreintes.

~~~sh
python3 -m pip install 'numpy<2' 'bpy==4.5.17' 'shapely==2.1.2' scipy Pillow
python3 Atelier/seuils.py Village/Scenes/Etude.blend
python3 Atelier/verifier.py Village/Scenes/Etude.blend
python3 Atelier/trajectoires.py Village/Scenes/Etude.blend
~~~

L’assemblage par seuils.py charge l’unique scène extérieure de la V59, conserve les transformations des maillages et ne rend locales que les géométries modifiées et leurs collections parentes. Les découpes par plans sont adaptées aux parements ouverts. Elles conservent les attributs et les coordonnées UV interpolées. Les tableaux et les retours de murs sont construits dans chaque zone. Les fichiers historiques ne sont jamais enregistrés par ces scripts.

La V60 regroupe les pièces dans cette scène. Les modules auberge.py, eglise.py et logis.py reprennent les sources de la V59. Les modules poulard.py, saint.py et tiphaine.py adaptent les volumes et le mobilier. cours.py complète les extérieurs et facades.py sonde les fonds de baie avant et après intervention.

Le test du découpage s’exécute seul avec une scène Blender d’usine contenant le cube par défaut.

~~~sh
blender -b --factory-startup --python-exit-code 1 -P Bureau/test.py
~~~

## Contrôles géométriques

Le pas maximal de 4 cm est pris le long du tracé 3D, y compris les dénivelés. Le sol est cherché verticalement depuis 25,5 cm au-dessus du profil nominal. Les seuils d’alerte sont 22,6 cm d’écart au profil et 22,9 cm entre deux appuis successifs de la même bande. Les tests complémentaires interrogent la verticale au-dessus des appuis, sept hauteurs longitudinales et sept hauteurs transversales. Les écarts figurent dans les tableaux anomalies de Controle/route-*.json. Un contrôle automatique doit vérifier que ces tableaux sont vides.

trajectoires.py inspecte les courbes enregistrées et analyse les déplacements du centre optique ainsi que la distance aux triangles voisins, sur chaque prise. La vitesse cible est de 0,88 m/s dans le repère du tracé. Les changements d’appareil sont explicites dans Controle/plans.json. Les indices de profil sont interpolés entre les points de construction. Les profils effectivement mesurés au sol sont disponibles dans les JSON par parcours.

Les tests traitent les maillages visibles évalués dans chaque secteur. Les instanciations de végétation, les objets hors parcours et les espaces entre deux sondes restent à examiner visuellement. Les sondages de baies distinguent le fond de fenêtre du mur décoratif qui peut passer devant lui. Leur résultat ne mesure ni la transparence du verre ni le dégagement de toute la scène devant la fenêtre.

## Produire les tirages et le carnet

~~~sh
mkdir -p Epreuves
python3 Atelier/ciels.py
python3 Atelier/prises.py Village/Scenes/Seuils.blend Epreuves 3840 80 PO2 SP2 TI3
~~~

Sans identifiants après 80, toutes les vues sont calculées. Le répertoire de sortie doit être vide pour les identifiants demandés. Les images de la livraison sont dans Photos, avec un JSON par prise. L’exposition effectivement appliquée, la caméra, l’orientation du soleil, les dimensions et la somme SHA-256 y figurent. Les ciels de Poly Haven sont téléchargés à la demande.

Pour rééditer les supports à partir des JPEG et profils de la livraison, installer ReportLab et les polices Open Sans et Liberation Serif. Les chemins des polices dans Bureau/carnet.py sont ceux de Debian. Le contrôle facultatif de la visite utilise Playwright et Chromium.

~~~sh
python3 -m pip install reportlab pillow playwright
python3 Bureau/carnet.py .
python3 Bureau/visite.py .
python3 Bureau/verifier_visite.py .
~~~

Les fichiers Blender réenregistrés et les tirages produits sur d’autres machines peuvent différer à l’octet près. Les empreintes fournies correspondent aux fichiers de cette publication.

