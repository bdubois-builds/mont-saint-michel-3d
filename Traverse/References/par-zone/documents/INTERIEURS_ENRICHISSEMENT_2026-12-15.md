# Enrichissement des salles intérieures — 15 déc. 2026

Travail de collecte de références uniquement ; **aucune modélisation**. Début 09:44 EST, fin du travail documentaire vers 10:2x EST (voir le message de commit).

## Résultat par salle

| Salle (dossier) | Avant : photos / plans | Après : photos / plans |
|---|---|---|
| tribunes-abbatiale | nouveau dossier (éléments épars ailleurs) | 14 / 9 |
| logis-abbatiaux | nouveau dossier (éléments épars ailleurs) | 1 / 19 |
| cellier | nouveau dossier (éléments épars ailleurs) | 4 / 6 |
| escalier-nord-sud | nouveau dossier (éléments épars ailleurs) | 8 / 6 |
| chapelle-saint-etienne | nouveau dossier (éléments épars ailleurs) | 22 / 7 |
| cachots | nouveau dossier (éléments épars ailleurs) | 16 / 0 |
| notre-dame-des-trente-cierges | nouveau dossier (éléments épars ailleurs) | 14 / 0 |
| crypte-notre-dame-sous-terre | 10 / 1 | 23 / 4 |
| crypte-saint-martin | 16 / 0 | 24 / 4 |
| aumonerie-citerne | 11 / 4 | 26 / 8 |
| promenoir-des-moines | 10 / 7 | 20 / 10 |
| grande-roue-poulain | 8 / 0 | 52 / 0 |
| eglise-nef | 66 / 13 | 66 / 17 |
| refectoire | 36 / 8 | 38 / 9 |
| salle-des-chevaliers | 35 / 8 | 37 / 8 |
| salle-des-hotes | 35 / 3 | 36 / 3 |
| salles-diverses | 38 / 17 | 41 / 17 |

## Sources utilisées
- **Wikimedia Commons** : arbre de catégories parcouru par l'API (69 catégories), 664 fichiers nouveaux examinés, 151 photos retenues et rangées par salle ; rythme ≈ 1,5 s par requête, User-Agent descriptif. La recherche plein texte de Commons est inutilisable ici : seules les catégories sont fiables.
- **Internet Archive** : Gout 1910 (tome 1 et tome 2) et Corroyer 1877 : 34 planches et pages rendues à 230 dpi (≤ 2500 px). Tome 2 de Gout : NDST, chapelle Saint-Étienne / salle des morts, Cellier, logis abbatial (fig. 326-335), grand degré abbatial et citerne de l'Aumônerie (fig. 456).
- Copies Commons de la Médiathèque de l'architecture et du patrimoine (Enlart, Mieusement, Durand), CC BY-SA 4.0.
- Textes Internet Archive (Blouet, Desroches, Bosseboeuf, Massé, Girard) lus pour la localisation, aucune image en provenance de ces textes n'est commitée.

## Blocages (non contournés)
- **Gallica** : HTTP 403 pour les scripts.
- **POP / Mérimée / Mémoire** : application JavaScript, pas de liste accessible sans navigateur. NEEDS_BROWSER: https://www.pop.culture.gouv.fr/search/list?base=%5B%22Photographies%20%28M%C3%A9moire%29%22%5D&mainSearch=%22mont-saint-michel%22 (fetches failed; no browser has tried it yet)
- **Mapillary** : jeton d'API absent.
- **Iconem, Art Graphique et Patrimoine** : numérisations non publiques.
- Facebook / Instagram : connexion requise. Aucune image YouTube n'est versionnée.

## Lacunes restantes
- **Logis abbatiaux** : aucune photo d'intérieur libre ; seulement les figures de Gout (fouilles de 1909, restitutions pour les étages).
- **Tribunes** : photos rattachées à l'œil (baies jumelées de la nef), à confirmer ; aucune vue prise depuis l'intérieur de la galerie identifiée.
- **Gout 1910, planches XIII à XXI** : absentes du scan Internet Archive utilisé (planches hors texte manquantes) ; à chercher dans un autre exemplaire.
- **Guide descriptif de 1886** (134 pages sur Commons) : non trié, probablement du texte.
- **Cachots / cachot du diable** : rattachement à confirmer ; pas de plan.
- Cellier, escalier nord-sud : pas de relevé coté propre.
- Plans de Corroyer et de Gout : échelles graphiques seulement, rien n'est recalé.

## Constat sur le dépôt (hérité)
Les images de plans des commits précédents (194 fichiers, ≈ 78 MB dans `_plans_store`) et les fichiers `documents/*.md` de haut niveau (A_DEMANDER, SOURCES_COMPLEMENTAIRES, TIMING_sources) ne sont pas suivis par git, bien que `in_git = oui` figure dans les manifests. Dans ce lot, seuls les plans liés aux dossiers enrichis ont été copiés et commités ; le reste est inchangé.

## Autres salles
- L'ancien ossuaire n'a pas de dossier propre : les photos « Salle Roue Ossuaire » sont dans grande-roue-poulain, les figures de Gout sur l'ossuaire de Robert de Torigni dans chapelle-saint-etienne.
- Rien d'autre n'a justifié un nouveau dossier ; les photos Commons sur Sainte-Madeleine et le dortoir restent dans salles-diverses.
