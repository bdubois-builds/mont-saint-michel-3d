# Douze cadrages du Mont-Saint-Michel
### V57 et V58 · Le même point de vue avant et après les travaux

[Feuilleter le carnet de 19 pages](Douze-cadrages.pdf) · [De l’abbaye à la Grande Rue](Planche-01.jpg) · [Des jardins à la baie](Planche-02.jpg) · [Avant en 4K](Avant/) · [Après en 4K](Apres/)

La série reprend les douze vues à corriger dans [Les heures du Mont](../V57-Lumiere/). Pour voir rapidement les changements, commencer par la **couverture** dans A07, la **pelouse** dans J03 et la **transition** dans B07. Le sommaire du carnet est cliquable. Les liens vers les grands formats dans le PDF utilisent GitHub.

## Comparer localement

Ouvrir **index.html** après avoir décompressé tout le dossier. Le curseur déplace la limite entre les deux JPEG originaux. Les boutons sous l’image permettent d’agrandir exactement la même zone. La touche F agrandit la vue et Échap la réduit. Les flèches changent de cadrage ou déplacent le curseur quand il est sélectionné. Les touches 1 à 4 donnent accès aux quatre modes d’affichage.

Le bouton **Photo témoin** juxtapose le cliché et la V58. Les prises de vue réelles ont leurs propres axes, saisons et conditions de marée. Seuls les tirages 3D sont superposables. Consulter *Constat initial et limites* pour les hypothèses de chaque vue.

[Regarder-V58.html](Regarder-V58.html) permet aussi de télécharger un seul fichier et de le lancer dans un navigateur. Il contient les aperçus des rendus à 1 600 × 900 et les photos. Les liens vers les originaux 4K et le PDF demandent alors une connexion.

| Vue | Détail à examiner | V57 | V58 |
|---|---|---|---|
| A07 | Chevet, terrasse et chéneau | [Avant](Avant/A07.jpg) | [Après](Apres/A07.jpg) |
| I01 | Reflets dans la nef et contraste des bas-côtés | [Avant](Avant/I01.jpg) | [Après](Apres/I01.jpg) |
| E02 | Parapet devant la Merveille | [Avant](Avant/E02.jpg) | [Après](Apres/E02.jpg) |
| V02 | Ardoises, vantail et joint du perron de Saint-Pierre | [Avant](Avant/V02.jpg) | [Après](Apres/V02.jpg) |
| G04 | Store et vitrine des Lutins | [Avant](Avant/G04.jpg) | [Après](Apres/G04.jpg) |
| J01 | Tailles de pierres au coude de la montée | [Avant](Avant/J01.jpg) | [Après](Apres/J01.jpg) |
| J02 | Retour des murs et passage entre les plantes | [Avant](Avant/J02.jpg) | [Après](Apres/J02.jpg) |
| J03 | Sol et croix du jardin de Jérusalem | [Avant](Avant/J03.jpg) | [Après](Apres/J03.jpg) |
| J07 | Palier et quatre bancs du jardin sud | [Avant](Avant/J07.jpg) | [Après](Apres/J07.jpg) |
| E04 | Joints du dallage et fil d’eau du chemin de ronde | [Avant](Avant/E04.jpg) | [Après](Apres/E04.jpg) |
| B05 | Traces de ruissellement sous la galerie | [Avant](Avant/B05.jpg) | [Après](Apres/B05.jpg) |
| B07 | Patine du mur des Fanils et de l’arc muré | [Avant](Avant/B07.jpg) | [Après](Apres/B07.jpg) |

## Provenance et contrôles

Les originaux V57 restent inchangés. Les douze nouveaux tirages proviennent de Blender 4.5.17 LTS, Cycles sur RTX 6000 Ada et OptiX, à 3 840 × 2 160 pixels natifs, 128 à 160 échantillons au maximum, neuf rebonds et débruitage OpenImageDenoise. Les JPEG en qualité 100 sortent du moteur avec la transformation AgX. Les cadrages, les ciels, le soleil et l’exposition sont conservés pour chaque paire. Dans la nef, les onze éclairages d’appoint font partie des éléments repris.

- [Contrôle des caméras](Donnees/Controle.csv) et fiches dans [V57](Donnees/V57) et [V58](Donnees/V58). À l’exception de la durée, du poids et de l’empreinte, tous les champs concordent pour chaque paire.
- [Travaux et limites de chaque vue](Donnees/Reprises.csv) et [coordonnées des détails](Donnees/Cadrages.json). Les coordonnées ont leur origine dans l’angle supérieur gauche des JPEG UHD.
- [Contacts dans Blender](Donnees/Contacts.csv). Un rayon part du centre de chacun des 140 pixels choisis. Il indique le premier objet rencontré par la caméra et, quand il est identifiable, son matériau. Les rayons peuvent rencontrer du verre ou des surfaces masquées au rendu. Ces sondages complètent la lecture des images.
- [Joints et profils](Controle/Raccords.json). Les vérifications sur les huit tronçons du jardin concernent les 207 jonctions intérieures aux tronçons. Pour J02 la distance est projetée suivant l’axe entre les extrémités des murs. Pour E04 les 36 sections décrivent le profil du fil d’eau. Les positions des petites coupes de schiste figurent [ici](Controle/Coupes.csv).
- [Tons mesurés](Donnees/Tons.csv). Les carrés sont centrés sur les pixels indiqués. La moyenne, l’écart type et le 95e centile portent sur les valeurs RVB du JPEG final pondérées par 0,2126 / 0,7152 / 0,0722. Ces valeurs décrivent l’image après transformation de couleur. L’éclairement réel du monument reste inconnu.
- Les cotes décrivent la maquette. Il reste à documenter le chéneau du chevet en plongée et à juger en mouvement le contraste entre les bancs et le chœur.

## Sauvegarder sur un SSD

Le ZIP de comparaison est autonome pour examiner les 24 tirages, le carnet et les références. Pour reconstituer ce dossier depuis GitHub, télécharger [sur_ssd.py](sur_ssd.py), puis lancer dans le dossier de destination avec Python 3.11 ou supérieur.

```sh
python3 sur_ssd.py
```

L’option `--images` ne récupère que les deux séries UHD et le manifeste. Le script contrôle les empreintes et conserve les fichiers existants. [SHA256SUMS](SHA256SUMS) couvre les fichiers du dossier de comparaison à l’exception du manifeste lui-même et de ce chargeur qui en contient l’empreinte. Depuis le dossier décompressé, `shasum -a 256 -c SHA256SUMS` permet de vérifier les fichiers sur macOS.

## Ouvrir la maquette complète

Les deux petites scènes de finition fournies dépendent de deux gros fichiers Blender conservés par blocs sur GitHub. Pour les enregistrer aussi sur le SSD, prévoir environ 1,36 Go supplémentaires. Depuis le dossier contenant ce fichier, lancer une fois la commande suivante avec accès au dépôt.

```sh
python3 telecharger.py
```

Ouvrir **Accords/Scenes/Mont-V58-Passage.blend** dans Blender 4.5 LTS. Conserver l’arborescence, y compris `Tournage/Traverse-Tournage.blend`. L’option `--verifier` contrôle les sources sans assembler les fichiers absents.

1. La base **Mont-V58.blend** rassemble les douze interventions. Neuf tirages utilisent directement cette scène.
2. **Mont-V58-Finition.blend** reprend la base et affine les toitures pour V02 et A07.
3. **Mont-V58-Passage.blend** réunit les étapes précédentes et les douze coupes de rive pour E04. Cette version contient 7 026 objets à l’image 398.

Dans un environnement de calcul avec Python 3.11, `bpy==4.5.17`, `numpy<2`, une carte NVIDIA compatible OptiX et ses pilotes, lancer par exemple `python3 Atelier/produire.py rendre V02 A07 E04`. Sans identifiants, les douze vues sont calculées. Le script récupère les ciels Poly Haven nécessaires, en contrôle les empreintes et écrit dans `Photos/`. Les dossiers `Avant/` et `Apres/` sont réservés aux originaux.

### Reconstruire à partir de V57

Pour refaire aussi les modifications de géométrie, partir d’un dossier de travail vide à côté des sources. Cette procédure télécharge la V57 et la bibliothèque de tournage, puis régénère les scènes et les mesures. Prévoir plusieurs gigaoctets libres.

```sh
mkdir Rejeu
cd Rejeu
python3 ../Atelier/telecharger.py
python3 ../Atelier/produire.py construire
python3 ../Atelier/produire.py finir
python3 ../Atelier/produire.py paver
python3 ../Atelier/verifier.py V57 V58 V58-Finition V58-Passage
python3 ../Atelier/raccords.py
python3 ../Atelier/produire.py rendre
```

Les coupes du chemin sont dans [decoupes.json](Atelier/decoupes.json). Le script facultatif [calepinage.py](Atelier/calepinage.py) permet d’en refaire le calcul avec Shapely 2.1.2. Les sauvegardes Blender et les calculs GPU peuvent varier d’une machine à l’autre. Les empreintes publiées permettent de retrouver les tirages livrés.

## Crédits et usage

[Conditions du projet](DROITS.md) · [Modèle et données](Droits/Credits-modele.md) · [Ciels Poly Haven](Droits/Ciels.md) · [Sources et licences des photographies](Donnees/References.csv) · [Licences préexistantes](Droits/)

Les clichés témoins conservent leurs droits propres. Les planches recadrent uniquement les rendus du modèle. Les auteurs et les liens de chaque photographie accompagnent les vues dans la galerie et en page 19 du carnet.
