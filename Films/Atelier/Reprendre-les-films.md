# Reprendre les films

Les deux montages sont à 24 images par seconde. Les feuilles de montage FFconcat dans `Films/Montage` alignent les parties ProRes issues du rendu distribué. Les identifiants des 13 plans et leurs bornes figurent dans [le guide de montage](../../CLAUDE.md).

Installer FFmpeg et ffprobe, puis exécuter ces commandes depuis la racine du dépôt. Elles restaurent les images et les sons, puis recréent les deux montages publics dans un dossier neuf.

```sh
python3 recuperer.py --groupe rushes son --destination .
python3 Films/Atelier/Production/monter.py Films lent --sortie remontage
python3 Films/Atelier/Production/monter.py Films drone --sortie remontage
```

Pour remonter les plans à la main, importer la timeline [Sous le chœur](../Montage/Sous-le-choeur.otio) ou [Vol sacré — ambiances](../Montage/Vol-sacre-ambiances.otio) dans un éditeur compatible OpenTimelineIO après restauration des groupes `rushes` et `son`, puis relier les médias aux dossiers `Films/Plans/` et `Films/Audio/` si l’éditeur le demande. Chaque timeline contient une piste vidéo à 24 i/s, un repère au début de chaque plan et le WAV stéréo calé à zéro, avec les cartons à superposer et leurs fondus fournis séparément dans [les calques contemplatifs](../Montage/titres/1920x1080/) et [ceux du vol](Edition-ambiances/).

La commande `lent` produit le MP4 et le master de *Sous le chœur*. Elle remplace les sorties portant déjà ces noms. La commande `drone` produit le WAV, le MP4 et le master de *Vol sacré — ambiances* et demande un nouveau dossier si ces sorties existent déjà. Sans `--sortie`, les fichiers sont écrits directement dans `Films/`. La [notice de l’édition du vol](Edition-ambiances/README.md) donne la commande de vérification des images et du son. Les cartons fournis dispensent de régénérer les calques sur le poste de montage.

Avec Python et NumPy installés, `python3 Films/Atelier/Production/controler_prores.py Films --masters remontage --sortie controle` vérifie les deux masters avec les rushes. Pour examiner le MP4 du vol, utiliser `python3 Films/Atelier/Production/controler_films.py drone remontage/Vol-sacre-ambiances.mp4 controle` avec Pillow. Le rapport distingue les erreurs techniques des coupes et des mouvements rapides à revoir à l’œil. Sur macOS avec Pillow, `python3 Films/Atelier/Production/titres.py cartons --apercus docs/images` recrée les quatre calques et une planche d’aperçu aux dimensions de sortie.

Pour changer de point de vue, ouvrir la maquette et y reprendre une caméra de la bibliothèque des deux films. Le fichier des caméras contient les trajectoires, focales et marqueurs. Pour un rendu automatisé, copier le dossier `Films/Atelier/Production` sous le nom `production` à côté de `Traverse.blend`. Depuis ce dossier contenant la maquette, rendre un essai de la nef ainsi :

```sh
blender -b -t 8 --disable-autoexec Traverse.blend --python-exit-code 1 -P production/rendre.py -- lent 4 120 167 1920 24 epreuve --linear
```

Le préréglage de production sélectionne une carte NVIDIA compatible OptiX. La scène reste éditable dans Blender sur les autres machines. Le PNG utilise AgX, l’OpenEXR demi-précision conserve la lumière linéaire, et le montage de diffusion utilise Rec.709. La marée et les éclairages sont ceux de cette mise en scène.
