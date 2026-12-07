# Monter un film à partir de la maquette du Mont-Saint-Michel

Cette fiche accompagne un projet d’architecture animé dans Blender. Les chemins sont relatifs à la racine du projet. Voir les [téléchargements et instructions de restauration](README.md) pour retrouver les médias à côté du code. Avant de promettre un rendu, inventorier les médias effectivement ouverts dans la session.

## Choisir les fichiers utiles

| Travail | Éléments de la livraison |
|---|---|
| Proposer un récit | `Films/Les-deux-films.md`, les deux MP4 témoins et les planches de [Sous le chœur](Films/Controle/planche-lent.jpg) et [Vol sacré — ambiances](Films/Controle/planche-drone.jpg). |
| Monter les images | `Films/Montage/*.otio` pour les deux timelines éditables, `Films/Plans/` pour les rushes muets, `Films/Montage/*.ffconcat` pour les montages de référence, `Films/Atelier/lots/*.json` pour les bornes et les empreintes. Les 33 rushes réunis pèsent 2,17 Go. |
| Monter le son | `Films/Audio/` pour le mixage contemplatif, le mixage de **Vol sacré — ambiances** et les pistes synthétisées. La musique ElevenMusic de l’édition de production reste dans l’atelier privé. |
| Changer l’étalonnage ou la caméra | `Films/Atelier/EXR/` pour les images linéaires, en 33 archives TAR totalisant 8,68 Go. `Films/Atelier/Cameras-des-deux-films.blend` contient les 13 caméras. Pour rendre un nouvel angle, associer à ces caméras `Traverse/Traverse.blend`, ses dépendances et les scripts décrits dans `Films/Atelier/Reprendre-les-films.md`. |
| Vérifier ce que l’on peut raconter et diffuser | `Traverse/Sources.md`, `Traverse/Documentation/`, [les crédits](Credits.md) et les notices distribuées avec les composants. L’auberge et le fournil sont des propositions scénographiques. |

## Repères du montage de référence

Les deux timelines commencent à `00:00:00:00`, à 24 images par seconde. Les repères ci-dessous sont des **secondes depuis le début de chaque film**. Le début est inclus et la fin est exclue. Les noms de rushes, eux, utilisent des **numéros d’image inclusifs**, recommençant à 1 dans chaque plan. Le fichier `drone-04-0001-0120.mov` couvre donc cinq secondes. La coupe de l’auberge commence à `00:00:29:00`, son lot suivant à `00:00:34:00`, et le plan du fournil commence à `00:00:37:00`.

| Film et plan | Secondes | Sujet | Dernière image de chaque lot successif |
|---|---:|---|---|
| lent-01 | 0–10 | Le Mont depuis la baie | 120, 240 |
| lent-02 | 10–23 | Pavés et façades de la Grande Rue | 120, 240, 312 |
| lent-03 | 23–36 | Montée du Grand Degré | 120, 240, 312 |
| lent-04 | 36–50 | Franchissement du portail de l’abbatiale | 120, 240, 336 |
| lent-05 | 50–65 | Du chœur vers les verrières | 120, 240, 360 |
| lent-06 | 65–84 | Crypte des Gros Piliers | 120, 240, 360, 456 |
| drone-01 | 0–14 | Orbite autour du Mont | 120, 240, 336 |
| drone-02 | 14–20 | Accélération et zoom vers le bourg | 120, 144 |
| drone-03 | 20–29 | Traversée de la Grande Rue | 120, 216 |
| drone-04 | 29–37 | Entrée dans l’auberge | 120, 192 |
| drone-05 | 37–44 | Sortie du fournil | 120, 168 |
| drone-06 | 44–53 | Approche du portail puis traversée de la nef | 120, 216 |
| drone-07 | 53–60 | Montée vers les voûtes | 120, 168 |

Les rushes sont en ProRes 422, 1920 × 1080, 10 bits, Rec.709, 24 i/s. Ils contiennent l’image seule. Les deux mixages WAV stéréo à 48 kHz et 24 bits sont calés sur la première image de leurs montages respectifs, soit 2 000 échantillons par canal et par image. Un nouveau découpage demande de recaler les sons sur ses propres coupes. Pour une projection avec un nouvel étalonnage, décoder les EXR linéaires avec la gestion des couleurs du projet. Les rushes ProRes ont déjà reçu leur transformation d’affichage.

Les listes FFconcat de `Films/Montage/` référencent les rushes de `Films/Plans/`. Les cartons de *Sous le chœur* sont dans `Films/Montage/titres/1920x1080/`. Ceux de *Vol sacré — ambiances* sont dans `Films/Atelier/Edition-ambiances/`. Depuis la racine du clone restauré, `python3 Films/Atelier/Production/monter.py Films lent --sortie remontage` recrée la promenade et `python3 Films/Atelier/Production/monter.py Films drone --sortie remontage` recrée le vol avec ses bruitages. Les deux masters comprennent déjà les titres et le son. Pour une nouvelle version, choisir un autre nom et créer une timeline dans un dossier distinct.

## Prompt à copier pour un nouveau montage

> Prends la direction du montage d’un court métrage sur le Mont-Saint-Michel à partir des médias que je t’ai confiés. Écris pour un spectateur qui découvre le lieu. Tu peux déléguer la recherche du fil narratif, le dérushage image/son et le contrôle final à des agents distincts. Tu gardes la décision de montage et tu livres la vidéo.
>
> Regarde les deux films témoins ou leurs planches, écoute les deux ambiances et inventorie les plans disponibles. Propose deux idées en deux phrases chacune, puis choisis celle qui s’appuie le mieux sur les images. Pars de la question « Qu’est-ce qui tient le Mont debout ? » et suis une matière, une forme ou un son depuis la baie jusqu’à un détail d’architecture qui donne sa réponse. Donne une raison au premier plan, au changement d’échelle et au dernier raccord. Présente les intérieurs de maisons comme des interprétations de la maquette. Vérifie chaque affirmation historique dans les sources fournies.
>
> Si les rushes sont accessibles, réalise une version originale de 60 à 90 secondes. Monte les lots ProRes muets à 24 i/s et consigne dans une liste de montage le fichier source, son point d’entrée, son point de sortie et sa position dans la timeline. Fais porter au son au moins une transition entre deux lieux. Construis la bande-son avec les pas, le ressac et la cloche disponibles. Si tu ajoutes une musique, consigne sa source et les droits qui couvrent la diffusion envisagée.
>
> Travaille dans un dossier de sortie neuf. Livre la note d’intention, le montage modifiable dans un format que tu peux réellement rouvrir, le master ProRes 422 HQ Rec.709 10 bits avec PCM stéréo 48 kHz, le MP4 H.264 avec AAC, les crédits et une feuille de contrôle. Relis les exports, vérifie le nombre d’images attendu à 24 i/s, la synchro et les raccords. Indique ce que tu as effectivement rendu. Si seuls les documents et images témoins sont disponibles, livre déjà le récit, un storyboard minuté et la liste précise des sources qui permettront la conformation. Réserve RunPod ou une génération payante aux besoins et au budget que je valide pour cette nouvelle version.

## Variante pour un autre monument

> Reconstruis **[lieu]** à **[époque ou état actuel]** pour raconter **[question narrative]** à **[public]** dans un film d’environ **[durée]**. Le budget de calcul autorisé est **[montant et plafond horaire]**. Commence par une carte des sources et de leurs droits. Distingue les parties mesurées, observées en photographie et interprétées. Croise relief géoréférencé, scans et vues au sol pour les raccords que la caméra montrera. Livre une maquette Blender à l’échelle et une épreuve de chaque cadrage. Monte un animatique avec intention sonore, puis rends les plans retenus, conserve les sources d’étalonnage et vérifie le film livré. Si un relevé indispensable manque, circonscris la zone d’incertitude et mets en scène les parties documentées.
