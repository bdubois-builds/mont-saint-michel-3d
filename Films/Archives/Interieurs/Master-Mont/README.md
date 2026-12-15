# Mont-Saint-Michel • Master Blender 4.5 LTS

[**Télécharger le fichier Blender complet**](https://bdubois-builds.github.io/mont-saint-michel-3d/master-saint-martin.html) · [Ouvrir la crypte seule](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/65b8c9fc01176f420e4bcd1aadc5344e29ebcbc6/Films/Archives/Interieurs/Saint-Martin/Crypte-Saint-Martin.blend) · [Dossier de travail](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/65b8c9fc01176f420e4bcd1aadc5344e29ebcbc6/Films/Archives/Interieurs/Saint-Martin-Atelier.zip)

[![Vue du sanctuaire depuis l’entrée de la crypte](../Saint-Martin/Rendus/Vue-01.jpg)](https://bdubois-builds.github.io/mont-saint-michel-3d/master-saint-martin.html)

Le master contient les douze scènes et leurs images. La scène **00 • Le Mont • master** rassemble les objets du Mont. **10 • Saint-Martin • Vues** donne directement accès à la nouvelle salle. Voir la [notice de la maquette](LIRE-MOI.md), les [contrôles](Controle.txt), le [carnet](../Saint-Martin/Carnet-Saint-Martin.pdf) et les [coupes](../Saint-Martin/Plan-et-coupes.pdf).

## Récupérer le master

Sur ordinateur, le bouton de la [page de téléchargement](https://bdubois-builds.github.io/mont-saint-michel-3d/master-saint-martin.html) reconstitue le fichier en mémoire. L’archive ZIP de Saint-Martin contient la crypte, les vues, les scripts et les contrôles. Le master de 797 Mo se télécharge séparément.

Pour utiliser moins de mémoire, enregistrer [telecharger.py](telecharger.py) avec le bouton de téléchargement de GitHub et l’exécuter dans le dossier souhaité. Python 3.9 ou supérieur suffit. Le script utilise les blocs locaux d’un dépôt complet ou télécharge les blocs manquants depuis la révision vérifiée. Il vérifie chaque bloc puis le fichier final et préserve toute autre version déjà présente.

```sh
python3 telecharger.py
```

Dans une copie locale du dépôt, lancer la même commande depuis `Films/Archives/Interieurs/Master-Mont`. Avec les blocs locaux, le contrôle indépendant suivant reconstruit et vérifie les données en lecture seule.

```sh
python3 ../../restaurer.py ../../Master-Saint-Martin.json --verifier
```

## Données vérifiables

Le [manifeste](../../Master-Saint-Martin.json) réutilise 88 blocs de la V19 et 27 nouveaux blocs. Le transfert complet représente 958 Mo. Il produit **Mont-Saint-Michel-Master.blend** de 797 499 560 octets. Les blocs sont requis pour la récupération initiale. Le fichier Blender obtenu est autonome.

```text
SHA-256  caf60ee384c77b035e218daa5956cf900497fd2d90d470c750ef041c49018ff3
```

Les sources de la scène sont décrites dans [Sources-assemblage.csv](Sources-assemblage.csv). Les [crédits](Credits-modele.md) et [licences](Licences-modele.md) s’appliquent aux éléments intégrés. Les photographies sont documentées dans le [registre de Saint-Martin](../Saint-Martin/References.csv).
