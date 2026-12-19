# Les seuils du village · V60

[Visite interactive à télécharger](Visite.html) · [Carnet illustré](Carnet.pdf) · [19 vues en 4K](Photos/) · [Scène Blender](Village/Scenes/Seuils.blend) · [Contrôles](Controle/) · [Conditions d’utilisation](DROITS.md)

Les trois lieux s’ouvrent dans **la même scène du Mont**. La salle de la Mère Poulard donne sur le boulevard de l’Avancée, la montée du verger mène au logis Tiphaine et les portes de Saint-Pierre donnent sur la nef. L’implantation et le dessin des pièces sont des hypothèses de restitution. Les photos historiques ou contemporaines prises comme repères restent distinctes des rendus.

## Voir les passages

Télécharger **Visite.html** avec le bouton de téléchargement de GitHub et l’ouvrir dans un navigateur. Les aperçus, le plan des caméras, les parcours et leurs profils sont intégrés au fichier. Le curseur situe la progression sur le plan. Dans les vues FA1 et FA3, le bouton Avant / Après permet de superposer les cadrages V59 et V60, y compris à la loupe. L’animation des traversées est dans Blender.

| Parcours | Images dans Blender à 25 i/s | Ce que suit la caméra |
| --- | ---: | --- |
| PO | 476–810 | Pavage du boulevard, seuil, salle et palier de service |
| PO-C | 811–894 | Bifurcation vers le garde-corps de la cuisine |
| SP1 | 895–1373 | Grande Rue, degrés du parvis et passage sous le porche |
| SP2 | 1374–1867 | Nef, chœur et chapelle latérale |
| TI | 1868–2619 | Grande Rue, escalier, logis, chambre et cabinet |
| CO1 | 2620–2772 | Terrasse de la maison 057 jusqu’au seuil fermé |
| CO3 | 2773–2889 | Cour en contrebas, deux paliers et onze marches |
| CO4 | 2890–3228 | Ruelle du Cimetière au pied de la maison 058 |

Les images 1 à 475 présentent les 19 appareils fixes, un par seconde. Pour marcher dans Blender, choisir le début de la prise, passer en vue caméra puis lancer la lecture. Chaque traversée est continue. La caméra change au passage d’une prise à une autre. Les deux cours restent des espaces distincts et leurs portes privées sont fermées.

## Ouvrir le modèle complet

**Blender 4.5 LTS** est recommandé. Le fichier Seuils.blend contient les nouvelles géométries et les caméras. Il utilise des bibliothèques liées des V19, V58 et V59. Prévoir environ 2 Go sur le disque. Le script de restauration vérifie les empreintes SHA-256 et préserve les fichiers locaux différents.

Depuis le Mac, ouvrir Terminal dans un dossier vide du SSD puis exécuter les commandes suivantes avec Python 3.11 ou ultérieur. Le téléchargement suppose l’accès au dépôt.

~~~sh
curl -fLO https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/V60/telecharger.py
python3 telecharger.py
python3 telecharger.py --verifier
~~~

Si ce dossier a déjà été téléchargé, commencer directement avec la deuxième commande. Ouvrir ensuite **Village/Scenes/Seuils.blend**. Conserver les chemins relatifs vers Village/Scenes, Accords/Scenes et Tournage. Le ciel intégré permet d’ouvrir la scène hors ligne. Les tirages utilisent les ciels HDRI et des expositions propres à chaque cadrage.

## Ce qui a été contrôlé

- [Huit profils](Controle/verification.json) totalisent 96,485 m de trajets cumulés. Les appuis sont échantillonnés sur neuf bandes, tous les 4 cm au plus, pour des largeurs de 60 à 74,6 cm. Les tests de dégagement atteignent 1,90 m. Les 21 816 points ont trouvé un support. Le plus grand écart longitudinal entre deux sondes voisines atteint 20,33 cm dans la cour basse.
- [Les caméras](Controle/cameras.json) sont contrôlées dans le fichier rouvert. Les profils mesurés, l’éventuel lissage vertical de la caméra et les axes de construction sont trois données distinctes.
- [Le détail de la reprise](Controle/etude.json) recense les anciens objets retirés de la scène, les copies locales et les coupes. Les anciennes bibliothèques restent intactes. Le dégagement d’un parement rapporté porte sur 363 fonds de baie de 22 maisons. 53 fonds étaient au moins partiellement masqués. La reprise concerne 54 baies dans six maisons, dont dix tableaux dans la ruelle des Cocus. Le [contrôle après réouverture](Controle/reouverture-baies.json) porte sur les 54 baies modifiées.
- Les [deux cadrages V59](Comparaisons/) partagent avec FA1 et FA3 les réglages de caméra et de lumière. Les autres vues sont des cadrages de la V60. Les JPEG de Photos sont des rendus Cycles natifs 3 840 × 2 160, à échantillonnage adaptatif plafonné à 80 échantillons par pixel.

Ces contrôles par sondage s’appliquent aux axes et maillages indiqués. Ils ne garantissent ni l’absence de contact hors de ces axes ni l’accessibilité du monument. L’accès au musée est repéré par [la parcelle](https://www.openstreetmap.org/way/41665649) et [l’escalier](https://www.openstreetmap.org/way/50505949). La chambre et le cabinet sont ajustés à l’enveloppe disponible. Les répartitions intérieures, l’armure, le décor, les paliers privés, les plantations et la porte de service de la maison 041 restent des interprétations. La V60 ne remplace pas un relevé métrique ou un contrôle LiDAR.

## Refaire l’étude

Voir [les commandes et les dépendances](Atelier/REPRODUIRE.md), le [registre des photographies](Controle/sources.json) et les [crédits de la V59](../V59/Droits/Village.md). Les vues du logis numérotées 122 à 132 dans les fichiers du fonds photographique correspondent aux identifiants P107 à P117 dans le catalogue. Le plan combine les voies du projet et une projection des pans de toiture de la V59.

Données cartographiques © [les contributeurs d’OpenStreetMap](https://www.openstreetmap.org/copyright), ODbL 1.0. Ciels HDRI Poly Haven, CC0. Les crédits et les droits des contenus antérieurs sont conservés dans [Droits](Droits/).

