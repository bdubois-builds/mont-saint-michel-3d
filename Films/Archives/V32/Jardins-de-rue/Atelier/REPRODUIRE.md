# Atelier V32

Arborescence attendue dans une copie de travail avec 2 Go libres ou plus. Conserver les dossiers Jardins-de-rue, Grande-Rue, Porte-du-Roy et Tournage côte à côte. Prévoir Blender 4.5.17 LTS en module Python 3.11 avec NumPy et, pour les documents, Python avec Pillow, ReportLab, ezdxf et les polices Liberation de Linux. Les commandes de reconstruction écrivent les versions de travail des scènes et des documents dans Jardins-de-rue. Les sources antérieures sont ouvertes en lecture.

## Scènes et contrôles

Depuis Jardins-de-rue, avec le module bpy disponible dans python3, exécuter les commandes suivantes. Les entrées communes à la fabrication sont les fichiers Axes.json et Vol.json de l’étude, ainsi que la géométrie de Grande-Rue/Scenes/Grande-Rue.blend. L’assemblage complet utilise Porte-du-Roy/Scenes/Mont-V31.blend et Tournage/Traverse-Tournage.blend.

```sh
python3 Atelier/fabriquer.py
python3 Atelier/assembler.py
python3 Atelier/assembler.py mont
python3 Atelier/controle.py lot
python3 Atelier/controle.py
python3 Atelier/controle.py mont
sha256sum Scenes/Jardins.blend Scenes/Mont-V32.blend Scenes/Plantations.blend > Scenes/SCENES.sha256
```

La graine des distributions est fixée dans matiere.py. Le contrôle relit les maillages, les affectations de matériau et les contacts. Les trajectoires sont comparées à Vol.json et Trajet-Descente.csv. Le préfixe SORTIE permet de choisir un autre dossier pour les grandes scènes. Pour le maître, conserver la bibliothèque relative au même niveau.

## Cadrages et documents

```sh
python3 Atelier/voir.py Avant
python3 Atelier/voir.py Apres
TAILLE=1440 SPP=15 python3 Atelier/voir.py Tirages 2 12
python3 Atelier/plan.py
python3 Atelier/carnet.py
python3 Atelier/visite.py
python3 Atelier/archive.py
```

Les photos et le registre d’attribution sont inclus. Pour les retrouver dans le fonds d’archives, reperes.py utilise la révision 55bf89d176108a79489bbb6c978dc06419f677fc de references/par-zone dans le dépôt voisin mont-saint-michel-3d, le tableau Porte-du-Roy/Etudes/Lot-404.csv et les photographies de travail de Jardins-Montee/Etudes.

Les empreintes livrées sont celles des fichiers publiés. Un réenregistrement de Blender peut changer les empreintes des conteneurs. Le contrôle des maillages compare les données internes des trois scènes reconstruites entre elles.
