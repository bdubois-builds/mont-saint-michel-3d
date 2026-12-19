# Refaire les contrôles de la V64

Toutes les commandes s’exécutent à la racine de l’archive. Utiliser une copie de travail séparée de l’archive vérifiée par empreintes SHA-256, car les rapports de contrôle et les éditions sont régénérés sur place. Les traitements vérifient leurs hypothèses avec des assertions. Conserver le mode normal de Python.

## Scènes et visites

La livraison finale utilise Python 3.11, bpy 4.5.17 LTS, NumPy 1.26, SciPy, Shapely 2.1.2 et Pillow. Récupérer les scènes antérieures avec `python3 telecharger.py --blender`. Conserver les chemins relatifs de Village, Accords et Tournage.

```sh
python3 Atelier/blender.py --verifier
python3 Atelier/verification.py
python3 Atelier/murets.py
python3 Atelier/jonctions.py
python3 Atelier/ign_greve.py --scenes
```

Le premier contrôle rouvre Retouches.blend, vérifie les bibliothèques, le granit de Saint-Pierre, les 152 180 clés linéaires et 150 poses. Le second recalcule les profils sur cinq bandes, les intersections de voies, les sondages horizontaux, les rayons de visée et les contrôles des caméras. Les scripts murets et jonctions confrontent les contours de faces des deux scènes, puis les voisinages des faces communes. Le contrôle IGN recalcule les cotes directement dans Voirie.blend et Retouches.blend. Sans option, `ign_greve.py` vérifie les statistiques de l’extrait avec la bibliothèque standard. L’option `--source chemin/vers/dalle.copc.laz` demande aussi laspy et lazrs.

Pour reconstruire la scène, partir d’une copie où Village/Scenes/Retouches.blend est absent. Lancer `python3 Atelier/blender.py`, puis les contrôles ci-dessus. L’entrée est le fichier Voirie.blend V62 et le programme de marche V63 dans Controle. L’assemblage applique les cinq modules de mont.py puis remplace le tracé et les poses du seul plan P023. Les sources liées restent intactes. Le fichier Blender reconstruit peut avoir une autre empreinte binaire. Vérifier les mesures et les coordonnées.

## Images et documents

Les prises de vue utilisent Cycles et un dispositif OptiX. La scène de visite conserve son éclairage de travail. Les ciels HDRI de Poly Haven sont téléchargés séparément pour les tirages. Lancer les deux premières commandes dans une copie sans les cinq JPEG de sortie dans Photos. Les métadonnées des cinq prises d’origine sont dans points.json.

```sh
python3 Atelier/ciels.py
python3 Atelier/photographies.py
python3 Atelier/edition.py
python3 Atelier/reperes.py
```

Pour limiter les tirages, passer les codes souhaités en arguments de photographies.py, par exemple `F15`. Les ciels de référence et leurs empreintes figurent dans Atelier/lumieres.json. Le fichier lumieres.json créé à la racine par ciels.py permet de comparer ces mesures. Le calcul GPU et le débruitage peuvent varier légèrement entre matériels.

Les deux dernières commandes fonctionnent indépendamment de Blender, à partir des images et des mesures livrées. Elles utilisent ReportLab, Pillow et les polices Liberation Sans et Serif ou Noto. Le plan et le CSV sont propres à ces mesures. Si les alertes changent, revoir les légendes et les regroupements dans reperes.py avant de rééditer le plan. Les textes du carnet sont dans Controle/notes.json.
