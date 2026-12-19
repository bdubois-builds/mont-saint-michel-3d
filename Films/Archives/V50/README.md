# La terrasse de l’Ouest du Mont-Saint-Michel · V50

[Lire le carnet de 12 pages](Mont-V50.pdf) · [Télécharger l’extrait Blender](Parvis-V50.blend) · [Récupérer l’atelier complet](Mont-V50-Atelier.zip)

![La montée du parvis vers l’abbatiale](Images/V50-Parvis.jpg)

La restitution s’étend du belvédère aux trois portes de l’abbatiale. Les photos 002, 005 et 034 montrent que l’on marche entre les deux murets avant de monter les trois marches du portail. La première marche se trouve désormais 4,58 m plus près de la façade. Sur le côté de la Merveille, le mur plein laisse place à un passage bordé d’une pierre inclinée. Les quatre hauteurs de cette volée latérale sont une hypothèse.

![Le petit passage du côté nord](Images/V50-Nord.jpg)

### Deux visites à hauteur d’œil

Ouvre **Parvis-V50.blend** avec Blender 4.5. Cette scène autonome contient les textures, 20 objets voisins et les 11 ouvrages de la collection *V50 • Parvis et degrés de l’Ouest*. Le contexte est limité au voisinage du parvis. Pour la vue de l’île entière, récupère la scène complète ci-dessous.

- Passe en vue caméra et lance la lecture de **Visite • Vers le portail**.
- Pour la montée latérale, sélectionne **Visite • Passage nord** dans la liste des objets. Dans le menu Vue, choisis Caméras puis Définir l’objet actif comme caméra. Reviens à l’image 1.
- Chaque déplacement dure 15 secondes de l’image 1 à la 361, à 24 images par seconde. Huit autres caméras reprennent les cadrages du carnet.

### Comparer hors ligne

Décompresse **Mont-V50-Atelier.zip**. Ouvre **Comparer.html** pour déplacer le volet entre les mêmes cadrages V49 et V50 et relever 24 points dans la maquette. Les neuf vues complémentaires situent les surfaces photographiques qui restent à traiter sur le Mont. **Relief.html** permet de sélectionner un point, une zone, une bande de vol ou l’écart le plus grand. La carte est autonome. Le comparateur utilise le dossier Images.

| Écarts absolus à la première surface vue de dessus | Points | Médiane V49 | Médiane V50 | 90ᵉ centile V50 |
| --- | ---: | ---: | ---: | ---: |
| Terrasse entière | 5 669 | 4,5 cm | 1,1 cm | 3,1 cm |
| Carré de l’alerte | 106 | 53,1 cm | 1,2 cm | 8,2 cm |
| Degré central | 562 | 14,0 cm | 1,5 cm | 7,8 cm |
| Passage nord | 41 | 14,8 cm | 3,3 cm | 36,2 cm |
| Ressauts | 547 | 11,3 cm | 1,8 cm | 10,1 cm |

Les lignes ne s’additionnent pas. Le carré de l’alerte reprend séparément la sélection initiale. Le nuage a servi au réglage et à la comparaison. Il reste 115 écarts de plus de 20 cm, dont 6 sur le passage nord. Le plus grand atteint 17,32 m près de la façade, où le rayon vertical peut rencontrer plusieurs étages. Regarde les colonnes des objets et les altitudes dans [les mesures](Mesures/points.csv) avant de déplacer un ouvrage.

Les 16 profils du parcours comptent 22 798 sondages verticaux dégagés. Sur les 2 304 images du film d’origine, la plus courte distance entre la caméra et les ajouts vaut 1,6196 m. Les sept anciens objets du parvis sont neutralisés par un modificateur réversible pour éviter les murs et sols en double. Les parapets extérieurs sont conservés.

### Scène complète sur SSD

Depuis un dossier du SSD avec 2 Go libres et Python 3.9 ou ultérieur, lance le script fourni dans le ZIP. Il récupère la bibliothèque et le Mont depuis GitHub et vérifie leurs empreintes.

```sh
python3 telecharger.py
```

Conserve **Occident/Scenes/Mont-V50.blend** et **Tournage/Traverse-Tournage.blend** à leurs places relatives. L’option `--verifier` contrôle le téléchargement sans assembler les scènes. Pour vérifier le ZIP, conserve [son empreinte](Mont-V50-Atelier.zip.sha256) à côté puis exécute `shasum -a 256 -c Mont-V50-Atelier.zip.sha256`.

[Reproduire la restitution](Atelier/NOTICE.md) · [Photographies et licences](Droits/Parvis.md) · [Droits du projet](DROITS.md) · [Crédits du modèle](Droits/Credits-modele.md) · [Données et droits IGN](Droits/IGN.md)

© IGN, LiDAR HD, dalle 0367-6847, bandes 21 et 22, acquisition du 4 mars 2026, édition du 20 novembre 2026, Licence Ouverte 2.0. Les hauteurs de marche, contours, joints et patines sont des interprétations à partir de ces données et des photographies.

