# Jardins de rue · De la Grande Rue à la Croix de Jérusalem

[![Lierre, fougères et pierres au pied de la montée](Jardins-de-rue/Rendus/Tirages/Vue-02.png)](Jardins-de-rue/Carnet-Jardins.pdf)

[Visite comparative hors ligne](Jardins-de-rue/Visite.html) · [Carnet de restitution](Jardins-de-rue/Carnet-Jardins.pdf) · [Plan A3](Jardins-de-rue/Plan-Jardins.pdf) · [DXF](Jardins-de-rue/Etudes/Jardins.dxf) · [Dossier de travail ZIP](Jardins-de-rue-V32-Atelier.zip)

Douze cadrages et vingt-quatre photographies pour parcourir les murets, les jardins en retrait, les escaliers et la terrasse. Pour la visite, enregistrer le fichier HTML avec **Download raw file** et l’ouvrir dans un navigateur.

[![Les deux jardins du lacet vus de haut](Jardins-de-rue/Rendus/Tirages/Vue-12.png)](Jardins-de-rue/Plan-Jardins.pdf)

## Récupérer les scènes Blender 4.5 LTS

Le ZIP réunit les [22 maillages avec leurs matériaux](Jardins-de-rue/Scenes/Plantations.blend), les documents, les références, les rendus et les scripts. Les deux grandes scènes intégrées se récupèrent à part.

Enregistrer [telecharger.py](https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/V32/telecharger.py) dans le dossier de destination. Y lancer l’une des commandes suivantes avec Python 3.9 ou ultérieur. Une copie Git locale comportant tous les blocs V32 et V19 permet aussi l’assemblage hors ligne depuis le présent dossier.

| Commande | Résultat |
| --- | --- |
| `python3 telecharger.py jardins` | Jardins-de-rue/Scenes/Jardins.blend, secteur autonome de la montée, 442 Mo. |
| `python3 telecharger.py mont` | Jardins-de-rue/Scenes/Mont-V32.blend, maître complet de 217 Mo, et Tournage/Traverse-Tournage.blend, bibliothèque partagée de la [V19](../V19). |
| `python3 telecharger.py tout` | Les trois fichiers, soit environ 1,42 Go. |

L’option `--verifier` contrôle les empreintes sans créer les scènes. Le téléchargement conserve les fichiers déjà présents. Sur un SSD sans liens physiques, lancer l’assemblage sur le Mac puis déplacer ensemble les dossiers Jardins-de-rue et Tournage.

Le maître conserve le montage de la [V31](../V31). Les distances contrôlées concernent les ajouts V32. Les photos documentent le lieu et l’échelle des ouvrages. La palette végétale et les détails du calvaire restent interprétés.

[Mode d’emploi](Jardins-de-rue/LIRE.md) · [Contrôles des caméras](Jardins-de-rue/Etudes/Controle-Mont-V32.json) · [Crédits des photos](Jardins-de-rue/Etudes/Reperes.csv) · [Droits](Jardins-de-rue/DROITS.md)
