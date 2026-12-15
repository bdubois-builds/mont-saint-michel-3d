# Le promenoir des moines

## Ouvrir la salle

Ouvrir **Promenoir-des-moines.blend** dans Blender 4.5 LTS. Le fichier contient deux scènes et tous les matériaux. Il fonctionne sans fichiers externes. Le rendu de référence est celui de Cycles. La vue solide simplifie les matières et l’éclairage pour faciliter le travail.

- **Le Promenoir des moines** s’ouvre à hauteur du regard. F12 calcule la vue sélectionnée. Les douze caméras fixes figurent dans « 10 • Prises de vue ». Sélectionner une caméra, puis appuyer sur Ctrl + 0 du pavé numérique pour en changer. La résolution de la scène est de 2 400 × 1 500 avec 256 échantillons maximum.
- **Promenoir • Parcours 15 s** se choisit dans le menu Scène de la barre supérieure. L’animation est réglée sur 360 images à 24 images par seconde, au format du film, 2 560 × 1 072. La barre d’espace lance la lecture de travail. Les trois marqueurs changent de caméra aux images 1, 145 et 241. Les deux scènes partagent les maillages et les matières.
- **Carnet-du-promenoir.pdf** présente la salle, les cotes du modèle, cinq comparaisons photographiques et les premières et dernières images de chaque mouvement.

Le dossier **Rendus** contient huit vues de la nouvelle salle. Les vues 01, 02 et 09 sont calculées à 1 280 × 800 avec 14 échantillons. Les vues 04, 06, 07, 10 et 11 sont à 896 × 560 avec 10 échantillons. Les six images du dossier **Cadrages** sont des essais à 640 × 268, avec 6 échantillons. Ces images proviennent de Blender Cycles avec débruitage. La séquence complète reste à rendre et à monter. Aucun son ni fichier vidéo n’est inclus.

| Mouvement | Images | Durée | Intention |
|---|---|---|---|
| La nef du nord | 1 à 144 | 6 s | Avancée vers les arcades et les taches de lumière sur les dalles |
| La corbeille | 145 à 240 | 4 s | Rotation autour de la troisième colonne, de l’astragale au départ des ogives |
| Des ocres à la lumière | 241 à 360 | 5 s | Passage le long de la grille vers les portes jumelles |

## Géométrie et lumière

Le plan s’appuie sur les figures 16, 35 et 55 d’Édouard Corroyer, [Description de l’abbaye du Mont-Saint-Michel et de ses abords, 1877](https://archive.org/details/descriptiondelab00corr). La figure 16 repère l’ancien cloître en F, la figure 35 précise ses travées et la figure 55 donne le profil d’une colonne. Dix photographies du projet ont servi à la comparaison. Le fichier **References.csv** donne les titres, les crédits et les liens d’origine.

La maquette mesure 26,80 m entre les deux extrémités de la double nef, pour 6,38 m de largeur courante. La largeur se réduit vers l’est. Les cinq colonnes libres supportent douze croisées réparties sur deux nefs. Le sommet des tailloirs est à 2,46 m et celui des voûtains à 5,045 m. Les ogives, les claveaux, les corbeilles, les trois retraits sud, les fers des baies, les bancs, les cordons, la grille et la trémie sont en volume.

Les quatre fenêtres nord ont un verre clair, une part de transmission directe et une faible réflexion. Les sources de lumière sont masquées dans les reflets et la transmission. Les dalles reçoivent une lumière oblique. Les éclairages ambrés se trouvent côté est. Les collections 08 et 09 séparent l’apport des baies des éclairages de visite. Le ciel est calculé par la scène. Il n’y a pas de panorama photographique au-delà du verre.

Les cotes proviennent d’une lecture à l’échelle des plans et des photographies. Les reliefs des chapiteaux, les états de surface, les menuiseries, les quatorze marches de la descente et la profondeur des retraits sont interprétés. La modélisation s’arrête au palier derrière la grille et aux retours de galeries. L’Aquilon complet et le couloir jusqu’aux Chevaliers restent à construire.

## Implantation dans le décor du film

**Implantation.blend** est un fichier de travail complémentaire qui situe les deux salles dans le décor du film. Il charge le promenoir et les deux fichiers de projet déjà présents dans l’espace de travail. Pour ouvrir ce raccord ailleurs, conserver l’organisation suivante.

    Promenoir/Implantation.blend
    Promenoir/Promenoir-des-moines.blend
    Chevaliers/Mont-et-Chevaliers.blend
    Tournage/Traverse-Tournage.blend

Les deux derniers fichiers ne sont pas dans l’archive de la nouvelle salle. Le fichier autonome suffit pour la prise de vue et le travail des matières. L’implantation sert à vérifier les volumes. L’enveloppe et la lumière du Mont y modifient l’éclairage des embrasures.

Le repère commun place l’origine du modèle à environ (−49,489 m, 1,535 m, 70,350 m), selon une orientation de 15,55° par rapport à l’axe X du décor. Une partie du soubassement du parvis empiétait sur l’angle ouest. Le raccord utilise une copie locale avec un retrait sur 58 sommets. Le fichier de tournage et la salle des Chevaliers d’origine sont inchangés. L’inventaire **Inventaire-3D.xlsx** actualise les étapes 13 et 14 dans une copie du classeur V21. Le trajet guidé de V21 reste inchangé.

## Contrôle et reproduction

**Controle.txt** donne les résultats après réouverture. Les 40 320 directions échantillonnées vérifient les intersections avec la salle depuis quatorze positions. Les contrôles du vitrage distinguent les carreaux de leurs montants. La vérification des 360 positions de caméra prend en compte les maillages après application des modificateurs.

Ces commandes se lancent depuis le dossier Promenoir avec Blender 4.5 LTS. La première reconstruit le modèle et les deux scènes. Travailler sur une copie pour conserver d’éventuelles retouches manuelles.

    blender -b --factory-startup --python-exit-code 1 -P Atelier/promenoir.py
    blender -b --factory-startup --python-exit-code 1 -P Atelier/controle.py
    blender -b --factory-startup --python-exit-code 1 -P Atelier/vues.py -- 1280 14 Rendus 1 9 2
    blender -b --factory-startup --python-exit-code 1 -P Atelier/vues.py -- 896 10 Rendus 10 4 7 11 6
    blender -b --factory-startup --python-exit-code 1 -P Atelier/moments.py
    blender -b --factory-startup --python-exit-code 1 -P Atelier/implantation.py
    blender -b --factory-startup --python-exit-code 1 -P Atelier/implantation.py -- --controle

Le script **Atelier/carnet.py** utilise Python, ReportLab, Noto Sans et Noto Serif ainsi que le dossier de photos du projet dans Mont-Saint-Michel/Traverse/References/par-zone.

## Crédits

Mont-Saint-Michel • La Traversée. Modèle, rendus et textes originaux sous [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.fr). Scripts sous GPL-3.0-or-later. Les photos du carnet sont de Dennis G. Jarvis, Ibex73, Ptyx, MARELBU et Jorge Láscar. Leurs licences respectives figurent dans le carnet et **References.csv**. Les crédits et conditions du décor lié sont repris dans **Credits-modele.md** et **Licences-modele.md**.
