# Le chevet de l’abbatiale · V39

Commencer par le [carnet de restitution](Choeur-V39.pdf). Extraire l’archive complète avant d’ouvrir [Comparer.html](Comparer.html) pour faire glisser le trait entre les deux états, à la souris, au doigt ou au clavier. Les liens sous l’image ouvrent les rendus 4K à leur taille native.

| Dans le comparateur | Ce qu’on peut observer |
|---|---|
| Pied des arcs | Les raccords entre la couverture, le mur, les appuis et le petit pinacle du premier plan |
| Pinacle E03 | Les deux étages de baies à droite du fût et la pierre dans les zones d’ombre |
| Verrières | Les assises de granite, les meneaux, les losanges et le plomb |
| Vue d’ensemble | Le chevet à côté du transept sous le ciel de la baie |

## Ouvrir la maquette

Depuis le dossier qui contient **Choeur**, exécuter `python3 Choeur/telecharger.py` avec Python 3.9 ou une version ultérieure. L’outil vérifie chaque bloc et les fichiers complets par SHA-256. Il refuse d’écraser une scène différente. Prévoir 1,2 Go pour les deux fichiers Blender. L’option `--verifier` contrôle les données sans reconstituer de fichier.

Ouvrir **Choeur/Scenes/Mont-V39.blend** dans Blender 4.5 LTS. Conserver **Tournage/Traverse-Tournage.blend** à côté du dossier **Choeur**. Le master inclut les reprises précédentes, y compris les Fanils, les trajectoires du film et la nouvelle couverture **V39 • Zinc du déambulatoire**. Les fichiers JPEG livrés sont des vues de contrôle. Les vidéos déjà publiées restent inchangées.

## Ce qui expliquait le décalage

La V37 a repris la pierre des pinacles et de leurs appuis. L’intervention de la V38 portait sur les Fanils. Le mur des baies avait conservé un traitement distinct. Un soleil très chaud lié à l’église haute s’éteint pour les images extérieures. Sa compensation restait appliquée aux rayons de caméra venant de l’extérieur. Elle retirait beaucoup plus de rouge que de bleu, en fonction de l’orientation de la face.

Dans la vue E03, le masque du parement donne **98 985 pixels** communs aux deux états. Dans la passe diffuse de Cycles, les médianes RVB converties en sRGB passent de **50, 55, 61** à **106, 100, 92**. Sur les pinacles et leurs appuis, la médiane reste à **130, 120, 103** après arrondi. Le parement conserve ainsi une nuance un peu plus sombre que les reliefs.

La médiane de l’éclairage diffus direct du mur varie de 0,72040 à 0,71726 en luminance linéaire, soit environ 0,44 %. Ces mesures isolent le facteur dominant de la différence. Les variations locales dues aux ombres, aux réflexions ou à la lumière indirecte persistent. Les chiffres sRGB décrivent la passe de couleur diffuse, sans appliquer le contraste AgX du rendu final. Ils ne donnent pas la couleur physique du granite réel.

## Deux interventions locales

- **Maçonnerie.** Dix copies locales de matériaux sont affectées à 22 objets du chœur. Le masque de compensation suit le paramètre de visibilité au rendu de « Soleil • lumière rasante ». L’état masqué, actif, puis masqué est vérifié après réouverture. Les nuances entre les blocs sont resserrées côté extérieur. Les UV, les normales et le relief des joints sont conservés. Les matériaux du verre et du plomb ne changent pas. Leur rendu peut varier légèrement par réflexion ou transmission.
- **Couverture.** Le dessus de la dalle à 90,57 m présentait 33 faces planes et une patine de zinc sans joints. La coupe des volumes à 90,62 m détermine le contour de la nouvelle peau. Elle accompagne les pans droits puis l’arrondi du chœur. Les 350 feuilles occupent 342,10 m² dans le modèle. Les relevés suivent le pied des murs et des dix appuis isolés. Le zinc a une légère pente de 0,36 %, des joints debout de 37 mm, des agrafures et une patine orientée dans le sens de la pente. La sous-face et la balustrade d’origine sont conservées.

La surface, les cotes et les quantités sont celles de la maquette. L’emploi du zinc reprend le choix du modèle précédent. Le détail des relevés, les plis et la répartition des feuilles sont proposés, sans relevé de couverture à l’aplomb de cette terrasse. Les photographies servent à vérifier les rapports de tons et la silhouette. Les conditions d’éclairage varient selon la prise de vue.

## Sources et contrôles

- [Chevet et arcs-boutants](https://github.com/bdubois-builds/mont-saint-michel-3d/blob/df96e2b8063737e41b942eefccf3cb5cdc70e6a2/Traverse/References/par-zone/abbaye/exterieur/chevet-arcs-boutants/manifest.csv), notamment `abbatiale-exterieur-fleche_009.jpg`, et [toitures et vues hautes](https://github.com/bdubois-builds/mont-saint-michel-3d/blob/df96e2b8063737e41b942eefccf3cb5cdc70e6a2/Traverse/References/par-zone/abbaye/exterieur/toitures-vues-hautes/manifest.csv), notamment `abbaye-exterieur-divers_053.jpg`. Les clichés consultés et les captures du projet ne sont pas redistribués dans l’archive.
- [Mesures EXR](Mesures/diffus.json) prises sur E03 à 1 080 × 1 920, 6 échantillons par pixel sans débruitage. Les masques de matériaux communs sont érodés d’un pixel en croix. Le fichier conserve les médianes des canaux ainsi que les luminances de la passe combinée, de l’éclairage diffus direct et de l’indirect.
- [Contrôle du master](Mesures/master.json) après réouverture avec exécution des scripts désactivée. Le test compare les coordonnées des sommets de 107 maillages existants, dont l’abbatiale, les Fanils et les pinacles, les 338 références d’images, les soleils à l’image 398 et la caméra à neuf instants du film de 2 304 images. L’assertion sur les sommets ne constitue pas une vérification de tous les maillages de l’île.
- [Rendus de contrôle](Atelier/angles.json) avec Blender 4.5.17 LTS, Cycles, OptiX, RTX 4090, 36 échantillons maximaux, débruitage et réglage AgX à contraste moyen-haut, exposition +0,20. Chaque paire a la même optique, le même point de vue et les mêmes paramètres lumineux. La vue E03 reprend la position de la V37, les vues larges et de détail reprennent les images 30 et 150 du travelling. La vue sur la terrasse est nouvelle.

## Reproduire les résultats

Le ZIP suffit pour comparer les vues hors ligne. Avec Pillow, `python3 Choeur/Atelier/verifier.py` vérifie aussi les empreintes et la concordance des réglages. Le master déjà préparé ne nécessite aucune extension Python supplémentaire pour son ouverture.

Pour une nouvelle construction depuis V38, utiliser Python 3.11, bpy 4.5.17, NumPy 1.26.4 et Shapely 2.1.2. Depuis un dossier de travail contenant **Choeur**, lancer les commandes suivantes dans une copie de travail. Les commandes de rendu attendent un GPU CUDA ou OptiX. Le script de mesure utilise également OpenEXR 3.4.4.

```sh
python3 Choeur/Atelier/charger.py
mkdir -p Choeur/Scenes
python3 Choeur/Atelier/assembler.py Fanils/Scenes/Mont-V38.blend Choeur/Scenes/Mont-V39.blend
python3 Choeur/Atelier/photographier.py Avant 3840 36 E03 Terrasse Ensemble Baies
python3 Choeur/Atelier/photographier.py Finition 3840 36 Terrasse E03 Baies Ensemble
python3 Choeur/Atelier/mesurer.py
```

Les scripts de rendu ouvrent la V38 vérifiée et appliquent en mémoire la même transformation que l’assembleur pour la V39. Le champ `source` des prises désigne ce fichier initial. Les sorties de rendu vont dans **photos**. L’assembleur refuse de remplacer un master existant et actualise son bilan. Les empreintes fournies concernent la livraison d’origine. La réécriture par Blender peut changer l’empreinte binaire.

[Conditions d’utilisation et crédits](DROITS.md)

