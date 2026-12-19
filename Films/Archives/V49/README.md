# Mont-Saint-Michel · Les toits de la Merveille et de Saint-Pierre

**Étude V49** · [Carnet de restitution, 11 pages](Mont-V49.pdf) · [Extrait Blender autonome](Combles-V49.blend) · [Atelier complet et comparateur](Mont-V49-Atelier.zip)

[![La couverture du petit pignon sous la crête de pierre](Images/V49-Chatiere.jpg)](Images/V49-Cloitre.jpg)

## Regarder les raccords

- Au [cloître](Images/V49-Cloitre.jpg), suivre le faîte derrière les six arcades. Le pignon dépasse de nouveau les deux versants. La [chatière et la crête](Images/V49-Chatiere.jpg) ont leur propre relief.
- Au [réfectoire](Images/V49-Refectoire.jpg), regarder le [faîtage](Images/V49-Faitiere.jpg), puis le [chéneau sud](Images/V49-Egout.jpg). La coupe de la page 8 explique l'ajustement du lambris. Les appuis et toutes les altitudes des bois restent en place. Au-dessus de 85,06 m NGF, les flancs se resserrent de 45,34 cm au maximum. Les 69 654 sommets contrôlés gardent au moins 4,76 cm de jeu avec le support modélisé.
- À [Saint-Pierre](Images/V49-Saint-Pierre.jpg), les trois pans du bas-côté rejoignent la [croupe près du porche](Images/V49-Croupe.jpg). Le terrain qui traversait la couverture est en retrait. L'escalier et le mur de la sente restent en place.

Extraire le ZIP et ouvrir **Comparer.html** dans un navigateur pour faire glisser la séparation entre les deux rendus. Les sept cadrages sont identiques entre les versions. Cliquer sur les 22 repères pour retrouver l'objet touché et ses coordonnées dans chaque scène. Neuf paires de cartes indiquent les surfaces qui utilisent encore les matériaux photographiques historiques. Les vues Cycles cadrent une sélection de la scène. Les éléments au loin peuvent manquer.

Dans Blender 4.5, ouvrir **Combles-V49.blend** pour examiner les sept pans, les 25 097 ardoises en relief et leurs raccords. L'extrait contient les treize nouveaux objets, leur contexte immédiat, sept caméras et vingt images intégrées. Les anciennes faces concurrentes sont masquées dans la scène complète. Pour retrouver l'état antérieur, ouvrir la [V48](../V48/) séparément.

## Comparer au relief

Écart vertical médian absolu aux premiers retours LiDAR IGN, aux mêmes emplacements dans les deux scènes complètes. La dernière colonne donne le seuil sous lequel se trouvent 90 % des écarts absolus en V49.

| Secteur | Points | V48 | V49 | 90e centile V49 |
|---|---:|---:|---:|---:|
| Petit pignon du cloître | 120 | 120,9 cm | 6,8 cm | 19,1 cm |
| Réfectoire | 2 708 | 57,2 cm | 6,0 cm | 13,3 cm |
| Aile de Saint-Pierre | 164 | 59,3 cm | 4,8 cm | 13,4 cm |

Les 2 992 rayons verticaux rencontrent les nouveaux ouvrages. Le nuage a aussi servi au réglage. Ces chiffres décrivent l'ajustement obtenu. Deux retours très bas au cloître sont conservés, avec un écart extrême de 23,36 m. Les [points individuels](Mesures/points.csv), les [résultats par bande](Mesures/ecarts.json) et les [contrôles du berceau](Mesures/berceau.json) permettent de refaire la lecture. Les 2 304 positions de caméra enregistrées restent à 17,37 m au moins des ajouts.

Le détail des rives, les pureaux, les chéneaux et l'enveloppe intérieure des bois sont des hypothèses. En vue verticale, la surface de la Merveille encore repérée par son ancienne matière passe de 4 784 à 4 593 pixels. Sur les neuf vues et les cinq familles réunies, le total passe de 148 970 à 149 205 pixels. Des parties en retrait redeviennent visibles avec les couvertures abaissées. Reste à contrôler la terrasse ouest, la nef principale de Saint-Pierre, le chœur de l'abbatiale et les retours des tribunes.

## Reprendre la scène du Mont

Depuis un dossier de travail du SSD disposant de 2 Go libres, lancer [telecharger.py](telecharger.py) avec Python 3.9 ou ultérieur. L'option de vérification contrôle les empreintes sans assembler les fichiers.

```sh
python3 telecharger.py --verifier
python3 telecharger.py
```

Conserver **Combles/Scenes/Mont-V49.blend** et **Tournage/Traverse-Tournage.blend** avec leurs chemins relatifs. Le ZIP de travail comprend l'extrait autonome, les images, le comparateur, les mesures et les programmes. La scène complète se récupère par le script. Voir la [notice de reconstruction](Atelier/NOTICE.md), les [empreintes des fichiers](SHA256SUMS) et celle du [ZIP](Mont-V49-Atelier.zip.sha256).

[Six photographies de référence et crédits](Droits/Combles.md) · [© IGN, LiDAR HD 0367-6847, Licence Ouverte 2.0](Droits/IGN.md) · [Conditions de consultation et droits antérieurs](DROITS.md)

