# Les niveaux du flanc nord

[Suivre les profils](https://bdubois-builds.github.io/mont-saint-michel-3d/niveaux-nord.html) · [Carnet de neuf planches A3](Niveaux-Nord.pdf) · [Feuille de terrain](Fiche-terrain.pdf) · [Télécharger le dossier](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/Interieurs/Niveaux-Nord-Atelier.zip)

![Depuis le palier de l’Aquilon, rendu du nouveau master](Rendus/Aquilon.jpg)

## Ouvrir les scènes dans Blender 4.5 LTS

- **Escaliers.blend** est autonome. Les images 1 à 4 donnent une vue d’ensemble, la vis des Chevaliers, le degré de l’Aquilon et les retours des Hôtes. Les marches ont une teinte conventionnelle. Les courbes matérialisent les positions des caméras. La branche bleue commence au promenoir. Les sols et les témoins sont masqués par défaut. Réactiver les collections 02 et 04 dans le gestionnaire de scènes et les superpositions pour examiner les repères. Les mailles sont des extraits autour des trajets. Leurs bords libres sont des limites d’extraction.
- **Mont-Saint-Michel-Nord.blend** est une nouvelle version du master des Trente-Cierges avec 32 scènes. Il partage les neuf bibliothèques de visite existantes. Le ZIP contient le master et le programme de restauration. Après extraction, garder le dossier Niveaux-Nord et lancer `python3 Niveaux-Nord/restaurer_visite.py` depuis le dossier parent. Prévoir environ 1 Go libre pour les bibliothèques si elles sont absentes. Le programme vérifie les empreintes, respecte les fichiers existants et s’arrête en cas de conflit. La racine attendue est le dossier qui contient Niveaux-Nord, Aquilon, Merveille et les autres salles. L’option `--verifier` contrôle une installation. La version antérieure reste dans [Trente-Cierges](../Trente-Cierges).
- **Parcours.html** s’ouvre sans connexion. Choisir une volée, déplacer le curseur, utiliser les boutons d’une image ou lancer la lecture accélérée. Les numéros dans les scènes 27, 22 et 28 correspondent à la chronologie Blender d’origine. Le sondage 04 suit une ligne construite à l’entrée du cloître. La [branche filmée de 42 s](../Raccord-TC) reste un fichier séparé.
- Les [12 fichiers DXF](Plans) sont en mètres, à l’échelle 1. Les sept sections verticales se lisent du nord vers le sud. Dans les DXF de coupe, l’abscisse vaut −Y HT et l’ordonnée vaut Z du modèle. Les profils déplient les distances horizontales. Le carnet donne les échelles pour une impression A3 à 100 %.

## Décisions de restitution

| Raccord | Maquette | Lecture des documents | Suite |
|---|---|---|---|
| Promenoir et galerie des Chevaliers | +1,86 m puis −1,86 m | Environ 1,81 m jusqu’au palier de la figure 59 de Corroyer | Conserver 4 + 6 hauteurs à la montée et 10 à la descente |
| Promenoir et Aquilon | 6,36 m par 14, 9 et 13 hauteurs | 6,45 m sur la figure 31 qui a servi à la construction | Vérifier le premier et le dernier nez |
| Hôtes et palier du bas-chœur | +2,44 m | Environ 2,38 m sur la figure 58. Les photographies ne montrent pas entièrement les deux arrivées | Conserver provisoirement les 14 hauteurs par volée empruntée |
| Trente-Cierges moins Saint-Martin | −0,70 m | Environ +0,74 m sur la coupe T478, sous réserve d’identifier les mêmes sols | Mesurer les trois stations C, N et S avant de déplacer une crypte |

**Le point à résoudre est l’ordre des sols.** À X HT = 11,20 m, les rayons atteignent les Chevaliers à 70,3505 m, les Trente-Cierges à 70,3515 m et Saint-Martin à 71,0514 m. Ces décimales décrivent le calcul numérique. Les niveaux ne sont pas rattachés au NGF. Sur T478, le dénivelé nord moins sud se lit sur huit pixels. En déplaçant les deux traits de deux pixels en sens opposés à échelle fixe, la lecture varie d’environ 37 cm. Une déformation du tirage, une différence d’état ou une erreur d’identification ne sont pas couvertes par ce test. L’illustration G341 reprend Corroyer et ne constitue pas un second relevé. La coupe V par l’escalier est à 18,02 m de la coupe T suivant X. Rien ici ne fixe la position d’une nouvelle volée entre les deux.

## Correction des deux paliers

La sonde latérale de la scène 22, à +25 cm aux images 2 120 à 2 124, atteignait le blocage 114 mm sous une dalle par un joint large de 4 mm. Un objet de mortier commun aux douze scènes contenant les paliers comble les quatre joints intérieurs avec 9 mm de retrait. Cette profondeur est une hypothèse de finition. Le matériau vient de l’Aquilon. Les dalles, les marches, le niveau des cryptes, les caméras et les bibliothèques précédentes restent inchangés.

[Avant](Rendus/Avant.jpg) · [Après](Rendus/Apres.jpg) · [Contrôle au droit des quatre joints](Joints.csv) · [Vérification des scènes après réouverture](Controle-master.json)

## Lire les contrôles

- [Volées](Volées.csv) et [marches](Marches.csv) consignent 265 hauteurs de marche dans 25 volées distinctes. Les sept volées communes aux scènes 27 et 22 sont comptées une fois. Les deux volées parallèles des Hôtes sont distinctes.
- [Sondages bruts](Sondages.csv.gz) donne 77 280 verticales pour 15 456 images et 2 725 pour le sondage 04 avant correction. Les cinq changements de Z sont dans Controle-master.json. [Résultats](Resultats.json) et le lecteur les intègrent. Le dégagement vertical le plus faible est de 2,043 m à la traverse de porte occidentale du promenoir, scènes 27 et 22. Le passage de la scène 28 donne 2,216 m au minimum. Aux Gros Piliers, l’axe s’approche à 21,6 cm de la projection basse d’une pile à l’image 5 077. Les sondes extérieures de 25 cm rencontrent ce socle. Une enveloppe de rayon 25 cm autour du trajet au sol serait trop large à cet endroit.
- Les [128 repères de construction](Controle-seuils.csv) des treize liaisons sont testés sur la copie corrigée, indépendamment de la caméra. Quatorze repères tombent près d’une arête. [Appuis.csv](Appuis.csv) les décale pour viser le niveau fini. Treize déports font 5 cm et celui de CH-CL 50 fait 10 cm. L’écart maximal à la cote théorique sur les appuis sélectionnés est de 16 mm. C’est un contrôle interne du modèle avec des points choisis pour retrouver sa cote. Il ne donne pas la précision historique du bâtiment.
- Pour le terrain, renseigner en mètres les dénivelées signées dans la [fiche PDF](Fiche-terrain.pdf). Enregistrer une copie en gardant les champs actifs. Lancer `python3 Atelier/boucle.py copie.pdf > mesures.csv` avec PyMuPDF. Le programme calcule la fermeture C → N → S → C et le dénivelé nord moins sud, sans ajuster les mesures ni exporter les observations libres.

Les [sources](Sources.csv), les [lectures graphiques](Niveaux.csv) et le [protocole de calcul](Atelier/REPRODUIRE.md) accompagnent la restitution. Les huit documents reproduits sont dans [Sources](Sources). Les deux vues de Jorge Láscar, H017 et H031, sont diffusées sous [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/). Les fichiers d’origine sont conservés et les cadrages du carnet sont indiqués. Voir aussi les [crédits](Credits-modele.md) et les [licences de la maquette](Licences-modele.md).
