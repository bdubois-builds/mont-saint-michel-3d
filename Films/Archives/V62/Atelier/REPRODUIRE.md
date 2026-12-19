# Reconstituer la version 62

Les mesures portent sur les géométries évaluées de Blender. Les cartes de circulation décrivent les axes du fichier local. Elles ne représentent pas un parcours public officiel. Les coordonnées X, Y, Z sont en mètres dans le repère du projet.

## Installation

Le téléchargement par `telecharger.py` fournit la scène montée, les versions sources et le dossier de vérification. Le script peut être utilisé sans Blender pour assembler les données. Pour reconstruire la géométrie, utiliser une copie du dossier, conserver les dépendances et placer le fichier V62 déjà livré ainsi que les sorties de contrôle à part. La commande de construction refuse d’écraser une scène existante. Les fichiers produits lors d’une reconstruction peuvent varier au niveau binaire, y compris à géométrie égale.

L’atelier de calcul utilisait Python 3.11, bpy 4.5.17 LTS, NumPy 1.26, SciPy, Shapely 2.1 et Pillow. Pour recréer les comparatifs, utiliser Cycles avec OptiX. Les mesures géométriques ne nécessitent pas le GPU. Tous les chemins de commande sont relatifs à la racine du dossier V62. Les commandes supposent un environnement de développement où les dépendances sont disponibles.

## Mesures et géométrie

```sh
mkdir -p Controle Photos Comparaisons
python Atelier/reseau.py Village/Scenes/Venelles.blend avant
python Atelier/laterales.py Village/Scenes/Venelles.blend avant
python Atelier/mont.py Village/Scenes/Voirie.blend
python Atelier/reseau.py Village/Scenes/Voirie.blend apres
python Atelier/laterales.py Village/Scenes/Voirie.blend apres
python Atelier/raccords.py avant apres
python Atelier/verifier.py Village/Scenes/Voirie.blend
python Atelier/trajectoires.py Village/Scenes/Voirie.blend
python Bureau/parements.py
python Bureau/limites.py
python Bureau/berges.py
python Bureau/reste.py .
python Bureau/deplacer.py Village/Scenes/Voirie.blend
```

Le dernier contrôle crée des liens physiques dans un dossier temporaire `Sauvegarde/V62` sur le même volume. Partir d’un dossier temporaire vierge. La scène y est rouverte et chaque bibliothèque doit se résoudre sous la nouvelle racine.

- `doublons.py` reprend les recouvrements et les retours en T, puis `chaperons.py` traite les raccords admissibles et soude les sommets. Les exclusions et les points repris sont consignés dans `Controle/etude.json`. `audit-double.json` conserve la note de diagnostic de la première étape sur l’extraction V61.
- `parements.py` vérifie indépendamment la scène rouverte sur une sélection plus large de maillages visibles nommés, dont les ajouts V62. Parmi les 1 705 376 faces des 300 objets contrôlés après reprise, 711 179 dépassent le seuil de 30 cm². Aucune paire exacte de même orientation n’a été détectée. Les 1 113 paires orientées en sens opposés sont comptées séparément. Deux volumes peuvent coïncider partiellement sans présenter de faces identiques.
- `mobilier.py`, `elagage.py`, `retours.py`, `rives.py`, `lisiere.py`, `portillon.py` et `voirie.py` portent les interventions locales. Les pièces communes des versions précédentes sont liées. Seules les ressources modifiées sont copiées pour cette version.
- `itineraires.py` modifie les courbes de circulation. Le nombre de stations varie légèrement lorsque le tracé évolue. Comparer les profilés d’après leur position, et non par simple égalité des indices de station.
- `reseau.py` examine le premier contact depuis +1,80 m jusqu’à −56 cm. Le couloir central est sondé sur l’axe et à ±30 cm. Le seuil bas est −36 cm, le seuil haut +40,2 cm et le seuil de ressaut 24 cm. Les pentes sont signalées lorsque la composante verticale absolue de la normale reste inférieure à 0,55 sur plusieurs stations. Un vide, un appui bas, une surélévation ou un ressaut est prioritaire sur l’axe ou quand il se répète sur la même bande. Les feuilles sont distinguées du bâti.
- `laterales.py` vérifie trois segments transversaux à +0,50, +1,05 et +1,65 m du tracé et un segment longitudinal à +1,05 m. Les groupes de contacts et les profils verticaux restent deux mesures distinctes.
- Les rives théoriques à ±42 % de largeur ont leur propre vérification. `limites.py` sonde jusqu’à 12 m sous la voie pour identifier le niveau inférieur, puis `berges.py` mesure les parois entre l’axe et ces points. Un point extérieur peut surplomber un escalier, sortir du gabarit des murs ou correspondre à un vrai manque de matière. Les réserves sont repérées dans `Controle/rives.csv`.

## Comparaisons

```sh
python Atelier/ciels.py
python Bureau/cadres.py Village/Scenes/Venelles.blend Comparaisons 3840 80 VR01 VR02 VR03 VR04 VR05 VR06 VR07 VR08
python Atelier/prises.py Village/Scenes/Voirie.blend Photos 3840 80 VR01 VR02 VR03 VR04 VR05 VR06 VR07 VR08
```

Les scripts réservent les vues à décor réduit aux essais de cadrage de moins de 1 200 px. Les comparaisons 4K utilisent la scène complète. Ne pas réutiliser les identifiants de caméras d’anciennes scènes liées. Les fichiers JSON associés à chaque vue donnent la focale, la lumière et l’empreinte de l’image.

## Plan et carnet

```sh
python Bureau/sondage.py
python Bureau/traits.py
python Bureau/relief.py Village/Scenes/Venelles.blend
python Bureau/toitures.py Village/Scenes/Voirie.blend
python Bureau/reperes.py .
python Bureau/atlas.py .
python Bureau/test_atlas.py .
python Bureau/carnet.py .
```

Le fond des toitures du village est fourni dans `Bureau/fond.json`. Les traits des murets V61 servent à se repérer. Les contours et les axes ne constituent pas une mesure du linéaire des murs. Les tests utilisent Playwright et Chromium hors ligne. Pour le PDF, prévoir ReportLab et les polices Liberation Serif et Open Sans sous le chemin Linux indiqué dans `Bureau/carnet.py`. Les cartes du carnet et de l’atlas reprennent les données créditées dans le fichier de présentation.

