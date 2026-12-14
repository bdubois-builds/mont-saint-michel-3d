# Logis abbatiaux · arcatures sud

La capture drone 8 et les photos 040 et 070 de la série « abbaye-exterieur-divers » montrent quatre grands arcs sur le corps oriental des logis. La vue 040 prise depuis le sud-est distingue les deux travées aveugles aux extrémités, les deux baies géminées centrales et la rangée de cinq fenêtres au-dessus. La vue 070, de l'autre côté, montre également deux arcatures près de la tourelle du corps central. Les photos 064 et 070 permettent de distinguer ce bâtiment du Saut-Gaultier voisin.

Le script initial Marche/scripts/logis.py disposait de petites fenêtres contre deux murs plans. Le correctif reprend uniquement « Logis abbatiaux • front méridional ». Il conserve les axes de façade définis par les coupes du relevé.

- Le corps oriental reçoit quatre arcs brisés de 47,5 cm de profondeur. Les deux travées médianes abritent chacune une paire de lancettes avec traverse, fers et verre sombre. Les deux autres gardent un fond maçonné. Les trois contreforts s'arrêtent sous les arcatures. Les cinq fenêtres du dernier étage restent à leur emplacement.
- Le retour central reçoit deux arcs brisés de 54 cm de profondeur avec une fenêtre simple sous chaque arc. Les trois fenêtres de l'étage inférieur concernées par la reprise sont recalées sur les baies du dessus.
- Les tableaux, claveaux et appuis sont en volume. Les parements reprennent l'échelle et l'origine de projection des textures du mur existant. Le verre est celui du logis, sans émission. Les dimensions des profils, les profondeurs et la division des vitrages sont estimées d'après les vues disponibles. Aucun intérieur habitable n'est modélisé derrière ces ouvertures.

## Contrôles sur chargement partiel

Les 457 pièces ajoutées en volume ont 7 206 arêtes toutes partagées par deux faces d'orientation cohérente. Dix plans de façade complètent la découpe des anciens murs. La validation du maillage ne demande aucune réparation et aucun UV aplati n'est signalé. Le script reste sans effet à la seconde application.

Un point par vitrage a été testé depuis quatre directions, perpendiculairement à la façade, depuis la caméra de la vue 08, depuis la vue rapprochée du corps concerné et depuis la vue oblique commune. Les 36 rayons atteignent le vitrage prévu sur le sous-ensemble du logis, du Châtelet et des murailles voisines. Une arête du retour à l'intérieur de la maçonnerie a été reculée pour dégager le fond de la première travée aveugle.

Les 792 échantillons des parcours voisins du fichier Traverse/scripts/parcours.json, contrôlés à cinq hauteurs entre 0 et 2,10 m, restent à plus de 23,9 m des nouvelles pièces hautes. Ce contrôle concerne les parcours documentés dans ce secteur. L'escalier, les arcs du Saut-Gaultier et le portail n'ont pas été modifiés.
