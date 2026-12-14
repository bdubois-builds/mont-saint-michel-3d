# Le bras nord au-dessus du cloître

La capture 3 montre le revers uni sous les quatre lancettes et un raccord ouvert à droite. Le maître `Traverse-150-lancette.blend` comprend déjà le parement de 818 pierres et la porte de service. Les visuels du dossier `avant` repartent de ce maître. Le retrait résiduel se trouve **au pied du mur**, sous la cote 84,54 m. Au centre de la façade, à 84,39 m, la première surface se trouvait à 19,25 m dans le repère local, pour un nu du mur à 19,97 m.

Dans la série `Traverse/References/photos/previews/abbatiale-exterieur-fleche` du dépôt, la vue de face 033 montre les claveaux autour des sept jours, la mouluration de l’archivolte, le ressaut médian et deux conduites. Les obliques 026 et 030 et la sixième capture drone donnent la saillie de l’encadrement et les colonies de lichen clair du comble.

Le [script](transept.py) prolonge les assises jusqu’aux ardoises, rapporte des jambages et des arcs à deux centres sur les lancettes, des anneaux de claveaux sur les oculi, deux rouleaux arrondis sur le grand arc et un cadre autour du jour haut. Deux descentes en zinc suivent les contreforts. Les pierres du fond entre les baies et du pignon ont des nuances distinctes. La taille des claveaux, le profil des moulures, la cote des évacuations et la répartition des lichens sont des restitutions visuelles.

## Contrôles sur les objets extraits du maître

- Le nouveau maillage comporte 11 772 sommets et 8 971 faces. Ses 501 composants sont fermés et orientés, avec des volumes signés positifs et des aires UV non nulles. Une seconde application ne crée aucun doublon.
- Zéro intersection avec le verre ou les fers. Depuis six points de vue, 810 points du vitrage par vue, soit 4 860 rayons. Les 2 387 rayons qui atteignaient le vitrage directement sur les objets contrôlés restent libres après intervention.
- 408 sondes sur huit segments du pied de mur aboutissent sur les ardoises à une cote supérieure à celle des nouvelles semelles.

| Caméra | Œil en coordonnées monde | Cible | Focale sur capteur 36 mm |
|---|---|---|---|
| 03-haut | −8,586 / 26,975 / 85,85 | −5,084 / 19,583 / 88,8 | 26 mm |
| 22-pignon | −1,64 / 28,86 / 99 | −4,83 / 19,39 / 95 | 43,46 mm |
| 31-raccord | −15,42 / 23,364 / 85,4 | −8,33 / 18,756 / 86 | 26 mm |
