# -*- coding: utf-8 -*-
# Pointeurs vers l'existant du depot + notes LiDAR par partie
BM='Traverse/References/photos/benchmark/vues-360/'
FX='Traverse/References/photos/benchmark/fixes/'
BENCH={
 'abbaye/exterieur/chevet-arcs-boutants':[BM+'orbite_045.jpg',BM+'orbite_068.jpg',BM+'orbite_090.jpg',BM+'orbite_113.jpg'],
 'abbaye/exterieur/fleche-tour-croisee':[FX+'17_clocher_face-sud-rapprochee.jpg',FX+'17_clocher_elevation-ouest.jpg',FX+'17_clocher_registre-inferieur_depuis-sud-ouest.jpg'],
 'abbaye/exterieur/tourelle-escalier':[BM+'orbite_203.jpg',BM+'orbite_225.jpg',BM+'mur-tour/01_bras-sud_depuis-sud-ouest_fleche-064.jpg'],
 'abbaye/exterieur/transept-sud':[BM+'mur-tour/triptyque_sud_065.jpg',BM+'mur-tour/triptyque_sud-ouest_rapproche_064.jpg',BM+'mur-tour/03_bras-sud_vue-haute-sud-est_fleche-074.jpg'],
 'abbaye/exterieur/transept-nord':[BM+'mur-tour/04_bras-nord_vue-haute-nord-ouest_fleche-081.jpg',BM+'mur-tour/triptyque_nord-est_081.jpg',BM+'mur-tour/triptyque_nord_cloitre_033.jpg'],
 'abbaye/exterieur/pignon-nord':[BM+'orbite_000.jpg',BM+'orbite_315.jpg',BM+'orbite_338.jpg'],
 'abbaye/exterieur/nef-flancs':[BM+'orbite_135.jpg',BM+'orbite_293.jpg',BM+'orbite_023.jpg'],
 'abbaye/exterieur/facade-ouest-terrasse':[BM+'orbite_248.jpg',BM+'orbite_270.jpg'],
 'abbaye/exterieur/merveille-faces':[BM+'basse_nord_baie.jpg',BM+'basse_sud_rocher.jpg',BM+'orbite_338.jpg'],
 'abbaye/exterieur/toitures-vues-hautes':[BM+'haute_sud-ouest_045.jpg',BM+'00_planche-contact_orbite.jpg'],
 'abbaye/interieur/cloitre':[FX+'18-19_cloitre_verification-sans-modification.jpg'],
}
RUE='branche rue-fidelite-photos : Traverse/Construction/Rue/zones/%s/RAPPORT.md et Traverse/Controle/Rue/%s'
RUEB={
 'village/grande-rue':[('haut','haut-photo-avant-apres.jpg'),('maisons','maisons-avant-apres.jpg')],
 'village/maisons-remarquables':[('maisons','maisons-avant-apres.jpg')],
 'village/ruelles-escaliers':[('venelles','venelles-avant-apres.jpg')],
 'village/toits-du-bourg':[('silhouette','silhouette-photo-avant-apres.jpg')],
 'portes-chatelet-grand-degre/avancee-boulevard':[('entree','entree-photo-avant-apres.jpg'),('avancee','avancee-avant-apres.jpg')],
 'portes-chatelet-grand-degre/porte-du-roy':[('entree','entree-photo-avant-apres.jpg')],
 'remparts/chemin-de-ronde':[('remparts','remparts-photo-avant-apres.jpg')],
 'remparts/tour-du-nord':[('remparts','remparts-photo-avant-apres.jpg')],
 'remparts/enceinte-fanils':[('fanils','fanils-avant-apres.jpg'),('ouest','ouest-avant-apres.jpg')],
 'remparts/tour-gabriel':[('ouest','ouest-avant-apres.jpg')],
 'abbaye/interieur/grande-roue-poulain':[('poulain','poulain-avant-apres.jpg')],
 'abbaye/exterieur/facade-ouest-terrasse':[('abbaye','integration-controle.jpg')],
}
LIDAR_GEN="Tuile IGN LiDAR HD 0367_6847 (COPC LAZ, 14,79 M de points, fichier créé le 28/11/2026, mission 25LHDEE ; Licence Ouverte 2.0), classes sol / bâti / végétation / eau. Sur le Mont : ~25 à 40 pts/m² sur les toits, ~1 à 2 pts/m² sur les murs verticaux. Voir INDEX.md."
LIDAR={
 'abbaye/exterieur/pignon-nord':("PARTIEL — la forme oui, le détail non",
  "Toits, rampants et sommet du pignon bien captés (27 pts/m²) : le profil du pignon et du bras nord se lit sur l'élévation vue du nord. Faces verticales : ~1,1 pt/m² sur le mur du pignon proprement dit (310 points pour ~280 m²) ; 13 % des points bâti de la zone sont des faces verticales : ni rose ni remplage. Sommet du bras nord ≈ 102,05 m NGF (points bâti), pointes jusqu'à 104,9 m ; le faîtage du modèle est à 99,90 m (README 360°) : à comparer avec la figure. La partie nord est cachée en partie derrière les toits de la Merveille (zones noires = pas de retour)."),
 'abbaye/exterieur/transept-nord':("PARTIEL — mêmes données que le pignon nord","Voir pignon-nord : gabarit, hauteurs d'égout et de faîtage lisibles, pas de détail de façade."),
 'abbaye/exterieur/nef-flancs':("PARTIEL — côté nord surtout",
  "Flanc nord de la nef (côté cloître) : 25 pts/m² sur les toits, 7,8 % de points de faces verticales seulement, murs en partie cachés par les toits du cloître. Utile pour les altitudes d'égout, la position des contreforts et la hauteur des murs ; pas pour les baies."),
 'abbaye/exterieur/merveille-faces':("BON pour le gabarit, aucun pour le détail",
  "La mieux couverte des lacunes : ~40 pts/m² sur la zone, ~2,1 pts/m² sur le mur nord (5 345 points verticaux pour ~2 600 m²). La coupe nord-sud montre le profil exact du mur et des contreforts depuis le toit (~92,8 m NGF) jusqu'au rocher (~50 m) puis la pente du rocher. Fenêtres, arcs et textures non lisibles."),
 'abbaye/exterieur/tourelle-escalier':("PARTIEL — empreinte et hauteur seulement",
  "Un cercle distinct (Ø ≈ 3-4 m) apparaît en vue de dessus vers (−2,5 ; −12) dans le repère Blender, sommet à 103,6 m NGF (cône). Candidat probable de la tourelle (à confirmer avec la photo clocher sud-ouest) : positions, diamètre et hauteur exploitables ; ~0,5 pt/m² sur le fût donc ni escalier ni fenêtres."),
 'site/bois-nord-rochers':("BON — c'est la meilleure source du versant nord",
  "Versant nord (240 × 125 m) : 1,07 M de points dont 356 k de sol (le LiDAR traverse la canopée), 461 k de végétation haute, 81 k de bâti. On obtient un modèle de terrain fiable du rocher et la hauteur/position des arbres (canopée), donc de quoi poser le bois de l'abbaye et la falaise (pente moyenne ~45° de 70 m à 5 m NGF sur la coupe). Les falaises très raides sont mal échantillonnées."),
 'remparts/tour-de-la-liberte':("PARTIEL — plan et hauteur au sommet",
  "Plan des toits/terrasses et hauteur au sommet (~25,9 m NGF) lisibles, 18 pts/m² ; faces verticales 6,1 % ; la tour est enchâssée dans les maisons : pas d'élévation propre."),
 'remparts/tour-basse':("PARTIEL — plan et hauteur au sommet","Sommet ~24,5 m NGF, 23 pts/m², 7,5 % de faces verticales."),
 'remparts/tour-du-roi':("PARTIEL — le plus pauvre des trois","Sommet ~26,2 m NGF mais seulement ~12 pts/m² et seulement 3,6 % de faces verticales (peu de bâti dans l'emprise) ; forme générale seulement."),
 'remparts/tour-denis':("AUCUN — la tour n'existe plus",
  "Tour Denis : édifiée vers 1479, démolie en 1732 ; ses fondations sont ~1,50 m sous la grève (Inrap, fouille 2011). Rien à voir au LiDAR ni sur les photos actuelles ; à ne pas modéliser sauf choix de restitution."),
 'village/grande-rue':("PARTIEL — volumes et toits, pas les étages",
  "Zone côté est de la Grande Rue : 23 pts/m², 81 k points bâti ; le sol de la rue est vu à 100 % des 18 points de contrôle (sol classé). Les toitures (lignes d'égout et de faîtage, emprises) donnent la hauteur totale de chaque maison ; faces verticales 6,8 % seulement et masquées par l'étroitesse de la rue : pas de niveaux ni de fenêtres. Les étages restent à déduire des photos."),
 'village/ruelles-escaliers':("PARTIEL — ruelles ouvertes oui, ruelles couvertes non",
  "Sol classé visible sur 80-100 % des points de contrôle de l'escalier de la Poste, de la ruelle des Cocus (80 %, mais ~8 pts), du Grand Degré (80 %) et de l'escalier du Gué (78 %) ; seulement 25-31 % le long du Chemin de Ronde abbatial et du Chemin des Remparts (passages couverts ou sous arbres). Altitude de la pente exploitable, marches individuelles non."),
 'remparts/tour-de-la-reine':("NON ÉVALUÉ","Aucune entrée « Tour de la Reine » dans OpenStreetMap : tour non localisée dans le nuage. À situer d'abord grâce aux photos et au plan, ensuite lire le LiDAR avec les mêmes outils."),
 'remparts/tour-de-l-arcade':("PARTIEL — hauteur seulement","Sommet ≈ 21,8 m NGF ; pas de figure dédiée (mêmes limites que les tours Liberté et Basse)."),
 'site/vues-aeriennes':("—","Vue d'ensemble du LiDAR : voir lidar/overview_topdown.png (surface max 0,5 m, 500 × 500 m autour du Mont)."),
}
