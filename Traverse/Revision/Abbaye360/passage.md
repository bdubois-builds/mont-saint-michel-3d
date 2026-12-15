# Passage du Saut-Gaultier, fenêtre du bas-côté sud

## Localisation du défaut

Sur la vue **Passage** de 640 × 427 pixels, à gauche derrière le parapet, le sommet sombre d’une fenêtre surmonte un vitrage clair tronqué. Des rayons lancés depuis [la caméra de 22 mm](vues.py) à l’abscisse 65 pixels identifient trois surfaces successives.

| Ordonnée sur l’image | Première surface atteinte |
|---|---|
| 160 à 180 pixels | Relevé extérieur « Abbatiale » |
| 190 et 200 pixels | Relevé « Tribunes et bâtiments monastiques » |
| 210 à 240 pixels | Vitrage du bas-côté sud de la nef |

La partie haute provenait de la photographie inscrite dans les textures du relevé. Celui-ci s’interrompait vers 4,25 m au-dessus du sol de la nef. La fenêtre construite derrière restait visible uniquement au-dessous. Son axe est à −26,7125 m dans le repère longitudinal de la nef, loin du transept. Les deux bras du transept sont restés intacts.

## Raccord

Exécuter [passage.appliquer()](passage.py) après [baies.appliquer()](baies.py). La découpe locale suit le plein cintre de la fenêtre existante sur les deux fragments de relevé. Le tableau de pierre relie le nu extérieur du relevé et le mur construit. Il réutilise la géométrie des voussoirs et les matériaux de granit et de chaux de [la nef](../../Construction/pierre.py). Les deux jambages et l’appui ferment les retours. Le module conserve le vitrage, ses fers, l’ébrasement intérieur et les autres fenêtres. Le rayon du dégagement de 96,9 cm et la profondeur du tableau de 50,8 cm ont été déterminés sur la maquette. Ce sont des dimensions de raccord, sans mesure directe sur le monument.

## Contrôles sur les objets extraits

Des sondes perpendiculaires à la vitre, espacées de 4 cm et dirigées vers l’extérieur, mesurent les occultations par chaque relevé. Les valeurs avant la découpe locale incluent déjà le traitement général des baies.

| Relevé | Sondes | Contacts avant | Contacts après |
|---|---:|---:|---:|
| Abbatiale | 4 577 | 1 228 | 0 |
| Tribunes et bâtiments monastiques | 4 577 | 617 | 0 |

La projection depuis la caméra **Passage** montre une seule ouverture continue, avec les fers et les deux tableaux visibles. Le nouvel encadrement compte 698 faces, sans arête libre ni face de moins de 10⁻⁸ m². Un second passage ne crée aucun doublon.

Sur les 272 483 triangles testés hors de la zone locale, les coordonnées des sommets et leurs valeurs dans les deux jeux UV restent identiques. Les effectifs des masques « Chœur » et « Versant » sont inchangés. Le test porte sur les maillages et sur la visibilité géométrique de cette baie. Les reflets du verre et les variations de couleur de la pierre se jugent sur le rendu complet.

## Contrôle à hauteur de marche et depuis la nef

La vérification de la scène complète a révélé un surplomb de l’appui sur 56 positions de la montée. La partie basse des jambages et l’appui sont encastrés de 17,4 cm, avec un raccord progressif au nu extérieur au-dessus du passage. Les 56 positions passent le nouveau contrôle. À la découpe du relevé, une languette de 0,35 mm² s’est retrouvée sur une seule ligne dans le dépliage UV. Le décalage d’un point de 0,000001 en coordonnées de texture rétablit son aire.

Plus loin, le lit de chaux de la porte sud montait à 2,43 m dans deux vitrages commençant à 1,72 m. Il s’arrête à 1,697 m. Le trumeau en granite empiétait de 41 mm sur une troisième vitre, au-dessus de la porte. La tête du trumeau est ramenée de 3,687 m à 3,644 m. Le test sur l’objet complet du portail ne relève plus de contact sur les 105 192 sondes. Aux quatre emplacements contrôlés de la vue ArcadeSud, le rayon atteint désormais le verre.
