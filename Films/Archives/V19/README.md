# Entre la pierre et la lumière · Vol V19

[**Voir la projection et télécharger les originaux**](https://bdubois-builds.github.io/mont-saint-michel-3d/vol-v19.html) · [Copie légère MP4](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/refs/heads/main/docs/Projection-V19.mp4) · [Version V18 avec son](../V18/README.md)

[![Vue du chevet et de la baie extraite du film V19](../../../docs/vol-v19.jpg)](https://bdubois-builds.github.io/mont-saint-michel-3d/vol-v19.html)

La V19 reprend le vol de la V18 sur la maquette révisée. Les deux originaux et la copie légère sont **muets**. Tous commencent à l’image zéro et durent 90 secondes à 24 images par seconde, soit 2 160 images en SDR BT.709. Pour le montage, utiliser le master.

**Musique · Mille ans de lumière** — Aligner le [WAV stéréo 24 bits à 48 kHz](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/refs/heads/main/Films/Audio/Vol-V19/Mille-ans-Vol-V19.wav) sur la première image du master. [Mix 5.1, écoute et 32 repères](../../Audio/Vol-V19/README.md) · [Montage OpenTimelineIO](../../Montage/Vol-V19.otio)

| Fichier | Format | Taille |
| --- | --- | ---: |
| Projection-V19.mp4 | Copie légère H.264, 1 920 × 804 | 71 Mo |
| Mont-Saint-Michel-V19.mp4 | Copie de visionnage originale H.264, 1 920 × 804 | 128 Mo |
| Mont-Saint-Michel-V19-Master.mp4 | Master HEVC 10 bits, 2 560 × 1 072 | 235 Mo |
| Traverse-Tournage.blend | Scène de jour avec ressources intégrées, Blender 4.5 LTS | 760 Mo |

[**Dossier de production**](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/refs/heads/main/Films/Archives/V19/Mont-Saint-Michel-V19-Dossier.zip) · [Comparatif V18 et V19 à ouvrir hors ligne](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/refs/heads/main/Films/Archives/V19/Comparer-les-vols.html) · [Caméra, scripts et calage du son](../../Atelier/Vol-V19/README.md)

Le ZIP contient la caméra, les repères, les scripts de production, les contrôles et le comparatif de 22 instants. La maquette se télécharge séparément. Les hypothèses de restitution, la scène de substitution dans la salle des Hôtes et les limites de la reconstitution du vol sont documentées dans la notice de tournage.

## Télécharger sans cloner le dépôt

La page de projection vérifie les blocs dans le navigateur. Pour limiter l’utilisation de mémoire, [télécharger le script Python](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/refs/heads/main/Films/Archives/V19/telecharger.py) dans le dossier de destination, puis y lancer la commande correspondant au fichier souhaité avec Python 3.9 ou ultérieur.

```sh
python3 telecharger.py film
python3 telecharger.py master
python3 telecharger.py modele
```

L’option `tout` récupère les trois originaux. Le script contrôle l’index, chaque bloc et l’empreinte finale. Il conserve les fichiers déjà présents. Pour une copie complète du dépôt, les mêmes commandes fonctionnent hors ligne dans ce dossier. La commande suivante, lancée à la racine du dépôt, vérifie les originaux sans les dupliquer.

```sh
python3 Films/Archives/restaurer.py Films/Archives/V19/index.json --verifier
```

[Empreintes SHA-256](SHA256SUMS.txt) · [Index des 136 blocs](index.json) · [Crédits du film](../../Atelier/Vol-V19/Credits-V19.md) · [Crédits et réserves sur la maquette](../../Atelier/Vol-V19/Credits-modele.md)
