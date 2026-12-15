# Chronométrage : collecte de sources complémentaires

Fuseau : America/New_York (heures relevées sur l'horloge de la boîte avec la commande date). Début demandé : 2026-12-09 21:24.

| Étape | Début | Fin | Résultat |
|---|---|---|---|
| 0. État des lieux (dossier, dépôt, accès aux sites) | 21:24:37 | 21:25:10 | Gallica refuse les requêtes automatiques (HTTP 403 par curl et par l'outil web) ; Internet Archive répond. |
| 1. Corroyer 1877 : scan Internet Archive, repérage et extraction de 75 planches, rangement dans plans/, manifestes, README, INDEX (commit 1) | 21:25:10 | 21:32:39 | 75 planches (plans, coupes, élévations, vues) ; 35 parties touchées |
| 1b. Autres ouvrages de Corroyer sur Internet Archive | 21:32:44 | 21:33:30 | L'architecture militaire (1881) : texte seul, aucune planche ; guide 1883 non retenu |
| 2. Monuments historiques / POP / Médiathèque du patrimoine | 21:33:30 | 21:37:00 | Rien de libre ni d'automatisable ; 2 cotes MPP identifiées + pistes : liste à demander |
| 3+6. Wikimedia Commons : plan-relief, plans anciens, album Corroyer-Delmaet-Durandelle, catégories de tours ; commits 2 et 3 | 21:37:00 | 21:44:57 | 42 documents + 28 photos nouvelles rangés |
| 4. Mapillary : vérification de la couverture | 21:44:57 | 21:45:15 | Jeton d'API exigé : non récupéré, URL documentée |
| 5. Orthophotos IGN (Géoplateforme WMS, Lambert-93) | 21:45:15 | 21:46:03 | 2 orthophotos géoréférencées (BD ORTHO 20 cm 900 m ; HR 400 m) |
| 7. Gout 1910 (Internet Archive, 2 tomes) : repérage des planches, assemblage des doubles pages, 43 documents rangés | 21:46:03 | 21:55:03 | plans par époque et niveau, plan général, vues de 1875, tours Liberté, Basse, Roi, Boucle, Gabriel |
| 8. A_DEMANDER, SOURCES_COMPLEMENTAIRES, LICENCES, note tour Denis, recalcul des verdicts, commit final | 21:55:03 | 21:56:28 | documents/A_DEMANDER.md, documents/SOURCES_COMPLEMENTAIRES.md |

**Début : 21:24:37 ; fin : 21:56:28 ; durée totale : 31 min 51 s** (le dernier commit est poussé quelques secondes après l'heure de fin indiquée ; durée du test de la tourelle d'escalier non incluse : voir l'autre branche).
