# Les Fanils · Le logis sur la grève

[Voir la restitution en 4K](Fanils/Images/Logis-Arrivee.jpg) · [Lire le carnet de six pages](Fanils/Fanils-V38.pdf) · [Télécharger les images et le comparateur](https://github.com/bdubois-builds/mont-saint-michel-3d/raw/refs/heads/main/Films/Archives/V38/Fanils-V38.zip)

![Logis des Fanils, côté grève, en lumière de jour](Fanils/Images/Logis-Arrivee.jpg)

La V38 reprend le bâtiment du Centre des monuments nationaux, à gauche en arrivant par la baie. La courtine rejoint désormais l’aile basse et le pavillon à trois niveaux. L’arche murée, le contrefort et le quai arrondi reprennent leur place sous les fenêtres.

| Point de vue | Avant | Restitution |
|---|---|---|
| Depuis la baie | [V37](Fanils/Images/Avant37-Arrivee.jpg) | [V38](Fanils/Images/Logis-Arrivee.jpg) |
| Arche et soubassement | [V37](Fanils/Images/Avant37-Arc.jpg) | [V38](Fanils/Images/Logis-Arc.jpg) |
| Aile basse | [V37](Fanils/Images/Avant37-Aile.jpg) | [V38](Fanils/Images/Logis-Aile.jpg) |
| Retour vers l’entrée | [V37](Fanils/Images/Avant37-Retour.jpg) | [V38](Fanils/Images/Logis-Retour.jpg) |
| Soleil bas | [Vue depuis la grève](Fanils/Images/Logis-Couchant.jpg) | [Vue de la couverture](Fanils/Images/Logis-Ardoise.jpg) |

Après extraction du ZIP, ouvrir `Fanils/Comparer.html` dans un navigateur. Le curseur fonctionne hors ligne. Les dix images, les mesures, les programmes et le carnet sont inclus. [Empreinte SHA-256 du ZIP](Fanils-V38.zip.sha256).

## Reconstituer le master Blender

Les fichiers Blender sont archivés séparément par blocs. Placer le dossier extrait `Fanils` dans un répertoire de travail, puis exécuter depuis ce répertoire avec Python 3.9 ou plus récent.

```sh
python3 Fanils/telecharger.py
```

Ouvrir `Fanils/Scenes/Mont-V38.blend` dans Blender 4.5 LTS et garder `Tournage/Traverse-Tournage.blend` à côté du dossier Fanils. Depuis une copie du dépôt, `python3 Films/Archives/V38/telecharger.py` emploie en priorité les blocs locaux V38 et V19. Les versions antérieures restent disponibles.

[Relevés et méthode](Fanils/README.md) · [Droits et crédits](Fanils/DROITS.md) · [Chevet du Mont en V37](../V37/)
