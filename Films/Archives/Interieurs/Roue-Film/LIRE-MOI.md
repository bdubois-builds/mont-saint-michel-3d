# La salle de la Roue • La Traversée

Cette séquence autonome met en scène le treuil du Saut-Gaultier au Mont-Saint-Michel. Le mécanisme est à l’arrêt. Les trois mouvements de caméra occupent 15 secondes à 24 images par seconde. Les deux versions sont sans son et sans bande noire ajoutée. Le montage V21 reste intact.

## Lire et monter

- **Roue-15s.mp4** est la copie de lecture H.264, 1 920 × 804, 8 bits.
- **Roue-Master-10bits.mp4** est la sortie HEVC Main 10, 2 560 × 1 072, BT.709. Elle contient les 360 images de la séquence. La première image de chaque plan est une image clé.
- **Roue-15s.blend** ouvre la scène animée dans Blender 4.5 LTS. Les matériaux, le décor et les caméras sont intégrés. La seconde scène propose les douze caméras fixes. La version de référence de la salle demeure dans le dossier Roue.
- **Photographies** contient trois rendus Cycles en haute résolution. Ils ont été calculés séparément avec les caméras fixes 01, 03 et 12. Le carnet PDF reprend des images du film et deux détails de contrôle.
  
| Durée dans le film | Images Blender | Sujet | Distance parcourue |
| --- | --- | --- | --- |
| De 0 à 6 s | 1 à 144 | La montée vers le tambour le long de la fosse | 1,63 m |
| De 6 à 10 s | 145 à 240 | Les trois torons du câble de chanvre | 0,61 m |
| De 10 à 15 s | 241 à 360 | Le revers du treuil derrière la grille | 1,42 m |

## Prise de vues

Le film est issu du modèle de la salle de la Roue, restitué d’après les photographies 040 à 047 et les plans de Corroyer. Les dimensions représentent la maquette, avec les limites décrites dans le carnet architectural initial. Le point de vue, la répartition du jour et les sources d’appoint sont des choix de tournage.

Le premier essai présentait un triangle clair sur l’intrados de l’arche gauche. Le bas d’un panneau lumineux traversait le parement. Les panneaux ont été redimensionnés ou déplacés dans la copie de tournage. Les réflexions et la transmission des panneaux techniques sont désactivées. Les 22 émetteurs de surface ont fait l’objet de sondages en deux directions. Les deux projecteurs ponctuels complètent l’éclairage.

Le câble est subdivisé, avec une texture orientée en sens inverse du câblage, et 17 700 courtes fibres en courbes 3D. La mise au point du 53,5 mm à f/4,75 suit la profondeur du chanvre. La durée d’ouverture vaut 0,418 image sur les deux plans larges et 0,247 sur le détail. Chaque coupe utilise une seule caméra pendant toute la durée d’exposition.

Le calcul Cycles a utilisé Blender 4.5.17 LTS et deux GPU RTX PRO 6000 Blackwell sur RunPod. L’échantillonnage est adaptatif, avec un maximum de 96 échantillons pour le film, une graine fixe et le débruitage OptiX. Les trois images fixes vont jusqu’à 256 échantillons. Le montage part des images AgX 16 bits et applique une base commune et deux corrections fixes des tons moyens pour le câble et le revers, une légère diffusion des hautes lumières et une atténuation des bords avant encodage. F12 montre l’image Cycles avant cet étalonnage. Les vidéos ont été rendues à raison d’une prise 3D par image, sans interpolation.

## Vérifier

Les relevés de calcul figurent dans Prises.csv. Le fichier Mesures.csv porte sur les images avant encodage, à la résolution de contrôle. Point.csv consigne les sondages du câble. Optique.txt porte sur le modèle et Controle.txt sur les deux fichiers vidéo après décodage. Stabilite.csv compare la luminance de points du décor reprojetés entre deux vues, en excluant les deux coupes et les points occultés. Les mesures ne couvrent pas tous les pixels du champ.

## Reproduire sur une autre machine

Le fichier Blender est autonome. Pour relancer le calcul par lots, utiliser un dossier de travail vide contenant une copie du fichier et les scripts. Prévoir de l’espace pour les images sources, environ 6 Go. Les dépendances sont Python 3.11, bpy 4.5.17, NumPy 1.26.4, OpenCV 4.11, FFmpeg avec x265 et x264, et ffprobe. Les commandes suivantes utilisent deux cartes OptiX. Pour une seule carte, passer 1 à images.sh.

    bash images.sh 2
    python monter.py
    bash projection.sh
    python verifier.py
    python mise_au_point.py
    python reperes.py
    python stabilite.py
    python fixes.py

Les fichiers .ok permettent de reprendre un calcul interrompu dans le même dossier. En cas de modification de la scène, utiliser un autre dossier. Le script plateau.py sert uniquement à reconstruire la copie de tournage depuis la salle de référence placée dans ../Roue/Salle-de-la-Roue.blend. Il réécrit Roue-15s.blend.

Projet Mont-Saint-Michel 3D, bdubois-builds • La Traversée. Modèle et rendus originaux sous CC BY 4.0 dans la limite des droits détenus. Scripts sous GPL-3.0-or-later. Références et licences du modèle dans le dossier Roue.
