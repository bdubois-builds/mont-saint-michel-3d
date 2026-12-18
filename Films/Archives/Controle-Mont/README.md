# Mont-Saint-Michel · Altitudes, murets et terrasses

[**Carnet illustré**](Controle-Mont.pdf) · [**Carte interactive à télécharger**](Carte.html) · [**Repères dans Blender**](Reperes.blend) · [**Ordre de reprise des murs**](Mesures/priorites.csv) · [**Écarts LiDAR**](Mesures/ecarts.csv)

![Carte des zones à examiner, avec le relief de la maquette](map1250.png)

## Par où commencer

**Saint-Pierre, M12.** Les cinq paires de dalles contrôlées sur ce linéaire s’intersectent. Le jeu médian en plan est de −4,3 cm et le décalage de hauteur médian de 2 cm. Vérifier le soutien du terrain, choisir le couronnement à conserver et contrôler les deux extrémités depuis le chemin. Revoir ensuite M02 et M09 au sud du bourg, puis M03 au nord-est.

**Tour Basse, L01.** Le modèle prolonge le pavage à 16,76 m, le laser retrouve la plateforme à 12,58 m. Les deux bandes donnent un écart de +4,18 m. Refaire la liaison à la plateforme en gardant le niveau du chemin à l'ouest. Comparer les vues proches des images 617, 768 et 788 du parcours V25. Contrôler les volumes manquants possibles L02 et L03 avant de retravailler la pente.

**Jardin sud, M57.** La variante de la PR 38 écarte 111 paires proches du relevé précédent. Les deux tracés plus bas vers la baie restent à relire. Une faible intersection est localisée entre M8019 et M12952 à X = −4,08 m et Y = −84,44 m. Le mur médian du palier, entre escalier et passage, joue un rôle distinct.

## Lire les résultats

- Télécharger Carte.html et ouvrir le fichier dans un navigateur. Il fonctionne hors ligne. Utiliser les onglets Murs et LiDAR, rechercher un repère, sélectionner une paire et la cadrer. Les 182 zones murales et les 53 écarts d’altitude sont explorables.
- Ouvrir Reperes.blend dans Blender 4.5 LTS. Les images 1 à 10 donnent accès au Mont, à L01, L02, M02, M09, M12, M03, M57, M27 et L09. Les collections permettent d’isoler les diagnostics. Le relief de lecture est simplifié à 40 cm et les rubans de couleur matérialisent les axes. Les largeurs originales et les cotes sont dans les tableaux.
- Sur la V39 avec le jardin, 87 paires de dalles se recoupent dans 41 zones. Les 20 paires avec mêmes extrémités en plan peuvent avoir des hauteurs différentes. Les [axes confondus](Mesures/axes-confondus.csv), [contacts](Mesures/contacts-M.csv) et [axes des murs](Mesures/axes-M.csv) donnent les identifiants et coordonnées. Les colonnes collisions et mixte séparent les conflits testés des autres profils.
- Le [contrôle des parois](Mesures/parois.csv) et les [faces coïncidentes](Mesures/coincidences.csv) incluent les intérieurs et les massifs enterrés. Les joints entre éléments voisins, les doublages et les parements comptent parmi les contacts normaux. L’analyse ne qualifie pas chaque contact de mur à retirer.
- Pour la V39, 38 écarts sur 53 sont concordants sur les deux bandes de vol. Les [sondages verticaux](Mesures/couches.json) permettent de lire les surfaces présentes en certains points. Les valeurs positives de l’écart désignent une surface Blender plus haute. Les correspondances d’objet et la classification laser restent à vérifier sur les photos, notamment au droit des ruelles et des surplombs.

Aucun mur n’est déposé dans cette étude. Le [protocole et le test avant rendu](Methode.md) expliquent comment détecter une nouvelle superposition. Le master, le film et l’étude du jardin restent inchangés.

[Sources IGN](Droits/IGN.md) · [Crédits](Droits/Credits-modele.md) · [Droits](DROITS.md) · [Empreintes](SHA256SUMS)

© IGN, LiDAR HD, mission 25LHDEE du 4 mars 2026, édition du 20 novembre 2026, Licence Ouverte 2.0. Géométries issues de Mont-Saint-Michel — La Traversée, V39 et étude du jardin sud. Adaptation en relief de contrôle et mesures de comparaison.
