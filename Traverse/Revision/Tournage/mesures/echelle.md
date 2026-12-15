# Échelle et appuis avant tournage

Mesures sur les maillages de Traverse-Passages, en coordonnées monde. Les dimensions correspondent à la scène, sans prétendre à un relevé architectural.

## Palier du Grand Degré

Les photos 1189 et 1190 montrent un banc à soubassement plein au pied du mur. Dans la maquette, les deux bancs implantés sur le talus avaient des pieds distincts et jusqu'à 38 cm de vide sous certaines parties de ces pieds. Les deux instances d'origine restent masquées dans la scène. Quatre dalles sur une assise maçonnée suivent désormais le terrain et le ressaut du pavage. L'extrémité de la deuxième assise dégage la corbeille.

Les hauteurs de façade atteignent 45,7 à 49,4 cm sur 68 sondages du relief et de la chaussée de base. Les pavés individuels peuvent en retrancher 1 à 2 cm. Le contrôle local des 2 173 positions de la grille de circulation au pas de 8 cm ne montre aucun obstacle ajouté. La division des dalles et leur implantation restent interprétées.

## Intérieurs et rue

- Auberge Saint-Pierre. Les 20 chaises mesurent 97,9 cm dossier compris, les six tables 76,1 cm. Les 104 pieds ont chacun un point de contact à 2,4 mm au plus de la pierre. Sur 976 sondages, 25 passent dans un joint ou hors d'une dalle.
- Fournil. Sur 98 objets sondés, un croissant et deux brioches sont empilés. Deux pains au levain et deux pains de campagne ont été descendus séparément de 13,5 à 19,3 mm. Les douze baguettes en contact dans la panière ont été abaissées ensemble de 8 mm. Le jeu minimal mesuré après ajustement est inférieur à 0,01 mm pour chacun des cinq lots. Les deux jeux négatifs de 18 mm sur des objets composites correspondent à la limite de départ du rayon. Ils ne permettent pas de déduire une pénétration réelle de cette profondeur.
- Abbatiale. Les 56 bancs sans dossier mesurent 45,7 cm de haut et les quatre bancs du chœur 102,4 cm avec dossier.
- Rue. Les 15 lanternes mesurées font de 95 à 100 cm, support compris.

## Reproduction

Dans un processus Python vierge avec bpy 4.5, lancer `python echelle.py Traverse-Passages.blend echelle.json`. Le rapport porte sur les objets d'origine. Il emploie les maillages de base et des rayons verticaux. Un contact entre produits indique un recouvrement géométrique, sans simulation physique. Les modules `bancs.appliquer()` et `fournil.appliquer()` s'utilisent une fois dans la scène source ouverte, avec le répertoire atelier accessible aux imports. Les deux retournent les mesures après intervention.
