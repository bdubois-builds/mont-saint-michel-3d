# Vues à 360° de l’abbatiale : modèle et photos réelles

Ce dossier compare le modèle 3D (Workbench, après les corrections de #2 et de cette branche) à la photo réelle la plus proche, vue par vue.

* `00_planche-contact_orbite.jpg` : planche contact des 19 vues du modèle.
* `orbite_XXX.jpg`, `haute_*.jpg`, `basse_*.jpg` : planches côte à côte, le modèle à gauche et la photo à droite.
* `rendus/` : les rendus bruts (960 × 540, JPEG).
* `mur-tour/` : triptyques avant (#2), après et photo pour le mur qui relie la tour aux bras du transept.

## Méthode

* L’orbite comporte 16 azimuts tous les 22,5° (relèvement boussole de la caméra : 0° = nord, +Y du Lambert-93). La caméra est à 150 m horizontaux du centre, 12° au-dessus de l’horizontale, avec un objectif de 45 mm, et vise (0, 0, 98).
* Trois vues hors orbite : `haute_sud-ouest_045` (vue haute), `basse_sud_rocher` et `basse_nord_baie` (contre-plongées).
* Le rendu utilise Workbench (STUDIO, textures, cavité), en 960 × 540, avec des textures limitées à 1024 px. Les collections sont chargées sans le cloître, faute de mémoire sur la machine de rendu.
* La photo de chaque vue est choisie dans `msm-references/manifest.csv` par le relèvement de prise de vue le plus proche (position `blender_x/blender_y` et `camera_direction`), puis vérifiée à l’œil. Beaucoup de photos de la baie sont prises de loin : pour celles-là, on compare la silhouette, pas le détail.

## Écarts par vue

| Vue | Photo | Relèvement photo | Écart observé |
|---|---|---|---|
| [orbite_000](orbite_000.jpg) | `exterieur-vue-baie_016` | ≈ 19° | Face nord : pignon nord et chœur lisibles ; la couverture de la nef montre des bandes brun-orangé (voûte en bois qui traverse le scan). Photo lointaine : comparer la silhouette seulement. |
| [orbite_023](orbite_023.jpg) | `exterieur-vue-baie_016` | ≈ 19° | Même photo que 000 (pas de meilleure photo NNE). Nef : même défaut de toiture. |
| [orbite_045](orbite_045.jpg) | `abbatiale-exterieur-fleche_014` | ≈ 49° | Chevet et arcs-boutants cohérents ; maçonnerie trop claire et trop régulière par rapport au granit de la photo. |
| [orbite_068](orbite_068.jpg) | `exterieur-vue-baie_071` | ≈ 69° | Chevet : pinacles corrects ; verrières du chœur blanches et opaques alors qu’elles sont sombres sur les photos. |
| [orbite_090](orbite_090.jpg) | `exterieur-vue-baie_053` | ≈ 85° | Chevet de face : silhouette correcte ; tour trop beige ; verrières blanches. |
| [orbite_113](orbite_113.jpg) | `aerien_001` | ≈ 104° | Photo aérienne : volumes du chœur et du bras sud cohérents ; teinte d’ensemble trop claire. |
| [orbite_135](orbite_135.jpg) | `aerien_004` | ≈ 139° | Bras sud couvert (nouveau toit) ; on voit encore les bandes brunes de la nef. |
| [orbite_158](orbite_158.jpg) | `exterieur-vue-baie_066` | ≈ 155° | Logis sud : murs plats et peu ouverts ; tour et registre trop clairs. |
| [orbite_180](orbite_180.jpg) | `exterieur-vue-baie_151` | ≈ 178° | Face sud : à comparer en silhouette (photo lointaine) ; flèche et tour bien proportionnées. |
| [orbite_203](orbite_203.jpg) | `exterieur-vue-baie_153` | ≈ 196° | Bloc beige restant à l’angle nef / bras sud, près de la tourelle sud-ouest. |
| [orbite_225](orbite_225.jpg) | `abbatiale-exterieur-fleche_046` | ≈ 225° | Bloc beige à l’angle nef / bras sud (près de la tourelle) ; toiture de la nef bosselée avec la voûte brune visible. |
| [orbite_248](orbite_248.jpg) | `terrasse-ouest-facade_035` | ≈ 252° | Façade ouest et terrasse : volumes corrects ; la façade paraît basse et sans relief. |
| [orbite_270](orbite_270.jpg) | `terrasse-ouest-facade_020` | ≈ 270° | Façade ouest classique : fronton et tiers supérieur peu lisibles ; matériau trop uniforme. |
| [orbite_293](orbite_293.jpg) | `abbatiale-exterieur-fleche_044` | ≈ 291° | Nef côté nord-ouest : couverture bosselée, bandes brunes. |
| [orbite_315](orbite_315.jpg) | `exterieur-vue-baie_108` | ≈ 303° | Pignon nord (rose) et nef : toit brun visible ; le bois de l’abbaye (arbres) manque, la collection n’est pas chargée. |
| [orbite_338](orbite_338.jpg) | `exterieur-vue-baie_120` | ≈ 359° | Merveille et pignon nord : volumes cohérents ; texture de maçonnerie trop régulière. |
| [haute_sud-ouest_045](haute_sud-ouest_045.jpg) | `aerien_008` | ≈ 175° | Vue haute : les bras du transept sont couverts ; la nef reste le principal défaut (bandes brunes de chaque côté du faîtage). |
| [basse_sud_rocher](basse_sud_rocher.jpg) | `abbatiale-exterieur-fleche_074` | ≈ 180° | Contre-plongée : le cadrage montre surtout le logis sud et non l’abbatiale de la photo ; murs plats et très réguliers. |
| [basse_nord_baie](basse_nord_baie.jpg) | `exterieur-vue-baie_162` | ≈ 359° | Merveille vue d’en bas : contreforts présents mais maçonnerie trop lisse et claire ; photo lointaine. |

### Les 5 écarts principaux (à traiter plus tard)

1. **Toiture de la nef** : le scan est bosselé et la voûte en berceau en bois (brun-orangé) le traverse des deux côtés du faîtage. On le voit sur presque toutes les vues : 000, 135, 225, 293, 315 et la vue haute.
2. **Bloc beige à l’angle nef / bras sud**, près de la tourelle sud-ouest (vues 203, 225 et triptyque 01). C’est un reste du scan ; il n’est pas corrigé dans cette passe.
3. **Teinte et régularité de la maçonnerie** : la tour, le registre et les grands murs sont beige clair et très réguliers, alors que les photos montrent un granit gris-brun avec du lichen.
4. **Verrières du chœur blanches et opaques** au lieu de sombres (vues 068 et 090).
5. **Murs du logis sud et de la Merveille trop plats** dans les contre-plongées (`basse_*`). S’y ajoutent les baies du beffroi trop larges (déjà relevées dans #2) et le bois de l’abbaye, absent parce que la collection n’est pas chargée.

## Correction du mur qui relie la tour aux bras du transept

**Le problème :** au pied de la tour, côté nord et côté sud, les bras du transept s’arrêtaient sur des coques à toit plat issues du modèle intérieur et sur des supports de la croisée qui flottaient. Elles formaient de gros blocs beige collés contre la tour, sans toit. Le mur de la tour s’arrêtait au registre (98,40 m) et laissait un vide au-dessus de ces blocs.

**La correction :** le script `Traverse/Construction/bras_transept.py` est reproductible et limité aux bras et à la croisée. Il :

* crée un objet « Bras du transept • couvertures, balustrades et pignons », avec 4 658 faces et 11 628 sommets :
  * des toits d’ardoise à 45,3° (égout à 94,30 m, faîtage à 99,90 m), avec chéneau en zinc, faîtage et solins contre la tour ;
  * une corniche à modillons et une balustrade ajourée ;
  * des pignons sud (depuis 92,4 m) et nord (depuis 96,6 m), avec rampants, crossettes et amortissement ;
* prolonge les murs de la tour sous les toits : jusqu’à 93,6 m au nord et au sud, et 97,0 m à l’ouest ;
* retire 31 743 faces qui dépassaient des nouveaux toits ou entraient dans la tour, dans 9 objets :
  * supports de la croisée : 7 697 et 3 602 ;
  * Abbatiale : 7 909 ;
  * arc oriental : 4 080 ;
  * arc triomphal : 3 943 ;
  * bras nord : 2 073 ;
  * bras sud : 1 769 ;
  * Flèche et clocher : 435 ;
  * Merveille : 235.
* Bilan : 1 objet et 1 maillage de plus ; aucun nouveau matériau (157 avant et après), car le script réutilise le granit, l’ardoise et le zinc du village et des toits, ainsi que le matériau du registre de la tour.

Correction du script de #2 : `tour_croisee.py` transformait les normales avec la transposée de M⁻¹ au lieu de `M.to_3x3().transposed()` (passage du monde vers l’objet). Une ligne est corrigée ; `bras_transept.py` utilise la même formule.

Le meilleur triptyque est `mur-tour/02_bras-sud_vue-haute-sud-ouest_fleche-065.jpg` : le bloc beige du bras sud est remplacé par le toit d’ardoise et le pignon. On peut aussi voir `03_…_fleche-074.jpg` et `04_…_fleche-081.jpg`.

## Reproduire

```
blender -b Traverse.blend --threads 2 -P Traverse/Construction/tour_croisee.py
blender -b Traverse.blend --threads 2 -P Traverse/Construction/bras_transept.py
```

Chaque script enregistre le fichier (`ENREGISTRER=0` pour un essai à blanc ; `CIBLE=…` pour un autre chemin) et affiche ses comptes (`TOUR_CROISEE`, `BRAS_TRANSEPT`). Les comptes ci-dessus viennent d’un chargement partiel des collections utiles (733 objets) ; sur le fichier complet, les objets touchés sont les mêmes ; les faces retirées devraient être identiques, mais cela n’a pas été vérifié (mémoire insuffisante pour un chargement complet avec rendu).

## Reste à faire

* La toiture de la nef (écart 1) et le bloc à l’angle sud-ouest (écart 2).
* Les teintes de la maçonnerie et des verrières.
* Une orbite avec le cloître et le bois chargés, sur une machine avec plus de mémoire.
