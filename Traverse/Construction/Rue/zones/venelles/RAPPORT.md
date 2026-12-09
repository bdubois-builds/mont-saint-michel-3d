# Zone `venelles` : ruelles du bourg ouest et abords de l'église Saint-Pierre

**Vues.** 18 positions prises sur les parcours du projet (Panoramax ne couvre presque pas ces passages ; les photos géolocalisées sur la ruelle de l'Église montrent en fait la Grande Rue). Ruelle de l'Église (e1-e3), cimetière (c1-c4), parvis (p1-p3, j1), ruelle des Cocus (k1-k2), venelle de Mal Clos (m1), escalier de la Poste (q1-q2), Truie qui File (t1), Monteux (n1). Rendus : `rendus/avant/`, `rendus/apres/` (fish 17,7 sauf e3, c3, j1).
**Inventaire vérifié d'abord.** Le cimetière est déjà riche (959 pièces : dalles, stèles, croix de granit et de fer, fleurs, grille) ; le parvis a ses marches et son portail rouge, conformes à la photo Panoramax n° 240. Pas de manque à combler là.

**Écarts retenus, par impact :**
1. La statue du parvis (« Jeanne d'Arc • évocation ») est un mannequin doré et cubique. Photos : figure en fonte ou bronze sombre, armure, épée, écu, sur un socle de granit. *Observé.*
2. La grande croix de granit du cimetière (fût, dé, degrés) manque, alors qu'elle domine les photos. *Observée ; emplacement (94,1 ; −21,0) et cotes interprétés*, choisis par sonde sur un sol libre (dénivelé de 0,20 m sur l'emprise).
3. Les volées marquées `handrail=yes` dans Parcours.json (Truie qui File : 8 et 7 marches ; Monteux : 52 et 21 marches) n'ont pas de main courante. *Tag mesuré par OSM ; côté et fixation interprétés* (au mur le plus proche, à 0,64-0,82 m).

**Construit** (`venelles.py`, collection « Venelles • habillage d'après photos ») :
- la croix : 4,0 m de haut, 112 triangles, en « Pierre taillée » du projet ;
- 4 mains courantes en fer peint (Ø 44 mm, à 0,9 m, pattes tous les 1,2 m), 3 932 triangles ;
- la statue (Tripo, 21 828 triangles, 1 instance) sur un socle refait aux cotes relevées de l'ancien. L'objet d'origine est masqué, pas supprimé.
UV en projection cubique pour que le grain du granit s'applique.

**Vérifié.** Essai à blanc sans erreur. Lignes `RUE` : chaque ouvrage a accroché son support. Rendus APRÈS aux mêmes positions : j1/p3 (statue), c2/c4 (croix), t1/n1 (mains courantes). Planche `rendus/venelles-avant-apres.jpg`.

**Écarté ou non traité.**
- 3 lanternes du kit sur l'escalier de la Poste (`lit=yes`) : une accrochait le rocher, et les deux autres n'apparaissaient dans aucune vue, donc rien de vérifiable. Retirées.
- Ruelle des Cocus (k1, k2) et bas de l'escalier de la Poste (q2) : rendus presque noirs. C'est surtout l'exposition fixe dans une fente de 0,4 m, la géométrie n'est pas en cause. À reprendre avec `expo` par vue.
- Végétation de crête du mur du parvis (photos 244, 249) : pas traitée.
- La « valériane » du kit commun n'a pas été posée.

**Sources consultées** (regardées seulement). Wikimedia Commons : Category:Cimetière_communal_(Le_Mont-Saint-Michel), Category:Statue_of_Jeanne_d'Arc_(Mont_Saint-Michel), fichiers « Cimetière du Mont-Saint-Michel 02 », « Mont Saint-Michel - Cimetière 01/02 », « Friedhof Mont-Saint-Michel 02 », « Cimetière communal (Le Mont-Saint-Michel, Manche, France) », « L'église paroissiale vue du cimetière », « Statue de Jeanne d'Arc à l'extérieur de l'église Saint-Pierre », « Le Mont-Saint-Michel 20171015 24 ». Office de tourisme (ot-montsaintmichel.com, extrait de recherche) : venelle du Guet = ruelle des Cocus. Bloquée : la catégorie Commons « Église Saint-Pierre du Mont-Saint-Michel » via WebFetch (permission non accordée).

**Coût.** Pod `pyrw9pr3xumrni` (RTX PRO 4500 Blackwell, 0,72 $/h), de 00 h 42 à 01 h 13 UTC (31 min), soit environ 0,37 $. Tripo : 1 génération sur 8 (tâche 01a2584d-6b5a-77ed-9bc7-49821776efa3), invite générique, sans nom ni personne réelle. Pod terminé, vérifié par get-pod.
