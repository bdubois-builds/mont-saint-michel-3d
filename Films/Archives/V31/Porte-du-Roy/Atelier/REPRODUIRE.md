# Reprendre la rue dans Blender

Le jeu de travail contient les scripts de restitution, les 22 photographies de consultation avec leurs notices et les résultats des contrôles. Les scripts Blender sont prévus pour le module Python de Blender 4.5.17 avec Python 3.11 et NumPy 1.26. Les documents utilisent Python 3, NumPy, Pillow, ReportLab, PyMuPDF, ezdxf, FFmpeg, Chromium et Playwright. Les lettres sont converties en géométrie. La génération s’appuie sur les polices Liberation dans `/usr/share/fonts/truetype/liberation`.

## Fichiers de départ

Sur une copie de travail, conserver côte à côte les dossiers `Tournage`, `Grande-Rue` et `Porte-du-Roy`. Le maître V30 se trouve dans `Grande-Rue/Scenes/Mont-V30.blend`. Garder sa bibliothèque `Tournage/Traverse-Tournage.blend` et le relevé `Grande-Rue/Etudes/Vol.json`. Les nouvelles scènes sont enregistrées dans `Porte-du-Roy/Scenes`.

Les images du dépôt ne sont jamais plaquées sur la géométrie. Le relevé `Etudes/Facades.json` donne les deux extrémités de chaque face de travail, dans le système du film. La première coordonnée locale suit cette face. La seconde est un déport vers la rue. La troisième est l’altitude du modèle. Les numéros de plans sont des identifiants de travail et ne sont pas les numéros des maisons.

## Calcul

Depuis le dossier Porte-du-Roy, désigner par BLENDER_PYTHON l’interpréteur qui contient bpy. Le programme `python3` doit disposer de Pillow. Le répertoire de calcul peut être déplacé sur un volume disposant de quelques gigaoctets libres. Utiliser un dossier vide pour un nouvel extrait afin de ne pas reprendre d’anciennes images.

```bash
export BLENDER_PYTHON=/chemin/vers/environnement-blender/bin/python
export TRAVAIL="$PWD/Calcul"
mkdir -p Calcul Scenes Rendus Etudes
"$BLENDER_PYTHON" Atelier/secteur.py
"$BLENDER_PYTHON" Atelier/passage.py
"$BLENDER_PYTHON" Atelier/vues.py avant 1 2 4 5 6 7 8 10 11 12 13 15
bash Atelier/lancer.sh
bash Atelier/finaliser.sh
"$BLENDER_PYTHON" Atelier/sequence.py
python3 Atelier/deroule.py
python3 Atelier/plans.py
python3 Atelier/carnet.py
python3 Atelier/visite.py
python3 Atelier/verifier_visite.py
python3 Atelier/verifier.py
python3 Atelier/emballer.py
```

La génération de `Scenes/Boutiques.blend` peut aussi se faire seule avec `"$BLENDER_PYTHON" Atelier/production.py`. L’application des masques et la sauvegarde de la caméra nécessitent ensuite l’assembleur. Le fichier `Atelier/fin-traitement.sh` sert à reprendre les seuls calculs après modification de cette collection. Pour conserver toutes les grandes textures de la V30 dans la copie autonome, définir `PLEINE_RESOLUTION=1` avant l’assemblage. Le maître garde les textures originales dans les deux cas.

## Photographies et provenance

Les 22 copies réduites accompagnent l’atelier. Pour les recréer, placer également le dépôt `mont-saint-michel-3d` à côté de ces dossiers. Le script `python3 Atelier/reperes.py` lit les contenus du commit `55bf89d176108a79489bbb6c978dc06419f677fc` par identifiant Git et contrôle leur identité. Il ne change pas la branche. Les licences et liens sont fournis dans `Etudes/Reperes.csv` et dans le carnet. Chaque photographie conserve ses propres droits.

## Contrôles

Dans chaque scène réouverte, `controle.py` relit les courbes de la nouvelle caméra. Le test utilise les triangles évalués au premier instant de la maquette et les segments entre les poses, avec un rayon de recherche de 1,20 m. Les grandes distances sont plafonnées à cette valeur. L’axe de visée, les bords du cadre et les changements liés à des objets animés ne constituent pas une enveloppe de collision. Le détail se trouve dans les fichiers Trajet et Controle. Les focales et expositions des douze contrechamps sont consignées dans `Vues.csv`.

Les fichiers DXF et PDF sont des documents de travail, sans géoréférencement cadastral. Dans le DXF, les lignes de façade sont projetées à Z nul. Les polylignes de l’axe et de la caméra sont en trois dimensions. Les points de sol retiennent les sondages qui ont rencontré le pavage. Origine et échelle correspondent à la maquette Blender.
