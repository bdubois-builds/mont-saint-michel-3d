# Du cloître au réfectoire

[Visiter en ligne](https://bdubois-builds.github.io/mont-saint-michel-3d/visite-cloitre.html) · [Mesurer le portail](https://bdubois-builds.github.io/mont-saint-michel-3d/visite-cloitre.html#portail) · [Carnet de restitution](Carnet-Cloitre.pdf) · [Plan et coupes A3](Plan-et-coupes.pdf) · [Dessins DXF et cotes](Plans)

[![Galerie orientale, vue du côté du préau](Rendus/Film-27-217.jpg)](https://bdubois-builds.github.io/mont-saint-michel-3d/visite-cloitre.html)

Le chemin commence entre le préau et le mur du réfectoire. Il longe les deux rangs de colonnettes, tourne dans la galerie orientale et traverse le pignon ouest de plain-pied. Le retour devant les tables centrales prolonge la visite vers la salle des Hôtes et l’Aumônerie.

## Suivre la caméra

- [Scène 27 autonome](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/Interieurs/Cloitre/Visite-du-Cloitre.blend) pour Blender 4.5 LTS. Ouvrir et lancer la lecture avec la barre d’espace. L’animation de 8 min 20 s comporte 12 000 images à 24 i/s. Cycles est réglé à 2 560 × 1 440 et 192 échantillons pour la production.
- [Version hors ligne](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/Interieurs/Cloitre/Parcours.html). Enregistrer le fichier HTML puis l’ouvrir localement. Les 105 vues fixes se parcourent sur sept plans. Le curseur de la coupe B–B donne la largeur disponible tous les centimètres entre 5 cm et 2,75 m au-dessus du sol.
- [Atelier à télécharger](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/Interieurs/Cloitre-Atelier.zip). L’archive réunit le lecteur, les documents, les mesures, les images, les crédits et les scripts. Les deux fichiers Blender se récupèrent séparément. Pour ouvrir le [master lié](Mont-Saint-Michel-Cloitre.blend) avec les neuf bibliothèques, suivre la [restauration complète](../Restitutions.md#retrouver-la-maquette-complète).

| Temps | Image | Repère |
|---|---:|---|
| 00 min 00 s | 1 | Galerie orientale |
| 00 min 09 s | 217 | Vue longitudinale des arcatures |
| 00 min 16,5 s | 397 | Axe du portail |
| 00 min 20 s | 481 | Dans l’embrasure |
| 00 min 22 s | 529 | Première vue dégagée du réfectoire |
| 00 min 48 s | 1 153 | Demi-tour près des tables |
| 00 min 54 s | 1 297 | Reprise de la scène 26 |

## Ce que vérifie le raccord

La galerie du modèle général est reprise dans la visite. Les piédroits, les claveaux de l’intrados et les dalles du seuil suivent le profil de l’ouverture existante. Les joints et la division des pierres sont interprétés. Un retour de lumière éclaire la sculpture sous le couvert. Le passage à la scène 26 conserve les 10 704 poses, les valeurs animées du ciel et l’exposition. La galerie, les maçonneries ajoutées et la lumière réfléchie peuvent modifier l’aspect des vues reprises.

Sur les 40,00 m ajoutés, les sondes au sol et sous l’intrados trouvent au minimum 2,67 m de hauteur libre. Le plus petit dégagement latéral échantillonné depuis la trajectoire vaut 0,66 m, près du banc. Les contrôles couvrent la caméra du parcours. Ils ne certifient ni l’accessibilité du monument ni les dimensions sur place.

- [Contrôle du master](Controle-master.txt) · [Contrôle de la visite](Controle-visite.txt) · [Contrôle du dossier](Controle-dossier.txt)
- [Inventaire des salles](Inventaire-3D.xlsx) · [Registre des passages](Passages.json) · [Trajectoire](Trajectoire.csv) · [Références et licences des photographies](References.csv)
- [Reproduire les calculs](Atelier/REPRODUIRE.md) · [Droits du modèle](Licences-modele.md) · [Crédits](Credits-modele.md)

## Superposer les prochains relevés

Le plan au 1:200 coupe les murs à 1,20 m du sol de la galerie. Les tables et bancs sont projetés depuis deux hauteurs distinctes. Le fond des [dessins](Plans) est extrait des maillages avant l’adoucissement des arêtes. Imprimer les deux feuilles A3 en taille réelle. Les unités DXF sont des mètres. Le plan XY, la coupe A–A en XZ à Y = 3,49 m et la coupe B–B en YZ à X = 15,45 m partagent le [repère des Hôtes](Releve-HT.json). Le sol nominal est à Z = 9,00 m au-dessus de cette origine, soit +78,36 m dans la maquette. Les coordonnées de la caméra dans Trajectoire.csv utilisent le repère propre au parcours. Pour les plans de ce tronçon, utiliser directement trajet_HT dans Releve-HT.json.

À 1,20 m du sol, la largeur brute de 1,56 m se réduit à 1,54 m entre parements sur B–B. La hauteur dans l’axe atteint 2,78 m sur cette coupe. Les décimales du [tableau](Plans/Mesures.csv) conservent le résultat numérique des intersections. La précision historique reste à établir.

Pour le futur contrôle, séparer les états datés et les projets de restauration. Aligner d’abord les murs porteurs, puis tester les axes et les seuils sur des points indépendants. Comparer le plan et les coupes avant d’inscrire une pièce manquante dans l’inventaire. Donner la source et la marge d’incertitude de chaque correction. Le passage V04–05, de l’abbatiale au cloître, est à examiner ensuite.
