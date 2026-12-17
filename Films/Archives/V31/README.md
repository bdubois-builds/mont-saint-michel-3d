# Grande Rue · De Saint-Pierre à la porte du Roy

[![Enseignes et vitrines au coude de la rue](Porte-du-Roy/Rendus/Apres/Vue-006.png)](Porte-du-Roy/Deroule.pdf)

**Blender 4.5** · 40 secondes animées · 24 images/s · 170,7 m de parcours

[Comparer les douze vues et les photos](Porte-du-Roy/Visite.html) · [Extrait vidéo de 4,5 s](Porte-du-Roy/Descente.mp4) · [Déroulé](Porte-du-Roy/Deroule.pdf) · [Carnet](Porte-du-Roy/Carnet-Descente.pdf) · [Plan A3](Porte-du-Roy/Plan-Descente.pdf) · [DXF](Porte-du-Roy/Etudes/Grande-Rue.dxf)

Télécharger la visite avec **Download raw file** et ouvrir le HTML hors ligne. Le [dossier d’atelier](Porte-du-Roy-V31-Atelier.zip) regroupe la visite, les documents, les images, les scripts et la [collection de boutiques](Porte-du-Roy/Scenes/Boutiques.blend). [Empreinte de l’archive](Porte-du-Roy-V31-Atelier.zip.sha256).

## Récupérer les grandes scènes

Enregistrer [telecharger.py](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/V31/telecharger.py) dans le dossier de destination et y lancer avec Python 3.9 ou ultérieur l’une des commandes suivantes. Dans une copie complète de Git, lancer ces mêmes commandes depuis ce dossier pour restaurer les scènes hors ligne.

| Commande | Résultat |
|---|---|
| `python3 telecharger.py rue` | `Porte-du-Roy/Scenes/Descente.blend` autonome. Revenir à l’image 1 pour partir de Saint-Pierre. |
| `python3 telecharger.py mont` | `Porte-du-Roy/Scenes/Mont-V31.blend` et sa bibliothèque `Tournage/Traverse-Tournage.blend` issue de la [V19](../V19). Le film existant reste actif. |
| `python3 telecharger.py tout` | Les trois fichiers, environ 1,26 Go. |

Les blocs sont vérifiés par SHA-256 avant assemblage. L’option `--verifier` contrôle la copie présente ou, à défaut, les blocs sans créer les scènes. Le script conserve les fichiers déjà présents. Sur un disque sans liens physiques, lancer le script sur le Mac puis déplacer ensemble les deux dossiers vers le disque.

[Utilisation des scènes et limites](Porte-du-Roy/LIRE.md) · [Contrôle du mouvement](Porte-du-Roy/Etudes/Controle-Descente.json) · [Crédits des photos](Porte-du-Roy/Etudes/Reperes.csv) · [Droits](Porte-du-Roy/DROITS.md)

La reconstruction procédurale depuis la version précédente demande le maître V30. Les scènes livrées se restaurent directement à partir des blocs. Les positions de la caméra sont vérifiées sur la géométrie fixe. Les volumes commerciaux et leur mobilier sont des interprétations photographiques.
