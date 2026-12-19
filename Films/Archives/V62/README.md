# Le Mont-Saint-Michel · Voies et murets

**V62** · Reprise du village à partir de la [V61](../V61). Les unités de la maquette sont les mètres. Le plan est orienté nord en haut.

[Ouvrir le carnet illustré](Carnet.pdf) · [Télécharger l’atlas hors ligne](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/V62/Atlas.html) · [Restaurer la scène complète](telecharger.py)

## Voir la différence

Dans l’atlas, sélectionner une rue, un escalier ou un des 355 raccords pour comparer le tracé et le profil des deux versions. Les 24 repères situent les travaux. Les onglets de comparaison contiennent des aperçus autonomes. Les originaux 3 840 × 2 160 sont accessibles par les liens ci-dessous.

| Secteur | Avant · V61 | Après · V62 | À regarder |
|---|---|---|---|
| Chemin de ronde, Liberté | [01](Comparaisons/VR01.jpg) | [01](Photos/VR01.jpg) | La bande de pavage le long du parapet |
| Palier oriental | [02](Comparaisons/VR02.jpg) | [02](Photos/VR02.jpg) | Le raccord entre le jambage et la volée |
| Gabriel | [03](Comparaisons/VR03.jpg) | [03](Photos/VR03.jpg) | La marche recouverte à droite |
| Jardin sud | [04](Comparaisons/VR04.jpg) | [04](Photos/VR04.jpg) | Les deux soutènements, la terre et les débords du sol |
| Venelle du Tripot | [05](Comparaisons/VR05.jpg) | [05](Photos/VR05.jpg) | L’angle du chaperon au premier plan |
| Calvaire de Saint-Pierre | [06](Comparaisons/VR06.jpg) | [06](Photos/VR06.jpg) | Le passage entre les pots et la croix |
| Montée aux Poulains | [07](Comparaisons/VR07.jpg) | [07](Photos/VR07.jpg) | La jonction des pierres de tête |
| Jardin haut | [08](Comparaisons/VR08.jpg) | [08](Photos/VR08.jpg) | L’ouverture des vantaux vers la pelouse |

Les seize images sont des rendus Blender Cycles, à 80 échantillons maximum avec échantillonnage adaptatif. Chaque paire utilise les mêmes coordonnées de caméra, focale, exposition, HDRI, direction du soleil et graine. La reconstruction s’appuie sur les niveaux et les objets du projet. L’ouverture du portillon, les raccords des pierres, les plantations et la main courante sont des propositions. Il n’y a pas de nouveau recalage LiDAR ni de certification historique dans cette version.

## Ce qui a changé

- **Rues et escaliers.** 57 dalles sur deux assises de la courtine orientale. Le giron dégagé à Gabriel rejoint le palier et sa joue. Une plinthe et une main courante bordent la volée inférieure près de la Liberté. Le versant ouest retrouve le passage par son perron.
- **Murets.** 1 958 liaisons entre tronçons compatibles, dont 233 angles et 194 ouvertures en plan. Quatorze retours en T ont été ajustés et deux recouvrements anciens ont été repris côté jardin. Les pentes fortes, abouts complexes et ouvrages à niveaux distincts sont protégés du traitement automatique. Un soutènement et un parapet séparés ne sont pas systématiquement des doublons.
- **Passages.** La rive du toit de la maison 062 et deux saillies du moulin sont reprises localement. Les deux potelets en double du parvis sont déposés. Les huit éléments de mobilier, les cinq arbres et le portillon sont traités localement. Sur 21 axes, le parcours de visite a été recalé sur le sol et les dégagements disponibles. Une modification d’axe change la ligne de marche, elle ne déplace pas la rue entière.

## Contrôle de la circulation

Le relevé couvre les **348 axes présents dans le modèle**, soit 209 chemins piétons, 121 escaliers et 18 voies de service. Leur longueur en projection est de 2 739,25 m. Les contrôles des deux versions partagent les mêmes règles.

| Mesure | V61 | V62 |
|---|---:|---:|
| Stations transversales | 27 919 | 27 924 |
| Rayons verticaux | 139 595 | 139 620 |
| Groupes signalés au centre et à ±30 cm | 96 | 35 |
| Dont prioritaires | 38 | 0 |
| Voies sans signalement vertical central ou latéral à ±30 cm | 292 | 313 |
| Rayons horizontaux rencontrant un obstacle | 831 sur 111 328 | 0 sur 111 348 |
| Raccords continus sur l’axe | 355 | 355 |
| Composantes du réseau | 1 | 1 |

Les deux tracés comportent les mêmes 32 extrémités libres et aucun segment exactement doublé au millimètre. Les [raccords](Controle/raccords-apres.json) comprennent 60 embranchements, 294 jonctions bout à bout et un croisement. Cinq raccords conservent une pente ou un contact de végétation dans les bandes de contrôle. Les [neuf trajets animés](Controle/verification.json) ont un contrôle indépendant plus dense et [un relevé du mouvement des caméras](Controle/cameras.json).

### Points à revoir

- [Les 35 signalements restants](Controle/reprises.csv) regroupent 29 pentes locales, quatre ressauts et deux contacts isolés en hauteur, près de la balustrade du jardin et de la croix. La station témoin est fournie en XYZ. Les numéros de station commencent à zéro. Le tableau distingue la ligne de marche des bandes à 30 cm.
- [Les 56 mesures de rive](Controle/rives.csv) proviennent de deux sondes supplémentaires à ±42 % de la largeur attribuée à chaque voie. Elles incluent 19 appuis bas et 37 points sans sol à moins de 56 cm sous le niveau théorique. Sur ces 37, 17 sont à Gabriel et 20 longent l’escalier inférieur sur le chemin des Remparts. Les [coupes complémentaires](Controle/berges.json) donnent les surfaces jusqu’à 12 m sous ces points et les parois intermédiaires rencontrées. Ces valeurs ne sont pas comptées comme des ruptures de l’axe.
- Le contrôle horizontal échantillonne trois hauteurs et les segments longitudinaux à hauteur de taille. Un résultat nul ne garantit ni une largeur libre continue, ni l’accessibilité. La recherche de faces identiques ne tranche pas tous les cas de murs parallèles ou de recouvrement partiel. Les objets absents de la maquette et les voies non répertoriées échappent à ce relevé.

## Ouvrir la maquette dans Blender

Le fichier [Voirie.blend](Village/Scenes/Voirie.blend) conserve sept bibliothèques liées. Pour l’ouvrir sur un Mac ou un SSD, placer le [script de restauration](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/V62/telecharger.py) dans un dossier vide et exécuter les deux commandes suivantes dans ce dossier avec Python 3.11 ou plus récent. Prévoir plusieurs gigaoctets pour les versions sources.

```sh
python3 telecharger.py
python3 telecharger.py --verifier
```

Ouvrir ensuite `Village/Scenes/Voirie.blend` dans Blender 4.5 LTS. Les huit comparaisons sont en tête de la chronologie, suivies des 26 vues précédentes puis des neuf parcours. La [liste des plans](Controle/plans.json) donne les images de début et de fin. Conserver l’arborescence sur le disque. Le script vérifie les empreintes avant d’accepter des fichiers déjà présents.

[Reproduire les contrôles et les rendus](Atelier/REPRODUIRE.md) · [Empreintes](SHA256SUMS) · [Conditions d’utilisation](DROITS.md)

Fonds et axes adaptés du projet, © [contributeurs OpenStreetMap](https://www.openstreetmap.org/copyright), ODbL 1.0. Ciels de Poly Haven sous CC0, référencés dans [le catalogue](Atelier/lumieres.json). Les droits antérieurs et ceux des tiers restent applicables.

