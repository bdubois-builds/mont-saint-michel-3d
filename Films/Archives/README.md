# Entre la pierre et la lumière

[Catalogue des 53 originaux](Catalogue.md) · [Table pour Excel](Catalogue.csv) · [53 copies de montage](Proxies)

Les 53 vidéos d'origine sont conservées sans réencodage dans 190 blocs. Depuis ce dossier avec Python 3.9 ou plus récent, utiliser la première commande pour retrouver le master nocturne ou la seconde pour restaurer tous les fichiers.

```sh
python3 restaurer.py index.json Films --video La-Veille-4K.mp4
python3 restaurer.py index.json Films
```

Les fichiers sont contrôlés par leur empreinte SHA-256. Conserver les sous-dossiers Plans et Blocs. Les deux montages du triptyque se trouvent dans Films, les versions avec son mixé et les pistes séparées portent respectivement les noms Triptyque.otio et Triptyque-Pistes.otio. Ouvrir la timeline après restauration de Sous-les-ogives.mp4, Le-Large.mp4 et La-Veille.mp4.
