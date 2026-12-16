# Les niveaux de l’abbaye

[Comparer les plans](https://bdubois-builds.github.io/mont-saint-michel-3d/atlas.html) · [Atlas A3 de 15 pages](Atlas.pdf) · [Tableur de contrôle](Registre.xlsx) · [13 dessins DXF](DXF) · [Dossier autonome](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/Interieurs/Atlas-Atelier.zip)

L’étude couvre la Merveille et les abords de l’abbatiale du Mont-Saint-Michel. Les sections viennent de la scène 00 du master du cloître, révision [408b690](https://github.com/bdubois-builds/mont-saint-michel-3d/tree/408b6902f1eb3055cf5effa7c22b8c007f9fffad). Le master et sa caméra restent inchangés.

## Par où commencer

1. [Sous le bras nord du transept](https://bdubois-builds.github.io/mont-saint-michel-3d/atlas.html#Trente-Cierges), les grilles indiquent les volumes à examiner pour restituer la chapelle des Trente-Cierges et la petite avant-salle. Au centre de la chapelle, les 81 rayons traversent le modèle sans contact. Six atteignent le bord du vestibule côté avant-salle. Les 81 rayons de contrôle touchent les Chevaliers. Ces trois fenêtres d’environ 2,69 m de côté limitent la portée de la conclusion. Lire la page 9 et [les 243 résultats](Sondages.csv).
2. [Entre l’abbatiale et le cloître](https://bdubois-builds.github.io/mont-saint-michel-3d/atlas.html#Descente), A et B délimitent les 13,60 m de la bande sondée. Dans Blender, dix hauteurs rattrapent 1,72 m. L’échappée mesurée descend à 2,61 m sur les cinq lignes. La vérification s’arrête avant les virages. Voir la page 13, le [profil](DXF/Profil-V04.dxf) et les [sondages](Passage-V04.csv).
3. [Du cloître au réfectoire](https://bdubois-builds.github.io/mont-saint-michel-3d/atlas.html#D137), sélectionner PO1, au centre du portail. Les écarts de 0,30 et 0,41 m dépendent du choix des appuis. Le retour sud au fond de la salle, RE2, demande une meilleure lecture des parements. Préserver le seuil et la trajectoire en attendant des cotes indépendantes.
4. [Dans la salle des Hôtes](https://bdubois-builds.github.io/mont-saint-michel-3d/atlas.html#C16), les six positions dépendent du calage sur les Chevaliers. La distance de la première à la sixième pile dépend de l’échelle et reste inchangée sous une simple translation. Elle vaut 23,92 m dans la maquette, de 25,01 à 25,06 m chez Corroyer et 24,30 m sur le plan de Gout. [Comparer les longueurs des files](Files.csv) avant de déplacer un appui.

## Utiliser les dessins

Ouvrir **Comparer.html** hors ligne ou utiliser la page en ligne. Sélectionner une planche, faire varier le fondu et cliquer ou toucher un repère. La molette et les boutons règlent le zoom. Glisser pour déplacer la vue. « Vue générale » replace l’abbaye entière dans la coupe principale du niveau. La coupe basse fait apparaître d’autres seuils. Le lecteur réunit huit plans et quatre comparaisons en coupe, dont deux sur la même planche de Gout. Les liens vers les documents originaux nécessitent une connexion.

Les pages 3, 5 et 7 situent les salles. Les pages 4, 6 et 8 montrent les superpositions. Les pages 10 à 12 donnent les niveaux et les grandes coupes. Imprimer le PDF en A3 paysage, à taille réelle. Sur les dessins comparés, l’échelle annoncée concerne la maquette. Les archives sont recalées.

Les DXF sont en mètres. [Stations.csv](Stations.csv) décrit les plans de coupe et leurs axes. Les six plans horizontaux sont à des cotes distinctes. Les six grandes coupes verticales et le profil oblique complètent l’ensemble. Désactiver les calques Detail et Enveloppe pour isoler les principaux éléments architecturaux. Controle regroupe les repères et vecteurs de Corroyer sur les trois coupes horizontales auxiliaires. Le profil local suit la distance s depuis le haut du palier. [Profil-V04.json](Profil-V04.json) donne son origine et ses vecteurs dans le repère des Hôtes.

## Jusqu’où faire confiance aux mesures

Chaque plan est calé sur quatre points. Sur 150 observations, 32 servent au calage et 110 au contrôle. Huit autres restent visibles en gris au-delà du pli du livre. Un même point peut se retrouver sur plusieurs plans. Les distances expriment un désaccord entre représentations. Les différences d’état historique, d’épaisseur du trait, d’orientation, de numérisation et de lecture des axes limitent la précision. Les dessins de 1873 sont mis à l’échelle sur la maquette. Leur bon accord près des appuis ne permet donc pas de valider une dimension absolue.

La [liste de priorités](Priorites.csv) oriente la suite. L’inventaire des pièces du logis de l’abbé et les raccords autour de l’Aquilon restent à reprendre. Toute correction future devrait distinguer les parties attestées, les dispositions proposées par les restaurateurs et les compléments de la maquette.

[Reproduire l’étude](Atelier/REPRODUIRE.md) · [Contrôles](Controle.txt) · [Sources et crédits documentaires](Bibliographie.csv) · [Notices POP](Index-POP.csv) · [Crédits du modèle](Credits-modele.md) · [Licences](Licences-modele.md)

Géométrie et documentation dérivées de **Mont-Saint-Michel — La Traversée** sous CC BY 4.0, avec extraction, filtrage, coupe et superposition. Les conditions des archives figurent dans le registre des sources. Les scripts sont fournis sous [GNU GPL v3 ou ultérieure](GPL-3.0.txt).
