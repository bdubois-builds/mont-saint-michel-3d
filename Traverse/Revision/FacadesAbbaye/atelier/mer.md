# Face nord de la Merveille

Debout au nord du bâtiment, on voit le réfectoire à gauche et le cloître à droite. La révision porte principalement sur l’étage en dessous et sur le resserrement des contreforts. La planche 73 de Corroyer aide à situer les volumes. Les proportions et les exceptions ont été vérifiées sur la photothèque et les textures du relevé recalé de Drones-Center. Les identifiants et les liens figurent dans Sources.md de la livraison.

## Sous le cloître

La série C002, C009 et C019 prise à l’intérieur permet de compter les deux oculi entre les cheminées. Les grandes vitres des travées voisines descendent sur un appui horizontal avec un pan coupé contre le conduit. Les vues M006 à M009 depuis le jardin montrent les deux étages de petites arcatures de l’ancien bloc des latrines. Sur la projection de contrôle, la troisième travée oblique se lit après les deux ronds.

Les numéros ci-dessous partent de 1 à l’est pour chaque salle, comme ceux des objets « Merveille • Chevaliers • travée … » et « Merveille • Hôtes • travée … ». Seuls le code et le fichier brut coupes.csv commencent à 0.

| Travée des Chevaliers | Verrière haute | Niveau inférieur |
|---|---|---|
| 1 | Plein cintre sur deux parties droites | Deux châssis, meneau et appui en pente |
| 2 | Pan coupé à droite | Paire décalée vers l’est |
| 3 | Pan coupé à gauche | Paire décalée vers l’ouest |
| 4 | Oculus d’origine, reculé | Deux files de cinq jours sur une arcade |
| 5 | Oculus d’origine, reculé | Deux fentes sur un massif plein |
| 6 | Pan coupé à droite | Deux files de cinq jours sur une arcade |
| 7 | Pan coupé à gauche | Paire plus basse |
| Retour sous le pignon | Deux paires surmontées d’un trèfle chacune | Niche cintrée, fente latérale |

Le script retire les anciens disques des cinq baies à fond plat, les anciens châssis et les trois arcades schématiques. Deux ouvertures demeurent au-dessous des galeries. Le mur de fond et le retrait des petites baies suggèrent leur profondeur. Les feuillures, les mailles des vitres et la pente des dalles sont restituées. Les cercles sont conservés avec leurs secteurs de pierre et leur réseau de fer.

## Sous le réfectoire

M010, M012, M022 et les intérieurs H025 et H033 montrent une exception à la répétition des sept travées. La cinquième conserve deux jours hauts au-dessus d’un massif coiffé de dalles inclinées. Les autres baies ont une traverse, deux panneaux bas aux dormants rouge sombre et deux lancettes hautes sous le grand arc de décharge. Le champ de pierre sous la pointe de cet arc est plein. Le décor en losanges des vitrages est calculé en coordonnées UV métriques. Les fers et les meneaux restent des volumes distincts dans le maillage.

## Les six contreforts intérieurs des Chevaliers

Sur les coupes depuis la mer, le premier contrefort recouvrait une partie du bord de la deuxième paire de fenêtres. La première restitution gardait 1,24 m de largeur sur toute la hauteur. Le relevé indique une largeur voisine de 1,20 m au niveau inférieur puis un ressaut vers 71 m. Dans la partie haute, la largeur médiane des six supports est de 89 cm. Les deux extrémités de la façade ont un autre profil.

Le module remodèle les six supports dans le maillage en place. Il conserve leur pied et leurs raccords à la galerie. Dans les sections où la galerie cache les côtés, les positions sont interpolées à partir des hauteurs dégagées. Les deux premiers meneaux sont recalés sur les axes locaux 2,422 et 5,556 m environ. Les paires ont des largeurs différentes. Leur bord inférieur biseauté soutient les meneaux.

Chaque face modifiée porte sa propre base de projection. Le premier vecteur suit l’horizontale et le second suit la pente. Le contrôle compare les longueurs des arêtes et diagonales dans la géométrie à celles des UV remises en mètres. Les joints des tympans et des arcatures alternent par rang de 32 cm. La patine des dalles et des appuis utilise les coordonnées spatiales pour éviter qu’un même dépôt se répète d’une dalle à l’autre.

## Limites

Les retraits sont mesurés depuis le nu du mur. Les axes de certaines baies s’écartaient initialement du relevé de près de 60 cm. Les soubassements des contreforts et les fenêtres de l’étage inférieur conservent leur implantation. Les profils voisins d’un montant ou d’une ouverture sont donc particulièrement sensibles au point de mesure. Le chiffre global de profondeur ne renseigne ni sur la couleur ni sur une superposition pixel à pixel.

Le verre des façades conserve la réponse réfléchissante du retour ouest et un fond opaque. Les baies basses sont des représentations extérieures. Elles n’assurent pas la continuité optique avec une salle visitable. La lumière intérieure, les vitraux de l’abbatiale, les grisailles hautes du réfectoire et le film restent ceux de la révision précédente. Les profils des joints, le treillis, la teinte des dormants, les trèfles, les fentes et le fond des arcatures sont interprétés à partir des images disponibles.
