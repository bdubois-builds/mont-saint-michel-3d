# Mont-Saint-Michel · Entre la pierre et la lumière

## Master Blender · La crypte Saint-Martin

[**Télécharger le master autonome · 797 Mo**](https://bdubois-builds.github.io/mont-saint-michel-3d/master-saint-martin.html) · [Crypte seule](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/65b8c9fc01176f420e4bcd1aadc5344e29ebcbc6/Films/Archives/Interieurs/Saint-Martin/Crypte-Saint-Martin.blend) · [Atelier et douze rendus](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/65b8c9fc01176f420e4bcd1aadc5344e29ebcbc6/Films/Archives/Interieurs/Saint-Martin-Atelier.zip) · [Inventaire](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/65b8c9fc01176f420e4bcd1aadc5344e29ebcbc6/Films/Archives/Interieurs/Saint-Martin/Inventaire-3D.xlsx)

Le [master Blender 4.5 LTS](Interieurs/Master-Mont/README.md) réunit le Mont, les corrections V20 et V21, la salle des Chevaliers, le Promenoir, la Roue et la crypte Saint-Martin. La scène 00 rassemble les décors. Pour entrer dans la crypte, choisir **10 • Saint-Martin • Vues**. Les nouvelles salles ont chacune leurs caméras. Les liaisons à pied restent partielles.

## Les intérieurs de l’abbaye · V20 et V21

[**Télécharger le film V21 avec musique**](https://github.com/bdubois-builds/mont-saint-michel-3d/releases/download/interieurs-v21/Mont-Saint-Michel-V21-Musique.mp4) · *Contemplation* · 2 min 10 · MP4, 110 Mo

[**Films, salles et fichiers Blender**](Interieurs/README.md) · [La salle de la Roue, 15 s](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/2871ebfd33aca0e43b5d98c92825ce6aa20ea2f4/Films/Archives/Interieurs/Roue-Film/Roue-15s.mp4) · [La salle des Chevaliers, 15 s](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/2871ebfd33aca0e43b5d98c92825ce6aa20ea2f4/Films/Archives/Interieurs/Chevaliers-Film/Chevaliers-15s.mp4) · [Le réfectoire et la crypte, 25 s](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/2871ebfd33aca0e43b5d98c92825ce6aa20ea2f4/Films/Archives/Interieurs/Rayons/Mont-Saint-Michel-V21-Decouverte.mp4)

## Vol V19 · Master image muet

[**Voir la V19 et télécharger les originaux**](https://bdubois-builds.github.io/mont-saint-michel-3d/vol-v19.html) · [Maquette Blender, master et dossier de production](V19/README.md)

Cette nouvelle prise de vues de 90 secondes présente les corrections du village et de l’abbaye. Le master 10 bits reste muet. Pour le sonoriser, placer le [WAV stéréo de *Mille ans de lumière*](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/refs/heads/main/Films/Audio/Vol-V19/Mille-ans-Vol-V19.wav) à l’image zéro. [Mix 5.1, écoute et repères de montage](../Audio/Vol-V19/README.md)

## Film de référence · V18 · Le vol

[Voir la vidéo](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/refs/heads/main/Films/Archives/V18/Projection-V18.mp4) · [Restaurer le film original](V18/README.md) · [Crédits](V18/Credits.md)

## Archives des montages précédents

[V17 · Première revue](V17/README.md) · [V16](V16/README.md)

![La Merveille depuis la baie, la nuit](../Atelier/PierreLumiere/nuit/La-Veille.jpg)

**55 vidéos originales · 24 images par seconde · 2,645 Go après restauration**

## V10 · La naissance du jour

[Voir l’ouverture de 18 secondes](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/3a5a320fcd3202bf25098d932fb97dd97b0017dc/Films/Archives/Proxies/Sequences/V10/La-Naissance-du-jour.mp4) · [Catalogue des 55 vidéos](Catalogue.md) · [Index des originaux](index.json)

Le master 4 096 × 1 714 et la copie de montage 1 912 × 800 sont archivés avec le mix français de travail. Le script local restaurer.py utilise l’index à jour de cette branche. La cinémathèque en ligne et recuperer.py ci-dessous restent associés aux 53 vidéos de la V9.

## Archive V9 · La Veille

**53 vidéos originales · 24 images par seconde · 2,57 Go après restauration**  
[Cinémathèque à télécharger](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/film/archives-montage/Films/Archives/Cinematheque.html) · [Catalogue Excel](Catalogue.csv) · [Aperçus vidéo](Proxies) · [Scène de La Veille](../Atelier/PierreLumiere/nuit)

## Retrouver un plan

Enregistrer **Cinematheque.html** sur l’ordinateur, puis ouvrir le fichier dans un navigateur récent avec une connexion Internet. La recherche porte sur le nom, le plan et la version. L’aperçu est en H.264, 640 × 268, à la cadence de l’original. Le bouton **Télécharger l’original** réunit les données depuis GitHub et vérifie l’empreinte SHA-256 avant de proposer le MP4 ou le MOV. Pour le ProRes du cloître et les longs montages sur une machine à mémoire limitée, utiliser le script ci-dessous.

[**Télécharger recuperer.py**](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/film/archives-montage/Films/Archives/recuperer.py) et le lancer avec Python 3.9 ou plus récent. Aucun autre module ni compte n’est nécessaire. Le téléchargement reprend après interruption. Les commandes sont indépendantes.

```sh
python3 recuperer.py --liste
python3 recuperer.py --video La-Veille-4K.mp4
python3 recuperer.py --video Entre-la-pierre-et-la-lumiere-114s.mp4
python3 recuperer.py --triptyque
python3 recuperer.py --tout
```

Les fichiers se trouvent ensuite dans **Mont-Saint-Michel/Films**. Pour tout récupérer, prévoir 4,3 Go libres en comptant le cache et les WAV.

## Monter les 36 secondes

Avec `--triptyque`, le script récupère les trois sources sonorisées en 1 912 × 800, leurs douze pistes WAV stéréo à 48 kHz et deux timelines OpenTimelineIO.

| Départ | Séquence | Durée |
| --- | --- | --- |
| 00:00:00:00 | Sous les ogives · Salle des Chevaliers | 12 s |
| 00:00:12:00 | Le Large · Cloître et baie | 12 s |
| 00:00:24:00 | La Veille · La Merveille de nuit | 12 s |

**Triptyque.otio** garde le son des vidéos. **Triptyque-Pistes.otio** utilise les quatre pistes séparées, sans doubler le son intégré. L’ensemble dure 864 images. Le montage de 114 secondes est conservé à part. Les pistes synthétisées et l’éclairage nocturne sont des choix de mise en scène.

Une [timeline légère](Proxies/Triptyque.otio) permet aussi de monter les trois aperçus après avoir récupéré le dossier Proxies. Pour le rendu final, réassocier les originaux en gardant la même cadence.

## Conservation et contrôle

La [révision des médias](https://github.com/bdubois-builds/mont-saint-michel-3d/tree/9d253a8debf101265f0778f25441dd0dbd3f5c4f/Films/Archives) est fixée dans la cinémathèque et dans le script. L’archive partage les plages binaires identiques entre les différents montages. Les 190 blocs de Plans et Blocs occupent 1 560 848 635 octets. Le résultat est identique aux fichiers d’origine, métadonnées et son compris. Ne modifier aucun bloc référencé par index.json. Les dossiers Rushes et Variantes conservent aussi les fichiers isolés du carton et de la flèche.

Pour une copie locale de toute la branche, se placer dans Films/Archives. La première commande contrôle les blocs et les 53 empreintes sans écrire les vidéos. La seconde restaure les médias et rend fonctionnels les chemins de [Catalogue.md](Catalogue.md) ainsi que les timelines de Films.

```sh
python3 restaurer.py index.json --verifier
python3 restaurer.py index.json Films
```

Le fichier [publier.py](publier.py) permet, après restauration et connexion à GitHub CLI, de préparer ultérieurement une publication GitHub Releases. `python3 publier.py Films` ne fait que vérifier les fichiers. L’envoi nécessite explicitement `--publier`. La sauvegarde actuelle est versionnée sur la branche film/archives-montage.

## Sources

Extérieurs adaptés de [Le Mont Saint Michel](https://sketchfab.com/3d-models/le-mont-saint-michel-1ee28153b0954635999a2c897c0fad59), Drones-Center pour le Centre des monuments nationaux, 2022, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.fr). Le maillage a été recalé et retravaillé. Relief et imagerie © IGN. Cartographie © les contributeurs d’OpenStreetMap. Les prises de vues, les matériaux nocturnes et le son de La Veille sont issus du projet. Voir les [crédits de l’atelier](Credits.md).
