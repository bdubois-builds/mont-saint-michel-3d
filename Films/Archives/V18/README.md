# Entre la pierre et la lumière · V18 · Le vol

[**Voir le film**](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/refs/heads/main/Films/Archives/V18/Projection-V18.mp4) · [Crédits](Credits.md) · [Français](Sous-titres-FR.srt) · [English](Subtitles-EN.srt)

![De la baie aux voûtes en douze images](Parcours-V18.jpg)

De 00:15 à 01:21, la caméra fait le tour du Mont, passe entre les colonnettes du cloître, monte vers la flèche et descend dans le village avant de rejoindre les voûtes de l’abbatiale. *Sous les ogives* et *Le Large* ramènent le regard vers la baie.

Cette version de travail dure 90 secondes à 24 images par seconde. Le MP4 propose deux pistes stéréo. La première contient la narration de synthèse en français. La seconde garde la musique et les ambiances seules.

## Choisir une copie

- [Copie de visionnage](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/refs/heads/main/Films/Archives/V18/Projection-V18.mp4) en 1 436 × 600, 56 Mo.
- Copie originale en 1 632 × 682, 154 Mo, avec chapitres et sous-titres intégrés. Le fichier dépasse la taille maximale d’un objet GitHub classique. Il est conservé en 19 blocs, sans réencodage.

## Récupérer l’original seul

[Télécharger telecharger.py](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/refs/heads/main/Films/Archives/V18/telecharger.py) dans le dossier de destination. Depuis ce dossier, lancer la commande suivante avec Python 3.9 ou ultérieur. Le script utilise uniquement la bibliothèque standard, vérifie chaque bloc puis l’empreinte du film complet.

    python3 telecharger.py

## Restaurer depuis une copie complète du dépôt

Depuis la racine du dépôt, cette commande fonctionne aussi hors ligne.

    python3 Films/Archives/restaurer.py Films/Archives/V18/index.json Rendus

Le fichier obtenu se trouve dans `Rendus/Montages/V18/Entre-la-pierre-et-la-lumiere-V18.mp4`. [Empreinte SHA-256](SHA256SUMS.txt) · [Index des blocs](index.json) · [Historique du film](../README.md)
