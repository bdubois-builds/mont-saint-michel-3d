# Les Fanils · La façade maritime du logis

[Lire le carnet](Fanils-V38.pdf) · [Ouvrir l’image de jour](Images/Logis-Arrivee.jpg) · [Observer le soleil bas](Images/Logis-Couchant.jpg)

Après extraction du dossier, ouvrir **Comparer.html** pour faire glisser un repère entre les restitutions V37 et V38. Le comparateur utilise les images locales, sans serveur. La vue de l’arche montre la petite fenêtre partiellement refermée au rez-de-chaussée du pavillon, à gauche des trois grandes baies.

## Périmètre de la restitution

Le travail porte sur l’extérieur du logis du Centre des monuments nationaux, entre la tour Gabriel et l’entrée des Fanils. Le corps de garde conserve ses deux embrasures et ses maillages. Sa pierre reçoit le même traitement que le soubassement du logis. Le passage sous le bâtiment, les vantaux et les fenêtres de la cour conservent leur géométrie. Les intérieurs ne sont pas restitués dans cette intervention.

La collection Blender **Les Fanils • côté grève V38** regroupe les onze nouveaux maillages. Les anciennes parties de façade ont été découpées dans cette version afin d’éviter les superpositions. Pour retrouver la version précédente complète, ouvrir la V37. Masquer simplement la nouvelle collection ne remet pas en place les anciennes parties.

| Partie | Lecture du bâti et choix de restitution |
|---|---|
| Aile basse | Cinq travées de deux niveaux au-dessus d’un talus à plusieurs changements de pente. |
| Pavillon | Quatre travées de trois niveaux, dont une baie basse réduite. Croupe, cheminées, gouttières et descentes en zinc. |
| Retour | Deux rangs de six baies au-dessus du passage et deux baies plus basses côté grève. |
| Ancienne ouverture | Arc en plein cintre de 4,37 m de diamètre dans le modèle. Intrados en profondeur, maçonnerie de bouchage, contrefort et couronnement du quai. |
| Finitions | Jambages à pierres alternées, petits bois, verre à transmission et fond en retrait, chaux érodée au-dessus des assises, patine de l’ardoise et variation du granite selon l’humidité. |

Les grandes dimensions, la position des baies et les pentes sont ajustées aux relevés. L’appareil détaillé, la division en 23 claveaux, les 3 867 ardoises, les ferrures, le vieillissement et les surfaces peu visibles sont des choix de restitution. Ils ne constituent pas un inventaire des éléments réels. Les ouvertures vues de l’extérieur ont un fond et des embrasures, sans pièces aménagées en arrière.

## Vérifier la forme

Les assises utilisent le repère du projet, en mètres, d’origine Lambert-93 (367760, 6846810) et d’altitude IGN69. L’axe local X suit la façade vers l’entrée. L’axe Y est dirigé vers l’intérieur du logis. Le plan principal suit la relation `y = 3,204 + 0,0033 x`. Le pavillon est couvert par une croupe dont le faîte atteint environ 27,1 m dans ce repère altimétrique.

| Zone de façade | Points | Médiane V37 | Médiane V38 | 90e centile V37 | 90e centile V38 |
|---|---:|---:|---:|---:|---:|
| Aile | 198 | 1,502 m | 4,7 cm | 1,913 m | 17,0 cm |
| Pavillon | 230 | 0,925 m | 4,8 cm | 3,609 m | 14,2 cm |
| Ensemble | 428 | 1,356 m | 4,7 cm | 3,508 m | 14,9 cm |

[Mesures et inventaire de la scène](Mesures/master.json) · [Méthode](Atelier/mesurer.py) · [Projection orthographique](Atelier/releve.py)

Le test compare les profondeurs du corps principal V37 et du maillage de parement V38, sur une grille de 4 cm, aux mêmes points IGN de la bande de façade. Les points sont sélectionnés entre 2,75 et 3,67 m en profondeur locale, au-dessus de 10,84 m d’altitude, hors des baies et de leur marge de 10 cm. Le contrôle exclut les toits, le soubassement et les retours. Les colonnes donnent les écarts absolus sur l’axe Y. La sélection de points et le modèle utilisent le même relevé. Ces résultats mesurent un ajustement local et ne certifient pas la précision absolue du monument.

## Utiliser la scène

Depuis le répertoire contenant le dossier **Fanils** extrait, avec Python 3.11 ou ultérieur, lancer les commandes suivantes.

```sh
python3 Fanils/telecharger.py
python3 Fanils/Atelier/controle.py
```

Le premier outil recompose **Fanils/Scenes/Mont-V38.blend** et **Tournage/Traverse-Tournage.blend** depuis les blocs V38 et V19 de GitHub. Il lit les blocs locaux lorsqu’ils sont disponibles. Il vérifie les empreintes et préserve les fichiers existants différents. L’option `--verifier` contrôle les sources sans enregistrer de scène. Garder les deux répertoires au même niveau. Ouvrir le master avec Blender 4.5 LTS. Le second outil contrôle les éléments du ZIP avec Python 3.11 ou ultérieur. L’option `--images` nécessite aussi FFmpeg et FFprobe.

## Refaire les rendus

Les dix images proviennent de Blender 4.5.17 LTS, Cycles et OptiX sur une RTX 4090. Les vues de référence V37 mesurent 3 000 × 2 000 pixels à 26 échantillons maximum. Les six vues V38 mesurent 3 840 × 2 560 pixels à 48 échantillons maximum. Le débruitage est activé. Quatre paires reprennent les mêmes paramètres de caméra, de soleil, de monde et d’exposition. Les deux vues au soleil bas servent à examiner les matériaux sous lumière chaude. Le niveau d’eau est abaissé de 2,16 m pour ces prises de vue uniquement. Il reste inchangé dans le master animé.

Pour reproduire le calcul depuis la V37 sur GPU, partir d’un répertoire vide avec Python 3.11, bpy 4.5.17 et NumPy. Utiliser le chemin absolu du dossier Fanils extrait dans la variable `FANILS`. Les programmes ci-dessous écrivent dans le répertoire courant. Le premier reconstitue la V37 et sa bibliothèque à partir du commit source. L’outil de prise de vue applique la V38 en mémoire pour les images nommées Logis.

```sh
python3 "$FANILS/Atelier/charger.py"
python3 "$FANILS/Atelier/photographier.py" Avant37 3000 26 Arrivee Arc Retour Aile
python3 "$FANILS/Atelier/photographier.py" Logis 3840 48 Arc Arrivee Couchant Retour Aile Ardoise
```

Les réglages de chaque prise sont dans **Mesures**. Le champ `modele` identifie la scène V37 chargée avant application de la reprise en mémoire. **Scenes/MASTER.sha256** identifie quant à lui le fichier V38 sauvegardé et sa bibliothèque. Le générateur [assembler.py](Atelier/assembler.py) prend en arguments le master V37 source et le chemin inédit de destination, avec la même position relative de la bibliothèque. Il rouvre le résultat, vérifie les images et l’animation à neuf instants, compare les coordonnées de 89 maillages témoins et renouvelle le rapport dans **Mesures/master.json**. Le carnet utilise ReportLab, FFmpeg, Open Sans et Liberation Serif.

## Sources et droits

- © IGN, [LiDAR HD](Droits/IGN.md), mission 25LHDEE du 4 mars 2026, dalle 0367_6847, édition du 20 novembre 2026, Licence Ouverte 2.0. L’extrait **Mesures/Fanils.npz** contient des coordonnées réduites en centimètres, la classe et la bande. [nuage.py](Atelier/nuage.py) lit la dalle d’origine avec laspy et lazrs.
- Drones-Center pour le Centre des monuments nationaux, *Le Mont Saint Michel*, 2022, CC BY 4.0. Géométrie recalée, projetée et étudiée pour situer les masses et les ouvertures. Voir les [crédits du modèle](Droits/Credits-modele.md).
- Vues de la grève fournies au projet, Google, mai 2014, et Harry Sullivan, octobre 2018. Photographies complémentaires du [fonds des Fanils](https://github.com/bdubois-builds/mont-saint-michel-3d/blob/e607a2d19188b58830a0ae00544c5be3b27a508e/Traverse/References/par-zone/remparts/enceinte-fanils/manifest.csv). Ces photographies ne sont ni redistribuées ni projetées sur les maillages.
- [Droits des travaux en cours](DROITS.md) · [Crédits de la bibliothèque](Droits/Credits-V19.md) · [Licences](Droits/Licences-modele.md).
