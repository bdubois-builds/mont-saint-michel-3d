# Corrections ciblées : tour de croisée et cloître

Branche `fix/fleche-cloitre`. Ces corrections font suite au banc d’essai photographique (paires 17, 18 et 19, PR #1).
Tous les rendus sont faits en Workbench, à 1280 × 720 au plus. Les avant et après utilisent les mêmes caméras.

## 1. Tour de croisée (paire 17) : corrigée

**Ce qui était faux.** Le beffroi modélisé (« Tour de la croisée • Est/Nord/Ouest/Sud ») commence à 104,95 m. En dessous, la tour se réduisait à deux choses :

- la bande sombre et floue du scan « Flèche et clocher » ;
- les faces extérieures nues des murs intérieurs de la croisée. L’arc triomphal (jusqu’à 102,38 m et 9,7 m de l’axe), l’arc oriental et les supports des bras du transept dépassaient des toitures et formaient un grand pan uni devant la tour.

**Ce qui est modélisé.** Le nouvel objet « Tour de la croisée • registre inférieur » (collection *Abbaye*) est construit par `Traverse/Construction/tour_croisee.py`. Il occupe la hauteur 98,40 à 104,95 m, sur le même prisme que le beffroi. Les plans des murs sont mesurés sur le beffroi : u ±6,34, v ±5,44.

Sur chaque face, il comporte :

- un second rang de 3 fenêtres en plein cintre, d’un jour de 0,92 m (appui 101,05, naissance 103,30, sommet 103,76). Leurs axes sont alignés sur les grandes baies (±3,06 m au sud et au nord, ±2,66 m à l’ouest et à l’est) ;
- un ébrasement de 0,55 m ;
- des colonnettes avec base, chapiteau et tailloir ;
- une archivolte torique et un bandeau ;
- des chaînes d’angle ;
- une corniche à modillons sous le beffroi.

Les matériaux sont ceux du beffroi : granit, et noir pour le fond des baies.

**Nettoyage limité au prisme de la tour.**

- Le script retire des scans les faces entièrement enfermées dans la tour entre 98,4 et 105 m : 2 290 faces de « Flèche et clocher » et 2 369 faces de « Abbatiale ».
- Il retire aussi les morceaux de murs intérieurs qui dépassaient des toits hors du prisme de la tour. Ce sont les faces situées au-dessus de 96 m et sans toiture au-dessus d’elles, testées par un lancer de rayon vertical. Elles ont d’abord été recoupées sur une grille de 0,5 m.

| Objet | Faces avant | Faces après | Faces retirées |
|---|---|---|---|
| Arc triomphal | 54 094 | 60 414 | 20 542 |
| Arc oriental | 57 650 | 83 587 | 15 617 |
| Supports des bras du transept | 29 834 | 41 210 | 3 368 |
| Supports des bras du transept.001 | 29 760 | 41 990 | 3 446 |

Le nombre de faces augmente malgré les retraits parce que la recoupe ajoute des faces. Les parties vues de l’intérieur de l’église sont conservées : elles se trouvent sous une toiture ou dans le prisme de la tour.

**Ce qui n’a pas été changé, parce que c’était juste.**

- *Pyramide « deux fois trop haute »* : l’écart venait de la perspective. La caméra du chevet était mal appariée à une photo prise du sud-ouest. Avec une caméra appariée (fleche_064) et des vues orthographiques, la pyramide correspond.
- *Hauteur totale « environ 170 m »* : ce chiffre courant est faux. Le relevé Dupont donne :
  - 78,60 m au seuil de l’abbatiale ;
  - +34,70 m jusqu’au pied de la flèche ;
  - +39,80 m jusqu’à la plateforme de la statue ;
  - 4 m de statue.

  Cela fait 157,1 m au-dessus du niveau moyen de la mer, soit environ 158,6 m NGF dans le repère du modèle. Le modèle, calé sur le LiDAR, place le sommet du scan à 154,71 m et le haut de l’Archange à 158,72 m.

**Triptyques (avant / après / photo)**

- `17_clocher_registre-inferieur_depuis-sud-ouest.jpg` : caméra appariée à fleche_064.
- `17_clocher_face-sud-rapprochee.jpg`
- `17_clocher_elevation-ouest.jpg` : vue orthographique.

**Écarts restants**

- La hauteur et la largeur des fenêtres basses sont restituées d’après les photos et le scan. Elles ne viennent pas d’un relevé coté. Elles sont donc à vérifier sur un relevé.
- Les grandes baies du beffroi sont un peu larges : jour d’environ 1,37 m dans le modèle contre environ 1,06 m mesuré sur photo. Elles n’ont pas été retouchées.
- Une petite zone recoupée de l’arc triomphal reste visible en dents de scie au pied de la face sud-ouest, vue de très près.
- La couleur reste celle du granit du beffroi en Workbench. Le rendu Cycles n’a pas été vérifié.

## 2. Cloître (paires 18 et 19) : vérifié, géométrie non modifiée

Les constats du banc d’essai sur les colonnettes ne résistent pas à la vérification :

- **Diamètre.** Le fût mesure 10,9 cm dans le générateur (`Historique/Cloitre/scripts/arcades.py`, r = 0,0545). Sur la photo frontale cloitre_078, on mesure environ 11,2 cm. L’effet « deux à trois fois trop épais » vient de la caméra « 02 • En quinconce », placée à quelques dizaines de centimètres des colonnes avec un objectif de 31 mm. Il disparaît avec un recul de 3 m (voir `18-19_cloitre_verification-sans-modification.jpg`). La valeur de 15 à 20 cm parfois citée contredit cette mesure.
- **Nombre.** Le modèle compte 137 colonnettes en quinconce, réparties en travées de 21, 13, 21 et 15. Le dossier de presse du CMN (2017) donne aussi 137.
- **Couleur.** Les fûts d’origine sont en marbre de Purbeck, gris-vert sombre. Ceux restaurés au XIXᵉ siècle sont en poudingue pourpré de la Lucerne. Les arcs sont en calcaire de Caen. Le brun-pourpre du modèle correspond aux fûts restaurés, qui sont majoritaires ; des colonnes « claires » seraient fausses.

Aucune modification n’a donc été faite au cloître.

Écarts qui restent ouverts, hors du périmètre de cette PR :

- le relief des feuillages des écoinçons ;
- les chapiteaux, un peu forts sous la caméra rapprochée ;
- la voûte lambrissée, ici rendue nervurée ;
- le jardin.

## Reproduire

Le script s’applique au fichier assemblé, après `achever.py` :

```
blender -b Traverse.blend --python-exit-code 1 -P tour_croisee.py   # CIBLE=chemin de sortie, ENREGISTRER=0 pour ne pas enregistrer
```

Contrôle fait sur une copie :

- objets 4 865 → 4 866, maillages 1 329 → 1 330 ;
- matériaux (564) et images (54) inchangés ;
- sur 105 collections, seule *Abbaye* change (+1 objet) ;
- seuls les 6 maillages cités ci-dessus sont modifiés, tous à utilisateur unique.

Les outils de rendu et de comparaison sont dans `outils/`.

Le fichier `.blend` corrigé n’est pas versionné. L’archive de la maquette (release) n’a pas été mise à jour.
