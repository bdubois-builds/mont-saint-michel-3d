# Licences et attributions

- **Images Commons** (dossiers `commons/`) : vignettes ≤ 800 px des fichiers Wikimedia Commons, sous leur licence d'origine (CC BY, CC BY-SA, CC0, domaine public). Auteur, licence, URL de la page et de l'image : colonnes `author`, `license`, `license_url`, `page_url`, `image_url` de `manifest.csv`. Les originaux pleine résolution ne sont pas dans ce dépôt.
- **Images Panoramax** (dossiers `panoramax/`) : CC BY-SA 4.0, crédit dans la colonne `author` (thosam, msm50170, amcrepin), vignettes ≤ 800 px.
- **Images de vidéos YouTube** : droits réservés. **Non versionnées.** `manifest.csv` ne contient que l'URL de la vidéo et l'horodatage (`video_url`, `timestamp`), `in_git = non`.
- **Images Commons tirées de vidéos** (89) : usage interne, non versionnées.
- **LiDAR HD** : © IGN, Licence Ouverte 2.0. **OpenStreetMap** : © contributeurs OSM, ODbL.
- Planches contact `contact_sheet_cc.jpg` : composées uniquement d'images Commons et Panoramax.

<!-- SC-BEGIN -->
## Sources complémentaires (9 déc. 2026)
- **Corroyer 1877 et Gout 1910** (Internet Archive) : domaine public (auteurs morts en 1904 et 1923). Fichiers plans/corroyer1877_* et plans/gout1910_*.
- **Commons, plans anciens et album 1876** : domaine public selon la page Commons ; plan Notre-Dame-sous-Terre et photos du plan-relief et des tours : CC BY, CC BY-SA ou CC0 selon la colonne license de manifest.csv (auteur et URL par ligne).
- **Orthophotos IGN** : © IGN, Licence Ouverte 2.0.
- Rien de non libre n'est commité : POP / MPP, Google Street View, Mapillary (jeton absent) ne sont que des références dans documents/A_DEMANDER.md.
<!-- SC-END -->

<!-- PINACLES-BEGIN -->
## Pinacles du chevet (14 déc. 2026)
- **Images** `abbaye/exterieur/chevet-arcs-boutants/pinacles/commons/` : Jean Bazard, *Le Mont Saint-Michel en 1948 (8)* et *(9)*, CC BY-SA 3.0 ; Camille Enlart (Médiathèque de l'architecture et du patrimoine, notice APMH00034834), copie Commons CC BY-SA 4.0 ; deux photographies de la collection A. D. White (Cornell University Library), « No restrictions » selon Commons. Auteur, licence et URL : `manifest.csv` du dossier.
- **Mesures LiDAR** (`pinacles/lidar/`) : dérivées d'IGN LiDAR HD, Licence Ouverte 2.0.
- **Textes cités** (`pinacles/textes/`) : Corroyer 1877, Gout 1910, Besnard 1911, Viollet-le-Duc (domaine public) ; citations courtes d'articles de presse et de guides, avec source.
<!-- PINACLES-END -->

<!-- ENRICH-INT-BEGIN -->
## Enrichissement des salles intérieures (15 déc. 2026)
- **Photos Commons** (dossiers `commons/`, fichiers `wce*`) : CC BY, CC BY-SA, CC0 ou « No restrictions » / domaine public selon la page Commons ; auteur, licence et URL de la page par ligne dans `manifest_partie.csv` (colonnes author, license, source_url). Vignettes de 800 px dans git.
- **Copies Commons de la Médiathèque de l'architecture et du patrimoine** (Enlart, Mieusement, Durand) : CC BY-SA 4.0 selon la page Commons, crédit dans la colonne author.
- **Planches de Gout (1910) et de Corroyer (1877)**, fichiers `plans/gout1910_*` et `plans/corroyer1877_*` : domaine public (auteurs morts en 1923 et 1904), scans Internet Archive.
- **Plans redessinés Commons** (`plans/wcp*`) : licence de la page Commons, indiquée par ligne.
- Aucune image YouTube ni aucune image POP / MPP n'a été ajoutée.
<!-- ENRICH-INT-END -->

<!-- PUSH-FULL-BEGIN -->
## Mise en ligne du 15 décembre 2026
- Les 411 plans et planches que les inventaires marquaient `in_git = oui` sans qu'ils soient dans le dépôt ont été ajoutés (Corroyer 1877, Gout 1910, plans Commons, orthophotos IGN), avec les fichiers de géoréférencement `.jgw` et `.prj` des orthophotos IGN.
- Les photos Commons et Panoramax déjà versionnées en vignettes de 800 px ont été remplacées par les copies locales en plus haute résolution. Les licences et les crédits restent ceux de `manifest.csv`.
- Les images de la base Mémoire (POP / MPP) ne sont pas ajoutées : elles sont © Ministère de la Culture. Seul l'index des notices est dans `documents/pop-memoire/`.
- Les images tirées de vidéos YouTube, les images Commons extraites de vidéos et les planches `contact_sheet.jpg` qui en contiennent restent hors du dépôt.
<!-- PUSH-FULL-END -->

<!-- POP-PUBLIC-BEGIN -->
## Images de la base Mémoire (15 déc. 2026, après-midi)
- Les 22 images POP téléchargées, la planche `contact_pop.jpg` et les exports de notices sont ajoutés dans `documents/pop-memoire/`.
- Elles restent © Ministère de la Culture (France), Médiathèque du patrimoine et de la photographie, diffusion GrandPalaisRmn Photo. Elles sont mises en ligne parce que le ministère a donné son accord pour ce projet open source collaboratif, dans ce dépôt public.
- Les images tirées de vidéos YouTube, les images Commons extraites de vidéos et les planches `contact_sheet.jpg` qui en contiennent restent hors du dépôt.
<!-- POP-PUBLIC-END -->

<!-- VIDEO-PUBLIC-BEGIN -->
## Images tirées des vidéos (15 déc. 2026, après-midi)
- Les images de zones tirées des 9 vidéos YouTube, les extraits Commons issus de vidéos, les planches contact et les planches de couverture sont ajoutés.
- Baptiste a indiqué que chaque chaîne YouTube concernée a donné son accord pour utiliser sa vidéo dans ce projet. Les images restent créditées à leur chaîne, avec l'URL de la vidéo et l'horodatage dans `documents/video-refs/frames.csv`.
- Les fichiers vidéo eux-mêmes ne sont pas dans le dépôt.
<!-- VIDEO-PUBLIC-END -->
