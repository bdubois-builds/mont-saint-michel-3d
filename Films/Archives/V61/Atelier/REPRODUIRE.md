# Refaire une passe du village

La procédure suivante correspond à Python 3.11 avec le module bpy 4.5.17 sur Linux. Les unités du projet sont en mètres. Récupérer les archives avec le script du dossier V61. Pour refaire les essais sans modifier les fichiers signés, travailler dans une copie distincte contenant Atelier, Bureau, Accords, Tournage et les scènes antérieures sous Village/Scenes. Ne pas copier Venelles.blend, Photos ni Controle dans ce répertoire de calcul.

## Construction et contrôle

~~~sh
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install 'bpy==4.5.17' 'numpy<2' 'shapely==2.1.2' scipy Pillow
export OPENBLAS_NUM_THREADS=1
mkdir -p Controle Photos
python -u Atelier/venelles.py Village/Scenes/Brut.blend
python -u Atelier/granit.py Village/Scenes/Brut.blend Village/Scenes/Venelles.blend
python -u Atelier/verifier.py Village/Scenes/Venelles.blend
python -u Atelier/trajectoires.py Village/Scenes/Venelles.blend
python -u Bureau/instances.py Village/Scenes/Venelles.blend
python -u Bureau/coupes.py Village/Scenes/Venelles.blend
python -u Bureau/deplacer.py Village/Scenes/Venelles.blend
~~~

Le générateur ouvre la scène Seuils.blend en lien. Les copies locales concernent les parties modifiées et les collections nécessaires à leur insertion. Les cinq modules de construction s’exécutent dans l’ordre de venelles.py. Le portillon reprend le parcours CO1 prolongé par maison.py. Le matériau de la statue de Saint-Pierre demande une projection métrique sur son socle. La seconde passe crée cette couche UV et vérifie chaque face. Le fichier intermédiaire de fabrication peut s’appeler Brut.blend ou Venelles.blend selon le répertoire de calcul. Dans les deux cas, le fichier final et ses bibliothèques conservent les mêmes chemins relatifs.

Le contrôle de parcours échantillonne les appuis et les dégagements par rayons. Les résultats détaillés sont dans les profils route-*.json. La seconde lecture ajoute les exemplaires de maillages des collections instanciées proches des tracés et utilise un répertoire temporaire sous Controle/indirect. Elle ne modifie pas le fichier Blender. Les tests ne couvrent pas toutes les variantes de géométrie procédurale ni les zones éloignées des trajectoires. Le test de portabilité utilise des liens physiques dans Sauvegarde/Granite sur un volume qui les accepte. Utiliser un dossier de travail vierge à chaque exécution.

## Tirages

Les originaux ont été calculés sous Cycles avec des RTX 6000 Ada, OptiX, AgX et débruitage OpenImageDenoise. Les ciels sont en CC0. Un tirage initial utilise le soleil et le monde inscrits dans chaque fiche de vue. Pour refaire la série, lancer le chargement des HDRI puis sélectionner explicitement les quinze appareils.

~~~sh
python -u Atelier/ciels.py
python -u Atelier/prises.py Village/Scenes/Venelles.blend Photos 3840 80 CO5 CO1 CO2 MH1 MH2 MH3 CO3 OF1 OF2 OF3 CO4 FA3 SP1 TI1 TI2
~~~

Les quinze images sont des rendus directs. Les quatorze vues hors parvis proviennent de la première passe. La passe complémentaire porte uniquement sur les UV du socle de Saint-Pierre. Le tirage SP1 intègre cette dernière correction. Les anciens clichés de référence sont dans Comparaisons. Leurs réglages sont conservés dans les JSON adjacents. Les durées, le bruit résiduel et les empreintes de fichiers régénérés peuvent varier selon le matériel.

## Édition du carnet et de la visite

Exécuter les commandes suivantes dans une copie du dossier V61 muni de ses tirages, Comparaisons et rapports. Le PDF utilise Liberation Serif et Open Sans sous Linux. Les tests d’interaction requièrent Chromium.

~~~sh
python -m pip install reportlab playwright
python Bureau/carnet.py .
python Bureau/visite.py .
python Bureau/verifier_visite.py .
~~~

Le plan de fond reprend la projection des toitures et des voies de la V59. Chaque notice de photographie figure dans Controle/sources.json. Les avis de droits correspondants sont conservés sous Droits.
