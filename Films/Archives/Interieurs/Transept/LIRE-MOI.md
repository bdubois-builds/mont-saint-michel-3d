# Le transept et ses cryptes

[Comparer les documents en ligne](https://bdubois-builds.github.io/mont-saint-michel-3d/transept.html) · [Carnet A3 de huit feuilles](Transept.pdf) · [Écorché Blender](Transept.blend) · [Fiche de terrain](Fiche-terrain.pdf) · [Télécharger le dossier](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/Interieurs/Transept-Atelier.zip)

## Décision pour le master

Conserver les niveaux et les portes du [master Nord](../Niveaux-Nord/LIRE-MOI.md) pendant la vérification. Le problème concerne les deux bras du transept et les raccords aux pièces voisines. Une translation isolée des chapelles interrompt les passages dans les trois essais de calage sur le chœur. Aucune géométrie de visite n'a été déplacée. Les deux essais séparent la hauteur et la position en plan.

- **En hauteur**, le dessin de Corroyer donne un sol nord à environ 0,74 m au-dessus du sol sud. Le modèle place le premier 0,70 m au-dessous du second. Les 1,44 m mesurent l'écart entre deux différences de niveau. Cette valeur ne commande aucune translation particulière.
- **En plan**, la portée entre les axes des absides vaut environ 24,16 m dans le modèle, de 28,24 à 29,08 m sur les trois feuilles. En haut, les portées entre les nus intérieurs des pignons sont plus proches, avec des écarts de 0,26 à 0,74 m. La correction de l'une des cryptes ne peut pas être déduite de la seule différence de portée.
- **Priorité de relevé**. Relier l'œil de cloches, les quatre piles, les absides, les deux portes et les sols à un même repère. Relever aussi les marches et le sommet des berceaux. Vérifier la fermeture du nivellement. Le passage du promenoir aux Trente-Cierges et le double coude depuis les Gros Piliers forment deux ensembles à reprendre avec leurs caméras 28 et 24.

## Ouvrir et lire

- Décompresser le dossier entier. Le fichier **Comparer.html** ouvre les plans et les rendus locaux avec leurs calques. Le curseur règle l’opacité du dessin historique. L’essai de la première vue change les hauteurs. Celui des cryptes déplace les profils suivant le seul axe transversal. Les lignes interrompues gardent les positions d'origine. Utiliser les boutons de cadrage et faire glisser le dessin. Les liens externes demandent Internet.
- **Transept.blend** est autonome sous Blender 4.5 LTS. Passer à l’image 1 pour l’état du master en coupe, 2 pour l’essai vertical, 3 pour le détail de Saint-Martin et 4 pour le même détail après déplacement. Les quatre vues sont fixes. F12 lance Cycles. La collection 06 montre en rouge le recouvrement projeté au nu de la coupe sud pour les images 2 et 4. La collection 07 apporte des aplats de dessin amovibles. Les couleurs et les fermetures des chants servent à lire les volumes. Les zones sans maillage ne constituent aucune preuve de salle ou de vide structurel.
- **Transept.pdf** s’imprime à 100 % sur A3. Les échelles indiquées concernent les tracés vectoriels des pages 3 à 6. Les petits plans comparatifs des pages 4 et 5 sont au 1/350. Les images 3D sont des vues de travail. La dernière feuille existe aussi séparément dans **Fiche-terrain.pdf**.
- **Plans** contient dix DXF en mètres. Pour la mesure, prendre les calques de la géométrie extraite. Les calques Test_NORD et Test_SUD sont masqués au chargement. En plan ils emploient le calage local D148, en coupe le déplacement vertical T478. Les cercles du calque Archives indiquent les pointés des différentes feuilles.
- Le dossier **Documents** conserve les dix scans d’origine. Les cinq notices de Mémoire sont référencées séparément, sans réédition des images POP. Les figures 18 et 19 et les notices sont des documents de contexte.

## Lire les nombres

Le repère local a son origine en plan au centre de l’œil de cloches. E pointe vers le chœur, N vers les Trente-Cierges. Les dessins du plan et de la coupe transversale ont pour abscisse S = −N. Le nord est donc à gauche. Les deux coupes longitudinales ont pour abscisse E. Le zéro des hauteurs reste celui du projet. Les transformations sont dans **Coupes.json**.

| Question | Fichiers |
|---|---|
| Quelles feuilles et quels appuis ont été utilisés ? | Sources.csv, Notices-POP.csv, Matrices-Atlas.json, Etude.json |
| Où se trouvent les témoins sur chaque original ? | Pointes.csv, Portées.csv, Cordes.csv |
| Comment lire les deux coupes anciennes ? | Profils.csv, Etude.json |
| Quelle épaisseur sépare les maillages ? | Sondages.csv, Grilles.json. Intervalle vertical entre le sommet de la coque modélisée et la sous-face. |
| Que deviennent les deux ouvertures ? | Portes.json, Raccords.csv. Comparaison horizontale à une hauteur donnée. |
| Comment vérifier et reconstruire le dossier ? | Controle.json, SHA256SUMS, [méthode](Atelier/REPRODUIRE.md) |

Les dessins de Corroyer ont une origine commune. La coupe de 1875 reproduite par Gout confirme le sens du dénivelé après prise en compte de l'inclinaison de la feuille. Les négatifs de Luc Joubert sont datés de 1966 et reproduisent Corroyer. Le plan de Desquesmes s’identifie par le titre inscrit sur la feuille. La notice Gallica réunit deux niveaux. Les usages, les états de restauration et les conventions de coupe ont changé. L’écart observé appelle un relevé du monument.

Crédit de l’extraction et des dessins dérivés du modèle « Mont-Saint-Michel — La Traversée », CC BY 4.0. Les droits propres aux documents sont précisés dans Sources.csv. Voir également Credits-modele.md et Licences-modele.md.
