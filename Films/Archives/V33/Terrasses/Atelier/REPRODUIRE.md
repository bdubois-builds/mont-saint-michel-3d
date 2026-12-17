# Génération de la V.33

Pour ouvrir les livrables existants, voir [LIRE.md](../LIRE.md). Pour recalculer, utiliser une copie de travail avec les dossiers Terrasses, Jardins-de-rue, Grande-Rue et Tournage côte à côte.

L’atelier utilise Blender 4.5.17 LTS en module bpy dans Python 3.11 et NumPy. Les documents utilisent les bibliothèques Pillow, ReportLab, ezdxf et les fontes Liberation. Les coordonnées sont en mètres. Les séquences pseudo-aléatoires sont fixées dans matiere.py et suspendus.py.

Le secteur de départ combine Grande-Rue/Scenes/Grande-Rue.blend et Jardins-de-rue/Scenes/Plantations.blend. Le maître est assemblé depuis Jardins-de-rue/Scenes/Mont-V32.blend, avec Tournage/Traverse-Tournage.blend. Les deux ouvrent la géométrie d’origine en lecture. Le programme refuse de masquer un segment si ses extrémités ne correspondent plus à Etudes/Depose.csv.

Depuis Terrasses, dans la copie de travail, ces commandes régénèrent les scènes et les contrôles.

```sh
python3 Atelier/etat.py
python3 Atelier/etat.py mont
python3 Atelier/traces.py
python3 Atelier/fabriquer.py
python3 Atelier/controle.py lot
python3 Atelier/assembler.py secteur
python3 Atelier/controle.py secteur
python3 Atelier/assembler.py mont
python3 Atelier/controle.py mont
```

Les deux scripts de rendu écrivent des PNG de contrôle au format 16:9. Le premier ouvre la V.32, le second appel y ajoute la collection avec ses masques. Les vues 13 et 14 correspondent à la pose du vol aux images 140 et 149, sous la lumière de comparaison. Le contrôle animé relit les images depuis la caméra active de Terrasses.blend.

```sh
TAILLE=832 SPP=7 python3 Atelier/voir.py Avant
TAILLE=832 SPP=7 python3 Atelier/voir.py Apres
TAILLE=832 SPP=6 python3 Atelier/voler.py
python3 Atelier/relire.py
python3 Atelier/plan.py
python3 Atelier/carnet.py
python3 Atelier/visite.py
python3 Atelier/archive.py
```

Les 28 photographies et leurs attributions sont incluses. Le script facultatif reperes.py les extrait de la révision 55bf89d176108a79489bbb6c978dc06419f677fc du dépôt voisin mont-saint-michel-3d, du registre Porte-du-Roy/Etudes/Lot-404.csv et des repères Jardins-Montee/Etudes. Les empreintes de publication portent sur les fichiers distribués. Blender peut changer les octets du conteneur lorsqu’il écrit une nouvelle copie.

Le contrôle compare les coordonnées, les indices et les matériaux des maillages V.33 dans les trois fichiers. Les modificateurs désactivés puis réactivés pendant le test sont vérifiés sur le maillage évalué. Les distances caméra sont mesurées au centre optique et les tests d’intersection suivent les segments entre les images. Les végétaux sont vérifiés au point de contact avec leur support, sans simulation de déformation.
