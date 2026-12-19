# D’une cour à l’autre · Mont-Saint-Michel V61

[Visite interactive](Visite.html) · [Carnet de restitution](Carnet.pdf) · [15 vues 4K](Photos/) · [Projet Blender](Village/Scenes/Venelles.blend) · [Mesures](Controle/) · [Droits](DROITS.md)

Depuis la **ruelle du Cimetière**, la caméra franchit le portillon, descend deux degrés et longe les fenêtres de la maison 057. Au bout de la terrasse, la porte cintrée donne sur un séjour meublé. Dans une autre cour, les onze marches de la **maison 041** conduisent à un petit cellier sous le toit. Les deux parcours utilisent les mêmes murs, sols et ouvertures que les vues extérieures du Mont.

## Voir les changements

Télécharger [Visite.html](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/V61/Visite.html) et ouvrir le fichier localement dans un navigateur. Il intègre les aperçus, le plan et les profils des neuf parcours. Huit paires de vues V60 et V61 se superposent à la glissière. Les originaux en 3 840 × 2 160 sont dans [Photos](Photos/). La marche animée se trouve dans Blender.

| Lieu | Images fixes à regarder | Changements |
| --- | --- | --- |
| Ruelle et maison 057 | CO5, CO1, CO2, MH1 à MH3 | Pavage en biais, retour du garde-corps, grille forgée, deux fenêtres et porte ouvertes sur un séjour de 36,5 m² avec cheminée, table, vaisselier et lustres |
| Cour et maison 041 | CO3, OF1 à OF3 | Porte verte remontée sur son axe, seuil et soupirail, charpente, tonneaux, vaisselle et corbeille tressée |
| Ruelle du Cimetière et chevet | CO4, FA3 | Reprise de deux sections de murets doublées, appuis et tirants, fougères sur le talus, glacis et descente d’eau |
| Parvis de Saint-Pierre | SP1 | Larmier raccordé, socle de granite à pans coupés, vitrine à six affiches et petit panneau |
| Logis Tiphaine | TI1, TI2 | Armure articulée, dossier en bois, bannière et deux écus distincts |

## Ouvrir la scène complète sur le SSD

Le fichier **Village/Scenes/Venelles.blend** dépend de six bibliothèques Blender liées. Prévoir environ 2 Go dans un **nouveau dossier du SSD**. Depuis ce dossier, avec Python 3.11 ou ultérieur et un accès au dépôt, lancer les commandes suivantes.

~~~sh
curl -fLO https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/V61/telecharger.py
python3 telecharger.py
python3 telecharger.py --verifier
~~~

La restauration récupère aussi Demeures.blend parmi les sources de la V59. Les fichiers déjà présents sont vérifiés et les copies différentes sont préservées. Ouvrir ensuite **Village/Scenes/Venelles.blend** dans **Blender 4.5 LTS**. Conserver les chemins relatifs vers Accords, Tournage et Village. Les [instructions de calcul](Atelier/REPRODUIRE.md) précisent la récupération des ciels pour les rendus.

## Parcourir la scène

En vue caméra, aller à la première image du parcours choisi puis lancer la lecture. À 25 images par seconde, les images 1 à 650 présentent 26 caméras fixes. La caméra change entre deux parcours. À l’intérieur d’un même parcours, le déplacement est continu.

| Nom | Images Blender | Déplacement |
| --- | ---: | --- |
| CO5 | **3 685–4 164** | Ruelle, portillon, terrasse et séjour |
| CO1 | 2 795–3 144 | Autre départ sur la terrasse, même porte et même séjour |
| CO3 | **3 145–3 345** | Cour basse, escalier et cellier |
| CO4 | 3 346–3 684 | Depuis le départ commun avec CO5, montée le long de la maison 058 |
| PO | 651–985 | Boulevard, auberge et palier de service |
| PO-C | 986–1 069 | Bifurcation vers la cuisine |
| SP1 | 1 070–1 548 | Grande Rue, parvis puis porche de Saint-Pierre |
| SP2 | 1 549–2 042 | Nef, chœur et chapelle latérale |
| TI | 2 043–2 794 | Grande Rue, escalier, logis, chambre et cabinet |

## Ce que l’étude vérifie

- [9 trajets du modèle](Controle/verification.json) totalisent 123,197 m, tronçons communs compris. Sur chacun, le contrôle au sol teste neuf lignes tous les 4 cm au maximum, sur une largeur de 60 à 74 cm et une hauteur de 1,90 m. Les 27 846 sondages trouvent un appui. Le [second contrôle](Controle/instances.json) réalise temporairement les douze copies de maillages proches des parcours dans les collections instanciées.
- Les [3 514 positions de caméra animée](Controle/cameras.json) sont vérifiées sur les courbes enregistrées. Le [contrôle de 54 baies](Controle/reouverture-baies.json) et la [réouverture depuis une arborescence déplacée](Controle/portabilite.json) portent sur le fichier livré. Le contrôle des doublons concerne les deux portions de parapet reprises. Il reste local.
- Les [photographies de référence](Controle/sources.json) documentent notamment le parvis, le chevet et les ornements du logis. Les contours, pentes et niveaux reprennent le modèle V60. Les usages des pièces privées, leur mobilier, le portillon, les plantations et certains motifs sont proposés. Ces travaux ne comportent aucun nouveau relevé intérieur ou LiDAR et ne certifient pas l’accessibilité du site réel.

Les sources et les tirages antérieurs restent dans la [V60](../V60/). Plan de fond du projet adapté de données © [contributeurs d’OpenStreetMap](https://www.openstreetmap.org/copyright), ODbL 1.0. Ciels Poly Haven, CC0. Voir les [crédits et licences](Droits/).
