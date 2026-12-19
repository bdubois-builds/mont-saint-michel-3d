# Le versant sud de l’abbatiale · V51

[Depuis la cour](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/etude/versant-sud-v51/Films/Archives/V51/Images/Grand-Gaultier.jpg) · [L’oratoire](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/etude/versant-sud-v51/Films/Archives/V51/Images/Grand-Oratoire.jpg) · [Carnet de 15 pages](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/etude/versant-sud-v51/Films/Archives/V51/Mont-V51.pdf) · [Extrait Blender](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/etude/versant-sud-v51/Films/Archives/V51/Midi-V51.blend) · [Atelier hors ligne](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/etude/versant-sud-v51/Films/Archives/V51/Mont-V51-Atelier.zip)

![La galerie de l’oratoire, les baies du collatéral et la tourelle](Images/V51-Oratoire.jpg)

## Voir et comparer

1. **Sur le Mont.** Ouvrir le carnet pour suivre la ligne du toit des anciennes infirmeries jusqu’à la tourelle du bras sud. La page 12 montre le décalage entre la perspective calculée et seize points lus sur un cliché pris depuis la cour. Les pages 13 et 14 donnent le profil de la couverture et les surfaces du relevé encore visibles.
2. **Avant et après.** Décompresser Mont-V51-Atelier.zip puis ouvrir Comparer.html dans un navigateur. Déplacer la séparation ou choisir une version entière. Les onze couples rendent les deux versions à exposition et cadrage identiques. Sélectionner la nef au soleil puis sous ciel diffus pour évaluer l’effet des ombres.
3. **Dans Blender 4.5.** Télécharger séparément Midi-V51.blend (environ 92 Mo) ou exécuter `python3 recuperer_extrait.py` depuis l’atelier. Les 17 images sont intégrées. Ouvrir la vue caméra et lancer la lecture de « Visite • Le long des baies ». Pour le second parcours, choisir « Visite • Autour de l’oratoire » comme caméra de scène. Chaque trajet dure 15 secondes à 24 images par seconde. Le cadrage de « Cour • Junghans » utilise le format 4:3.

L’extrait conserve les abords utiles aux gros plans. Au-delà, les volumes et le paysage sont partiels. Le montage complet reste disponible dans la scène du Mont.

## Récupérer le Mont complet

Décompresser l’atelier dans un dossier neuf du SSD avec 2 Go libres. Dans le dossier V51, lancer `python3 telecharger.py` avec Python 3.9 ou ultérieur. Conserver **Midi/Scenes/Mont-V51.blend** et **Tournage/Traverse-Tournage.blend** à leurs emplacements relatifs. Le téléchargement vérifie chaque bloc et chaque fichier. L’option `--verifier` permet un contrôle sans assemblage.

Empreinte SHA-256 du Mont complet · `2944d22a4662aa755b5ae88d5093f2eb0889eac8f2455c4185bdabd5f38d8a9b`

## Ce qui a changé depuis la V50

- **Nef et collatéral.** Quatre baies hautes ont reçu un parement appareillé, des jambages, des claveaux, des appuis et des plombs. Les trois ouvertures basses retrouvent leurs vitrages. Le retour du mur du Saut-Gaultier se décale progressivement pour dégager la dernière baie.
- **Transept et oratoire.** La verrière de l’orgue est dégagée. Le même matériau couvre les deux parties du fût. Les quatre arcades ouest et les six arcades sud de la galerie présentent des redents, des colonnettes et des retours taillés. Le couronnement se raccorde en onglet.
- **Anciennes infirmeries.** Le comble cintré suit quinze intervalles de pente. La lucarne, le chéneau, les grilles et les menuiseries des six baies sont construits en relief. Les couvertures reçoivent des rangs individuels d’ardoise et des raccords métalliques.

Les 22 groupes ajoutés rassemblent 18 429 pièces fermées et 477 024 triangles. La bibliothèque commune et le parcours existant de 2 304 images sont conservés. Les 450 sondes de baies ont retrouvé les mêmes premières surfaces après extraction. Le plus faible dégagement des caméras de visite est de 0,40 m devant la balustrade.

## Écarts au relevé

| Toiture | Premiers retours IGN | Médiane absolue V50 | Médiane absolue V51 | 90ᵉ centile V51 |
| --- | ---: | ---: | ---: | ---: |
| Infirmeries | 907 | 5,6 cm | 2,2 cm | 11,6 cm |
| Oratoire | 593 | 7,3 cm | 3,7 cm | 33,2 cm |
| Nef | 1 932 | 3,5 cm | 4,3 cm | 11,5 cm |
| Collatéral | 1 101 | 2,2 cm | 2,8 cm | 17,3 cm |

Le calcul utilise le même relevé pour le calage et la comparaison, avec un pas de 5 cm. Les médianes progressent sur le comble et l’oratoire. L’épaisseur des ardoises augmente légèrement l’écart sur les deux toits de la nef. Les rives restent à contrôler. Sur cinq projections, le matériau photographique passe de 855 254 à 571 536 pixels visibles, soit une baisse de 33,2 %. Le comptage dépend des angles de vue et ne mesure pas un pourcentage de monument achevé.

La profondeur de la galerie, le détail du plomb, le découpage des pierres, la couverture métallique et les grilles restent interprétés. Des portions du relevé subsistent sous les logis et sur les retours du transept. Les 16 repères de la photo ont un écart médian de 20,6 pixels sur 900. La perspective ne fournit pas une mesure physique de l’écart.

[Procédure et contrôles](Atelier/NOTICE.md) · [Photographies de référence](Droits/Midi.md) · [Droits](DROITS.md) · [Crédits](Droits/Credits-modele.md)

© IGN, LiDAR HD, 0367-6847, mission 25LHDEE, acquisition du 4 mars 2026, édition du 20 novembre 2026, Licence Ouverte 2.0.

