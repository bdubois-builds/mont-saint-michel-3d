# Entre la pierre et la lumière · V16

[Visionnage du film de 90 secondes](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/refs/heads/film/archives-v16/Films/Archives/V16/V16-Entre-la-pierre-et-la-lumiere.mp4) · [Crédits](Credits.md) · [Sous-titres français](Sous-titres-FR.srt) · [Sous-titres anglais](Subtitles-EN.srt)

La version de visionnage et le master contiennent le dialogue français et deux pistes de sous-titres facultatives. Le film associe 42 secondes d’images issues de sources 4K avec 48 secondes adaptées depuis le 1 912 × 800.

## Récupérer les vidéos

Ce dossier ajoute les huit vidéos de la nouvelle production aux 55 vidéos conservées dans l’archive parente. Les deux index sont indépendants. Le master, les plans de travail et la copie légère sont conservés sans réencodage. Pour les fichiers volumineux, le dossier Blocs contient des fragments de 8 Mio au maximum. Le script existant restaurer.py reconstitue et vérifie les fichiers par SHA-256.

Après téléchargement de la branche film/archives-v16, exécuter depuis la racine du dépôt avec Python 3.9 ou plus récent.

```sh
python3 Films/Archives/restaurer.py Films/Archives/V16/index.json --liste
python3 Films/Archives/restaurer.py Films/Archives/V16/index.json Rendus --video V16-Entre-la-pierre-et-la-lumiere-4K.mp4
python3 Films/Archives/restaurer.py Films/Archives/V16/index.json Rendus
```

| Vidéo | Définition | Durée |
| --- | --- | --- |
| V11-La-matiere.mp4 | 1912 × 800 | 17 s |
| V12-L-elevation.mp4 | 1912 × 800 | 18 s |
| V12-Les-voutes-4K.mp4 | 4096 × 1714 | 3 s |
| V13-La-revelation-4K.mp4 | 4096 × 1714 | 12 s |
| V16-Carton-4K.mp4 | 4096 × 1714 | 5 s |
| V14-La-maree-4K.mp4 | 4096 × 1714 | 4 s |
| V16-Entre-la-pierre-et-la-lumiere.mp4 | 1434 × 600 | 90 s |
| V16-Entre-la-pierre-et-la-lumiere-4K.mp4 | 4096 × 1714 | 90 s |

Toutes les séquences isolées sont muettes. Les deux montages possèdent la bande sonore complète. Les données et auteurs sont détaillés dans les [crédits](Credits.md). [Empreintes](SHA256SUMS.txt) · [Archives V1 à V10](../README.md)
