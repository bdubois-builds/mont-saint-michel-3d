# -*- coding: utf-8 -*-
import json,collections,os,csv
R='/workspace/msm-refs-par-zone'
S=json.load(open(R+'/tools/summary.json'))
items=json.load(open(R+'/tools/items.json'))
BT=chr(96)
def c(s): return BT+s+BT
uniq=collections.defaultdict(set)
for it in items: uniq[it['src_kind']].add(it['origin'])
tot_c=len(uniq['commons'])+len(uniq['commons-video']);
L=[]
L.append('# Références Mont-Saint-Michel classées par partie\n')
L.append("Bibliothèque de références pour les agents de modélisation : chaque dossier-feuille est **une partie du Mont** que l'on peut confier à un agent, avec ses photos, un README, un manifest (licences, URL) et, pour les lacunes, une analyse LiDAR. **Aucune modélisation n'a été faite ici.**\n")
L.append('Généré le 9 déc. 2026 (heure de New York). Contenu : %d photos Commons classées (sur 1 560), %d vues de rue Panoramax, %d images de vidéos YouTube (non versionnées). Une même image peut figurer dans 2–3 parties (rôle primaire ou secondaire) : %d liens au total, un seul fichier sur le disque (lien physique).\n'%(tot_c,len(uniq['panoramax']),len(uniq['video-youtube']),len(items)))
L.append('## Comment s\'en servir (agent qui reprend une partie)\n')
L.append('1. Choisis une partie dans l\'arbre ci-dessous. Ouvre son '+c('README.md')+' : description, comptes par source, 5 meilleures références, directions couvertes / manquantes, problèmes connus du modèle, images à confirmer, LiDAR.')
L.append('2. Regarde '+c('contact_sheet.jpg')+' (toutes sources, usage local) ou '+c('contact_sheet_cc.jpg')+' (sans YouTube) avant de choisir tes références. Légende : C=Commons, Cv=Commons tiré d\'une vidéo CC, P=Panoramax, V=YouTube, * rôle secondaire, ? classement incertain.')
L.append('3. Les images sont dans '+c('commons/')+', '+c('panoramax/')+', '+c('video/')+' (liens physiques vers '+c('/workspace/msm-references')+', '+c('/workspace/msm-refs-par-zone/_sources/panoramax')+', '+c('/workspace/msm-video-refs')+' : ne pas supprimer ces dossiers sources). Pour les vues lointaines, des sous-dossiers '+c('depuis-S')+', '+c('depuis-NO')+'… indiquent le secteur de la caméra.')
L.append('4. '+c('manifest_partie.csv')+' (par partie) et '+c('manifest.csv')+' (global) donnent pour chaque image : rôle, confiance du classement (visuel / tag / titre / plage-video), flag, source, licence, URL de la page et de l\'image, URL vidéo + horodatage, GPS, secteur de prise de vue, cap.')
L.append('5. **Ne te fie pas à un classement marqué « à confirmer » / « ? » sans l\'avoir regardé.** « Verdict » = nombre de photos (Commons + Panoramax) classées sans doute : **bon** ≥ 12, **partiel** 2–11, **aucun** ≤ 1 (les images de vidéos sont comptées à part et ne suffisent pas pour un verdict « bon »).')
L.append('6. Repère : Blender, 1 unité = 1 m, origine Lambert-93 (367 760 ; 6 846 810), Z NGF-IGN69, +Y = nord. Les images YouTube ne sont ni commitées ni redistribuables : cite l\'URL + horodatage.')
L.append('7. Ne modélise pas depuis le LiDAR seul : il donne hauteurs, emprises, pentes et volumes (toitures, rochers), pas les murs ni le décor (voir la section LiDAR).\n')
L.append('## Arbre des parties (verdict · photos sûres / photos · images de vidéo)\n')
def line(p,s):
    mark='[%s]'%s['verdict'].upper()
    return '%s %s — %d/%d photos, %d vidéo%s%s'%(c(p.split('/')[-1]),mark,s['sure'],s['photos'],s['video'],' ; ⚠ %d à confirmer'%s['unc'] if s['unc'] else '',' ; LACUNE' if s['gap'] else '')
tree=collections.OrderedDict()
for p,s in S.items():
    parts=p.split('/');tree.setdefault(parts[0],collections.OrderedDict())
    sub='/'.join(parts[1:-1]);tree[parts[0]].setdefault(sub,[]).append((p,s))
L.append('~~~')
for top,subs in tree.items():
    L.append(top+'/')
    for sub,lst in subs.items():
        ind='  '
        if sub: L.append('  '+sub+'/');ind='    '
        for p,s in lst:
            L.append(ind+p.split('/')[-1]+'  '+'[%s]'%s['verdict'].upper()+'  %d/%d photos, %d vidéo%s%s'%(s['sure'],s['photos'],s['video'],', %d à confirmer'%s['unc'] if s['unc'] else '',', LACUNE' if s['gap'] else ''))
L.append('~~~\n')
L.append('## Tableau récapitulatif\n')
L.append('| Partie | Verdict | Photos sûres | Photos (total) | Images vidéo | Incertaines | Lacune connue |\n|---|---|---:|---:|---:|---:|---|')
for p,s in S.items():
    L.append('| [%s](%s/README.md) | %s | %d | %d | %d | %d | %s |'%(p,p,s['verdict'],s['sure'],s['photos'],s['video'],s['unc'],'oui' if s['gap'] else ''))
nb={v:sum(1 for s in S.values() if s['verdict']==v) for v in ('bon','partiel','aucun')}
L.append('\nTotal : %d parties — bon %d, partiel %d, aucun %d.\n'%(len(S),nb['bon'],nb['partiel'],nb['aucun']))
L.append('## Ce qui manque vraiment (en clair)\n')
L.append('- **Aucune photo fiable** : transept sud, toitures / vues hautes (quelques images de drone seulement), côté mer des remparts (que des images vidéo), bois du nord et rochers, tour Denis (démolie en 1732, voir plus bas).')
L.append('- **Très peu de photos** : tourelle d\'escalier (2 clichés sûrs + 3 candidats + images de drone), pignon nord (3 clichés depuis le cloître + 1 candidat + drone), tour Basse (2), tour de la Liberté (3), transept nord (8 dont 5 vues du cloître).')
L.append('- **Ruelles et escaliers** : 5 photos sûres seulement ; le reste est de l\'image vidéo (plages horaires approximatives).\n')
L.append('## LiDAR et relevés : ce qu\'on a et ce qu\'il permet\n')
L.append('**Données trouvées.** (1) LiDAR HD IGN, dalle 0367-6847 (mission 25LHDEE, acquisition du 4 mars 2026, Licence Ouverte 2.0), citée dans le dépôt (Traverse/Documentation/Degre.md, Sources.md, Controle/Altitudes.txt) mais **absente du dépôt et de la boîte** : je l\'ai téléchargée (77 Mo, 14 791 744 points) dans '+c('/workspace/msm-lidar/')+' et extrait 6,7 M de points autour du Mont. (2) Les grilles de marche du modèle (eglise.npz, crypte.npz, bourg.npz, parvis.npz) sont dérivées du modèle, pas des relevés. (3) Le « scan » Drones-Center (photogrammétrie CC BY 4.0) n\'existe que **dans les .blend** (Traverse.blend 587 Mo, Mont-Saint-Michel-Merveille.blend 569 Mo) : je ne l\'ai pas ouvert (pas de Blender). Il porte les faces verticales que le LiDAR aérien n\'a pas. (4) Les nuages de points intérieurs d\'Art Graphique & Patrimoine n\'ont jamais été obtenus (Sources.md).\n')
L.append('**Lecture générale.** 12–40 pts/m² sur les toits et les sols (plusieurs bandes de vol), classes IGN utilisables (sol 2, végétation 3–5, bâti 6) ; sol visible sous les arbres. Mais seulement ≈0,5–2 pts/m² sur les murs et 4–18 % de points « verticaux » : les façades sont sous-échantillonnées, les ruelles sous les toits ou les arbres n\'ont pas de sol. Ce que le LiDAR donne : **hauteurs d\'égout et de faîtage, emprises, pentes, profil du rocher, tracé des falaises**. Ce qu\'il ne donne pas : baies, rose, escalier à vis, étages, parements.\n')
L.append('| Zone lacune | Ce que le LiDAR donne | Ce qu\'il ne donne pas | Figure |\n|---|---|---|---|')
rows=[
('Pignon nord / flanc nord de la nef','≈27 pts/m² ; profil du pignon et rampants ; faîtage du bras nord ≈ 99,1–99,9 m NGF ; nef ≈ 102 m ; contreforts du flanc nord visibles','mur du pignon ≈1,1 pt/m² (pas de rose) ; flanc nord caché sous ≈80 m NGF par les toits du cloître/Merveille','abbaye/exterieur/pignon-nord/lidar/lidar_pignon-nord.png ; abbaye/exterieur/nef-flancs/lidar/lidar_flanc-nord-nef.png'),
('Merveille face nord','≈40 pts/m² ; profil en gradins du mur et du rocher (92 → 50 m NGF) ; toits 92,8 m ; mur ≈2,1 pts/m²','baies, parement ; pied du mur masqué par ≈95 000 pts de végétation','abbaye/exterieur/merveille-faces/lidar/lidar_merveille-face-nord.png'),
('Bois du nord / rochers','sol sous canopée (356 000 pts), arbres (461 000 pts), pente du rocher, falaises et bâti','rochers verticaux sous-échantillonnés ; texture','site/bois-nord-rochers/lidar/lidar_bois-nord-rochers.png'),
('Tourelle d\'escalier','petite structure ronde ≈4 m, sommet 103,6 m NGF, 25 pts/m² en toiture','murs ≈0,5 pt/m² : ni escalier ni ouvertures','abbaye/exterieur/tourelle-escalier/lidar/lidar_tourelle-escalier.png'),
('Tours Liberté / Basse / Roy','emprise ronde, couronnement ≈25–28 m NGF, 12–23 pts/m²','faces sur la mer (3–7 % de points verticaux)','remparts/tour-de-la-liberte/lidar/lidar_tour-liberte.png ; tour-basse ; tour-du-roi'),
('Tour Denis','rien : démolie en 1732, fondations ≈1,5 m sous la grève (Inrap 2011)','tout','remparts/tour-denis/README.md'),
('Étages de la Grande Rue','toitures, égouts, faîtages, emprises, pente de la rue (sol à 100 % sur l\'axe)','façades (6,8 % de points verticaux) : étages et ouvertures invisibles','village/grande-rue/lidar/lidar_grande-rue-haut-du-bourg.png'),
('Ruelles / escaliers latéraux','sol visible sur 78–94 % des axes pour Poste, Gué, Grand Degré, Truie qui File, Cocus ; pente approximative','Chemin des Remparts 31 %, Ruelle de l\'Église 29 %, Cimetière 40 %, Escalier de la Liberté 20 % ; marches non résolues','village/ruelles-escaliers/lidar/lidar_ruelles-escaliers.png'),
]
for r in rows: L.append('| '+' | '.join(r)+' |')
L.append('\nVue d\'ensemble : site/vues-aeriennes/lidar/lidar_overview_topdown.png. Scripts et mesures : tools/lidar/ (metrics_*.json). Limite de méthode : points « verticaux » estimés par normales locales (10 voisins) ; densités murales par zone indicatives ; la tuile s\'arrête à y≈190 m (nord) et x≈240 m (est).\n')
L.append('## Sources et licences\n')
L.append('- Commons : 1 560 images (CC BY / CC BY-SA / CC0 / domaine public ; 89 sont des images extraites de vidéos CC, usage interne). Auteur, licence, URL dans le manifest.')
L.append('- Panoramax : 91 vues (thosam, msm50170, amcrepin ; CC BY-SA 4.0), URL dans le manifest ; téléchargées en local (1920 px max).')
L.append('- YouTube : 369 images. **Droits réservés** : jamais dans git ; seulement URL + horodatage dans manifest.csv.')
L.append('- LiDAR : © IGN, Licence Ouverte 2.0. OSM (positions des tours) : ODbL.\n')
L.append('## Reconstruire\n')
L.append('Scripts dans tools/ : classify.py (règles + corrections visuelles), link.py (liens physiques), build_docs.py (README, planches, manifests), build_index.py (ce fichier). Les classements « visuel » ont été faits sur planches contact ; tous les autres viennent des tags du manifest Commons, du titre ou de plages horaires de vidéo.')
open(R+'/INDEX.md','w').write('\n'.join(L)+'\n')
print(len(L),'lignes')
