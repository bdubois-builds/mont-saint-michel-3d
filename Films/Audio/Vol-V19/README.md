# Mille ans de lumière · Vol V19

[**Télécharger le WAV stéréo pour le montage**](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/refs/heads/main/Films/Audio/Vol-V19/Mille-ans-Vol-V19.wav) · [Écouter en AAC](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/refs/heads/main/Films/Audio/Vol-V19/Mille-ans-Vol-V19.m4a) · [Télécharger le WAV 5.1](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/refs/heads/main/Films/Audio/Vol-V19/Mille-ans-V19-51.wav)

La musique accompagne les 90 secondes du [vol V19](../../Archives/V19/README.md), du reflet sur la baie au carton final. Les trois fichiers contiennent l’orchestre, les voix chantées et les ambiances, sans narration.

| Usage | Fichier | Format | Niveau intégré | Crête vraie |
| --- | --- | --- | ---: | ---: |
| Montage stéréo | [WAV · 25,9 Mo](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/refs/heads/main/Films/Audio/Vol-V19/Mille-ans-Vol-V19.wav) | PCM 24 bits, 48 kHz | −16,2 LUFS | −1,8 dBTP |
| Projection 5.1 | [WAV · 77,8 Mo](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/refs/heads/main/Films/Audio/Vol-V19/Mille-ans-V19-51.wav) | PCM 24 bits, 48 kHz | −22,9 LUFS | −8,3 dBTP |
| Écoute rapide | [M4A · 3,5 Mo](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/refs/heads/main/Films/Audio/Vol-V19/Mille-ans-Vol-V19.m4a) | AAC stéréo, 48 kHz | — | — |

## Monter avec le film

1. Récupérer le [master muet](../../Archives/V19/README.md#télécharger-sans-cloner-le-dépôt) et le WAV stéréo. Dans une séquence à **24 images/s et 48 kHz**, placer les deux au même début, à `00:00:00:00`, sans étirement ni normalisation.
2. Pour reprendre la séquence préparée, importer [Vol-V19.otio](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/refs/heads/main/Films/Montage/Vol-V19.otio) dans un logiciel compatible OpenTimelineIO. Les chemins relatifs partent de `Films/Montage`. Si les fichiers ont été téléchargés séparément, relier `Mont-Saint-Michel-V19-Master.mp4` et `Mille-ans-Vol-V19.wav` à leur emplacement.
3. Contrôler les [32 repères image et musique](Reperes-Vol-V19.csv). Le silence du WAV stéréo couvre les images 1 104 à 1 127 incluses. La nef apparaît à `00:01:12:22` et le tutti entre deux images plus tard, à `00:01:13:00`.

Chaque image correspond à 2 000 échantillons par canal. La fin exclusive tombe à `00:01:30:00`, soit 2 160 images et 4 320 000 échantillons par canal. Le [CSV à télécharger](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/refs/heads/main/Films/Audio/Vol-V19/Reperes-Vol-V19.csv) compte à partir de zéro.

Pour une diffusion en 5.1, remplacer le WAV stéréo par le WAV six canaux. L’ordre est gauche, droite, centre, graves (LFE), arrière gauche, arrière droite. Une écoute sur six enceintes reste à faire.

[Empreintes SHA-256](SHA256SUMS.txt) · [Repères du tournage](../../Atelier/Vol-V19/reperes.csv) · [Crédits du film](../../Atelier/Vol-V19/Credits-V19.md)

## Crédits musicaux

**Mont-Saint-Michel 3D · bdubois-builds** — *Mille ans de lumière*, partition V6 adaptée à la lumière et au mouvement de la V19. Orchestre BBC Symphony Orchestra Discover de Spitfire Audio, synthèse et textures de la V2, dont TimGM6mb de Tim Brechbill.

- **Chœur** — [VocalSet 1.2](https://zenodo.org/records/1442513), Julia Wilkins, Prem Seetharaman, Alison Wahl et Bryan Pardo, 2018, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Prises de vingt chanteurs issues du [sous-ensemble de voyelles](https://github.com/mblackman/vocalset-vowel-voicebanks), découpées, réaccordées et assemblées.
- **Violoncelle** — Jean Montes, enregistré par Michael Cash et Andrew Stuck-Marcell pour l’[université de l’Iowa](https://theremin.music.uiowa.edu/MIScello.html), 2001. Fragments de gammes sélectionnés et réaccordés.
- **Orgue et tambours** — [Versilian Community Sample Library](https://versilian-studios.com/vcsl/), CC0. Orgue de Simon Dalzell, Ivy Audio. Sélection de prises, accordage et travail des fins de notes.
- **Acoustique** — OpenAIR, University of York, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [York Minster](https://webfiles.york.ac.uk/OPENAIR/IRs/york-minster/), Damian T. Murphy. [Lady Chapel, St Albans Cathedral](https://webfiles.york.ac.uk/OPENAIR/IRs/lady-chapel-st-albans-cathedral/), Marcin Gorzel, Gavin Kearney, Aglaia Foteinou, Sorrel Hoare et Simon Shelley. Réponses raccourcies et rééquilibrées, avec des réflexions simulées à partir des douze piles. L’acoustique du Mont est une interprétation artistique.
