# Les surfaces du village

Les neuf surfaces de l’étude ont été comparées dans Blender sur des carrés de 3 m de côté. Le mode solide texturé montre la couleur. Pour voir la patine, la rugosité et le relief simulé par les normales, utiliser l’aperçu des matériaux ou le rendu.

Les couleurs et les dimensions des motifs ont été ajustées visuellement d’après les photographies de façades et de sols consultées lors de la modélisation. Ces textures sont des **approximations visuelles**. Elles ne donnent pas la disposition exacte des pavés ou des moellons. Le motif choisi pour les affleurements du rocher provient, par exemple, d’une falaise de marbre. Il a été recoloré pour évoquer les fractures de la roche du Mont. Les motifs se répètent à intervalles réguliers. Une variation de couleur continue à plus grande échelle imite les traces d’exposition aux intempéries.

## Origine des images

Les matériaux proviennent de **Poly Haven**, qui fournit ses ressources sous [CC0 1.0](https://polyhaven.com/license). L’[inventaire](origines.json) donne pour chaque matériau les adresses et empreintes MD5 des trois fichiers téléchargés le 6 décembre 2026, ainsi que les dimensions et empreintes SHA-256 des versions utilisées dans Blender.

| Surface | Texture d’origine | Auteurs |
|---|---|---|
| Moellons anguleux | [Castle Wall Varriation](https://polyhaven.com/a/castle_wall_varriation) | Rob Tuytel |
| Moellons irréguliers | [Rock Wall 04](https://polyhaven.com/a/rock_wall_04) | Dario Barresi, Charlotte Baglioni |
| Pavés | [Cobblestone Pavement](https://polyhaven.com/a/cobblestone_pavement) | Charlotte Baglioni |
| Pierre taillée | [Stone Wall 03](https://polyhaven.com/a/stone_wall_03) | eye-candy.xyz |
| Enduit | [White Plaster 02](https://polyhaven.com/a/white_plaster_02) | Rob Tuytel |
| Ardoise | [Roof Slates 03](https://polyhaven.com/a/roof_slates_03) | Rob Tuytel |
| Roche | [Marble Cliff 05](https://polyhaven.com/a/marble_cliff_05) | Amal Kumar |
| Herbe | [Grass Ground](https://polyhaven.com/a/grass_ground) | Charlotte Baglioni |
| Bois | [Dark Wood](https://polyhaven.com/a/dark_wood) | Dario Barresi, Dimitrios Savva, Rico Cilliers |

La couleur intègre une part de l’occlusion ambiante de la texture source. La rugosité est extraite du canal vert de la carte ARM puis ajustée. Le bois a été tourné pour aligner son fil sur l’axe vertical du dépliage. La rangée de finition de l’ardoise a été supprimée afin d’éviter sa répétition au milieu des versants. Ces adaptations sont également proposées sous [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Les licences des relevés et des photographies du Mont figurent dans leurs dossiers respectifs.

## Construction

Le module `materiaux.py` charge et intègre les images dans Blender. Il reçoit des coordonnées UV en mètres. L’appel final à `optimiser_uv()` convertit ces coordonnées pour préserver l’échelle dans l’affichage solide texturé. Pour modifier les UV ensuite, la propriété `msm_motif_metres` du matériau fournit la taille réelle d’une répétition horizontale et verticale.

Le parement gris et ocre et les dalles de la terrasse réutilisent la pierre taillée avec une patine calculée dans Blender. Le calcaire blond, le marbre sombre et le gazon du cloître sont des matériaux procéduraux. Quatre sources diffuses ont été ajoutées sous les voûtes pour garder les détails visibles en contre-jour.

## Les trois portes et les deux terrasses de l’abbaye

Les maillages de cette partie de la visite utilisent les données d’[OpenStreetMap](https://www.openstreetmap.org/copyright), les hauteurs du [LiDAR HD de l’IGN](https://geoservices.ign.fr/lidarhd) et le relevé photogrammétrique [Le Mont Saint Michel](https://sketchfab.com/3d-models/1ee28153b0954635999a2c897c0fad59) de **Drones-Center** (2022, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.fr)). Les adaptations comprennent le recalage, des coupes, le retrait local de surfaces et leur reconstruction. Le [dossier des relevés](../Sources.md) décrit le recalage et ses limites.

- `portes.py` reconstruit l’Avancée, le Boulevard et la porte du Roy, son pont-levis, sa tour et la mairie. L’arche principale et la galerie haute de la mairie sont deux traversées distinctes. Les détails sont fondés sur la photographie C02 du dossier et sur des vues complémentaires du [Boulevard](https://media-cdn.tripadvisor.com/media/photo-s/14/3b/61/90/cette-porte-se-trouve.jpg), de la [cour](https://media-cdn.tripadvisor.com/media/photo-s/1a/94/d4/8f/porte-du-boulevard.jpg) et du [revers de la mairie](https://media-cdn.tripadvisor.com/media/photo-s/1a/cb/c6/de/le-logis-du-roi-au-dessus.jpg). Les écus, la statuette et les bannières sont des évocations. La herse et le pont sont fixes.
- `ouest.py` remplace la façade occidentale de l’église, les parties visibles de ses annexes, le parvis et les parapets. Les volumes et ouvertures ont été ajustés sur une élévation tirée du relevé et sur la photographie de la [terrasse de l’Ouest publiée par le Centre des monuments nationaux](https://www.abbaye-mont-saint-michel.fr/decouvrir/la-terrasse-de-l-ouest). Les chapiteaux, les moulures, l’appareil et les marches ont été dessinés pour la visite. Les portes de l’abbatiale sont fermées.
- `cloitre.py` remplace les galeries, le préau, les arcades, leurs couvertures et le pignon du réfectoire. La galerie et ses trois ouvertures vers la baie sont accessibles en boucle, indépendamment de la terrasse de l’Ouest. Références visuelles principales dans le dossier local B07, B08 et E02, avec une [vue intérieure vers la baie](https://montsaintmichel.gouv.fr/medias/2v4a1476-1-850-2x.jpg). Les fleurs et feuillages des écoinçons sont stylisés et répétés.

Les photos complémentaires sont consultées pour le dessin des ouvrages. Leurs pixels ne sont pas projetés sur ces maillages.

### Contrôle des colonnettes du cloître

Le [Centre des monuments nationaux](https://www.abbaye-mont-saint-michel.fr/decouvrir/le-cloitre-entre-ciel-et-mer) indique 137 colonnettes en quinconce bordant un préau trapézoïdal. Elles sont toutes représentées, avec une exception au décalage alterné là où les quatre appuis de l’entrée du jardin s’alignent.

La comparaison porte sur les positions horizontales des fûts. Une coupe du maillage recalé entre 79,22 et 80,11 m d’altitude isole les tiges des colonnettes. En regroupant les sommets et en écartant quatre groupes voisins qui n’appartiennent pas aux tiges, on obtient 137 centres distincts. Chaque centre correspond à une colonnette différente du modèle. L’écart moyen sur la position de l’axe est de 6 mm, le maximum de 19 mm après arrondi par excès. **Cet écart mesure l’ajustement au relevé utilisé pour créer le modèle.** Il ne renseigne pas sur la précision absolue de ce relevé, ni sur la fidélité des sculptures. Le profil des colonnettes provient d’estimations du rayon à plusieurs hauteurs.
