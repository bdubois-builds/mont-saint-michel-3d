# Vie des intérieurs : les six rez-de-chaussée ouverts (deuxième vague)

**Passage des films : rien de neuf n'a été posé dans la rue, ni dans le passage à moins de 2,6 m du sol.** Tout reste à l'intérieur des pièces.
Ces six pièces sont des **propositions scénographiques**. La façade, la porte et la largeur sur rue viennent de la maquette. Tout l'intérieur est interprété, y compris les compléments. La grille de marche n'est pas recalculée : on voit ces pièces depuis la rue, par la porte et les baies, ou par leurs caméras.

**Méthode.** `outils/sonder.py` a produit `sonde.json`, qui donne pour chaque pièce le mobilier (boîte monde, matériaux), les lumières et les caméras. Chaque pièce a été rendue AVANT depuis 2 caméras existantes et 1 vue de devanture ou de seuil, avec la première vague appliquée. `outils/plan.py` a fourni des vues de dessus quadrillées pour placer les objets. Le module `interieurs_existants.py` pose chaque objet par un rayon vertical, qui part sous les luminaires et s'arrête sur le premier plateau ou le premier sol. Quatre rayons au bord de l'objet contrôlent l'assise. Chaque pose est inscrite dans `rue-interieurs-existants.journal.json`, avec le support touché. Il y a eu deux passes : un premier rendu, une correction de 10 poses, puis un second rendu. Le mobilier d'origine n'est ni déplacé, ni masqué, ni découpé.

**Ajouts par pièce (39 objets, 2 lumières), dans la collection « Maisons ouvertes • vie des intérieurs » :**
- **Auberge Saint-Pierre (8).** Devant l'âtre : un chat endormi, un panier de bûches et une marmite de cuivre, posés sur les dalles. Sur deux tables : un pichet, deux bolées, une planche avec une miche.
- **Grès de la baie (5).** Un tour de potier et un panier de paille au sol, près des rangements. Sur le comptoir : un groupe de grès, une balance Roberval et une pile de papier de soie.
- **Maison des venelles (8).** Un plaid sur le canapé. Une corbeille à ouvrage sur le tapis. Des sabots sur le seuil. Des livres au pied de la bibliothèque. À côté de l'évier, un égouttoir avec son assiette. Un bougeoir sur la table de ferme et un bouquet de fleurs séchées sur le plan de travail. Une lumière d'appoint chaude de 6 W au-dessus de la table.
- **Le Fournil du Mont (8).** Deux sacs de farine devant le four. Une pelle à enfourner appuyée. Sur le plan de travail : une pile de bannetons, deux miches, une planche de pains variés (couronne, brioches, baguettes) et un torchon pendu au chant.
- **L'Atelier des Marées (5).** Des encres et un rouleau encreur sur l'établi. Deux piles de papier, une sur l'établi et une sur les cartonniers. Quatre feuilles vierges pincées sur le fil du séchoir. Des livres sur les cartonniers.
- **Le Cabinet de marine (5).** Un coffre de marin au pied du meuble à cartes, portant un globe et un sextant dans son coffret. Une glène de cordage et une lampe-tempête au sol. Une lumière d'appoint de 4 W.

**Caméras.** J'ai ajouté 18 caméras, 3 par pièce, dans « Photographies • intérieurs (compléments) ». `vues-interieurs-existants.json` reprend 18 caméras existantes et ces 18 nouvelles, chacune avec sa clé `expo` : 0,6 à l'intérieur, 0,17 sur la rue.

**Vérifié sur les rendus.** J'ai regardé les 36 vues AVANT et les 36 vues APRÈS (`rendus/avant`, `rendus/apres`, planche `rendus/interieurs-existants-avant-apres.jpg`). Les tailles sont réelles : une chaise d'assise 0,45 m sert de repère, une table fait 0,76 m. Les objets reposent sur leur support d'après le journal et les images. Aucune vue n'est brûlée ni bouchée. Corrections faites après la première passe :
- le porte-manteau s'était accroché au vantail de la porte ;
- la balance, l'égouttoir et le torchon étaient tombés au sol ;
- le globe et le sextant étaient au sol ;
- la lampe-tempête était posée sur le cadre d'une épure ;
- un bouquet n'avait trouvé aucun support.

**Tripo 3D.** 25 générations sur 25 (v3.5, 6 000 à 16 000 faces, textures 512 px). 24 GLB sont livrés dans `kit/`, 12 Mo en tout, chacun avec sa ligne dans `kit/origines.json`. Les droits restent à confirmer selon l'abonnement Tripo du propriétaire. Assiette, bolée, miche, livres et bouquet servent dans plusieurs pièces.

**Non traité, pauvre ou douteux.**
- Le porte-manteau aux cirés a été généré mais n'est pas livré. Les murs proches de l'entrée de l'auberge sont vitrés ou portent un miroir, et je n'ai pas trouvé de paroi libre.
- L'assiette de l'égouttoir est posée à plat, pas debout.
- Les bolées sont posées sur une serviette en éventail, à 1 cm au-dessus de la nappe.
- La pile de livres au sol des venelles est peu lisible.
- La lampe-tempête au sol du cabinet est petite à l'image.
- Le torchon du fournil n'est vu par aucune caméra.
- Ni la presse à bras ni les serviettes pliées n'ont été faites : l'atelier a déjà sa presse, l'auberge a déjà ses serviettes en éventail.
- Les rendus de gres-3, venelles-3, fournil-3, des vues de l'atelier, de vie-gres-1, vie-venelles-3 et vie-fournil-3 viennent de la première passe. Dans ces vues, les seules différences avec la configuration finale sont des étiquettes vierges, retirées ensuite, et un torchon tombé au sol puis remonté sur le plan de travail. Les deux sont hors cadre ou minuscules.
- Le modèle complet n'a pas été enregistré en `.blend` : les vues ont été rendues en mémoire par `vues.py`.
- Aucune configuration de la première vague n'est modifiée (`corrections/` est vide).

**Pod.** `5a5o3lwef2meip` (RTX PRO 4500 Blackwell, 0,72 $/h), de 01:50:55 à environ 02:31 UTC, soit environ 41 min et 0,49 $. Il a été terminé, et `get-pod` répond 404.
