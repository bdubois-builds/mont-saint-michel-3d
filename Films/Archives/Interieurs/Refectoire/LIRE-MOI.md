# Du réfectoire à la salle des Hôtes

[Ouvrir la visite](https://bdubois-builds.github.io/mont-saint-michel-3d/visite-refectoire.html) · [Carnet illustré, 9 pages](Carnet-Refectoire.pdf) · [Inventaire](Inventaire-3D.xlsx) · [Autres salles](../Restitutions.md)

![Le berceau lambrissé et la galerie vue depuis le réfectoire](Rendus/Film-26-1.jpg)

### Parcourir les salles

- **Sans Blender**, ouvrir `Parcours.html` dans un navigateur. Les 89 vues fixes sont enregistrées dans le fichier. Les points des six plans et le profil de la descente suivent la caméra. Utiliser les flèches, le curseur ou le diaporama. La comparaison H031 reprend le calage photographique des portes des Hôtes.
- **Dans Blender 4.5 LTS**, ouvrir [Visite-du-Refectoire.blend](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/Interieurs/Refectoire/Visite-du-Refectoire.blend). Cette animation de 7 min 26 s à 24 images/s emporte les textures et la caméra. Pour isoler le raccord, régler la plage de rendu sur 1 à 2 208. L’image 2 209 retrouve la première pose de la scène 25. Les 8 496 poses suivantes reprennent le trajet vers les cryptes et l’Aumônerie.
- **Pour travailler sur les 30 scènes**, [restaurer le master et ses huit bibliothèques](../Restitutions.md#retrouver-la-maquette-complète) avant d’ouvrir `Mont-Saint-Michel-Refectoire.blend`. La scène 00 rassemble les décors, la 26 contient le parcours. Les fichiers Blender sont livrés séparément du [dossier de travail](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/Interieurs/Refectoire-Atelier.zip).

### Lire la restitution

| Temps | Image | Repère |
|---|---:|---|
| 00 min 00 s | 1 | Berceau en chêne et porte du cloître |
| 00 min 30 s | 721 | Première volée, vers la baie |
| 00 min 43 s | 1 033 | Retour le long du noyau |
| 00 min 54 s | 1 297 | Volée orientale des grandes portes |
| 01 min 01 s | 1 465 | Arrivée sous les ogives des Hôtes |
| 01 min 32 s | 2 209 | Reprise du parcours précédent |

Les deux plans du carnet se rejoignent au palier commun. Le dénivelé de 9 m, les 20, 18 et 14 hauteurs et les dégagements sont mesurés sur la maquette. Les deux volées hautes, le détail des parements, les éclairages de plinthe et la distribution des paliers relèvent d’une restitution à confronter aux coupes cotées. La volée voisine, empruntée vers les cryptes, compte également 14 marches. Elle est exclue des 52 marches de la descente.

La galerie du cloître se voit par l’ouverture ouest. La caméra ne franchit pas encore ce seuil. Avant d’ajouter le passage V05–06, recaler les niveaux, l’épaisseur de la maçonnerie et les emmarchements sur les nouveaux relevés, puis réexaminer les deux volées hautes de V06–07. La branche de l’Aquilon reste accessible dans la scène 22 du master.

### Vérifier ou reprendre

[Protocole de fabrication](Atelier/REPRODUIRE.md) · [Sources et droits des extraits](References.csv) · [Crédits du projet](Credits-modele.md) · [Passages](Passages.json) · [Contrôles du master](Controle-master.txt) · [Contrôles de la visite](Controle-visite.txt) · [Contrôle du dossier](Controle-dossier.txt) · [Empreintes](SHA256SUMS)

Les 20 images de contrôle calculées pour la scène 26 illustrent le nouveau trajet. Les 69 vues qui suivent proviennent des scènes 25, 24 et 23. Les fichiers `Trajectoire.csv` et `Coupe.json` conservent respectivement les poses complètes et les tracés de lecture. Les images du lecteur sont des épreuves Cycles. La scène est réglée pour une sortie en 2 560 × 1 440 à 192 échantillons maximum, sans piste son.
