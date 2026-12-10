# -*- coding: utf-8 -*-
import json,os,sys,collections,shutil,glob
sys.path.insert(0,os.path.dirname(__file__))
from registry import P
from extras import LIDAR,LIDAR_GEN
R='/workspace/msm-refs-par-zone'
S=json.load(open(R+'/tools/summary.json'))
# lidar overview + scripts
os.makedirs(R+'/site/vues-aeriennes/lidar',exist_ok=True)
shutil.copy('/workspace/msm-lidar/overview_topdown.png',R+'/site/vues-aeriennes/lidar/lidar_overview_topdown.png')
os.makedirs(R+'/tools/lidar',exist_ok=True)
for f in ['extract.py','common.py','zonelib.py','zones.py','zones2.py','metrics_abbaye.json','metrics_walls.json','metrics_site.json','metrics_lanes.json']:
    shutil.copy('/workspace/msm-lidar/'+f,R+'/tools/lidar/'+f)
IT=json.load(open(R+'/tools/items.json'))
tot=collections.Counter(i['src_kind'] for i in IT)
uniq=len(set((i['source'],i['key']) for i in IT))
L=[]
A=L.append
A('# Bibliothèque de références du Mont-Saint-Michel, classée par zone\n')
A('Objectif : confier à un agent **une seule partie du Mont à la fois** et qu\'il y trouve exactement les photos, les vues et les données LiDAR qui la concernent. Aucune modélisation ici.\n')
A('Générée le 9 décembre 2026 (heure de New York) à partir de : 1 560 photos Wikimedia Commons (/workspace/msm-references), 91 vues Panoramax (branche rue-fidelite-photos), 369 images extraites de vidéos YouTube, les références déjà dans le dépôt, et le LiDAR HD de l\'IGN.\n')
A('- %d lignes de manifeste = %d fichiers uniques ; une image peut figurer dans plusieurs parties (liens en dur, pas de copie).'%(len(IT),uniq))
A('- Par source : Commons %d (dont %d images tirées de vidéos CC), Panoramax %d, vidéos YouTube %d (lignes, avec doublons entre parties).\n'%(tot['commons']+tot['commons-video'],tot['commons-video'],tot['panoramax'],tot['video-youtube']))
A('## Comment s\'en servir (agent qui reprend une partie)\n')
A('1. Choisir la ligne dans le tableau ci-dessous, ouvrir le "README.md" de la partie.')
A('2. Regarder d\'abord la planche "contact_sheet_cc.jpg", puis les 5 meilleures références, puis les directions de vue manquantes.')
A('3. Les fichiers sont dans "<partie>/commons/", "<partie>/panoramax/" (versionnés, réduits à 900 px dans git) et "<partie>/video/" (**locaux seulement**, jamais dans git).')
A('4. Les listes "à confirmer" signalent des photos dont le lieu n\'est pas sûr ; ne pas s\'appuyer dessus sans les regarder.')
A('5. "manifest.csv" (à la racine et dans chaque partie) liste chaque fichier : chemin, source, licence, auteur, URL, horodatage vidéo, GPS, position Blender (bx, by), secteur, cap.')
A('6. Repère : 1 unité = 1 m, origine Lambert-93 (367760, 6846810), Z en NGF, +Y au nord ; la croisée du transept est vers (0, 0). "Secteur" = direction de la position du photographe vue de la croisée (N, NE, E…), utilisée quand il est à plus de 60 m.')
A('7. Le LiDAR de chaque lacune est dans "<partie>/lidar/" (figure PNG) ; les scripts et métriques sont dans "tools/lidar/". Le nuage lui-même (77 Mo) n\'est pas dans git (télécharger la tuile IGN LHD_FXX_0367_6847).')
A('8. Respecter les licences : CC BY / BY-SA exigent l\'attribution (auteur + licence dans le manifeste). Les images de vidéos YouTube sont © leurs auteurs : usage interne seulement, jamais publiées ni versionnées.\n')
A('## Verdicts\n')
A('- **bon** : au moins 8 photos CC primaires sûres, et moins de la moitié des photos CC marquées à confirmer.')
A('- **partiel** : 2 à 7 photos sûres, ou beaucoup de photos à confirmer, ou surtout des vues secondaires.')
A('- **aucun** : pas de photo CC sûre (au mieux des images vidéo ou des indices à confirmer).\n')
A('Colonnes : CC = photos Commons (dont images de vidéos CC), PX = Panoramax, VID = images de vidéos YouTube (locales), sûres = photos CC primaires non marquées à confirmer, ? = fichiers à confirmer (toutes sources). ⚠ = lacune connue du modèle.\n')
groups=collections.OrderedDict()
for s in S:
    k='/'.join(s['part'].split('/')[:2]) if s['part'].startswith('abbaye') else s['part'].split('/')[0]
    groups.setdefault(k,[]).append(s)
names={'abbaye/exterieur':'Abbaye, extérieur','abbaye/interieur':'Abbaye, intérieur','portes-chatelet-grand-degre':'Portes, Châtelet, Grand Degré','remparts':'Remparts et tours','village':'Village','site':'Site (baie, grève, vues aériennes)','documents':'Documents'}
for k,v in groups.items():
    A('### %s\n'%names.get(k,k))
    A('| partie | CC | PX | VID | sûres | ? | verdict | LiDAR |')
    A('|---|--:|--:|--:|--:|--:|---|---|')
    for s in v:
        nm=s['part'].split('/',2)[-1] if s['part'].startswith('abbaye') else s['part'].split('/',1)[1]
        A('| [%s](%s/README.md)%s | %d | %d | %d | %d | %d | **%s**%s | %s |'%(nm,s['part'],' ⚠' if s['gap'] else '',s['commons'],s['panoramax'],s['video'],s['ok'],s['flag'],s['verdict'],(' ('+s['note']+')') if s['note'] else '',s['lid']))
    A('')
c=collections.Counter(s['verdict'] for s in S)
A('Total : %d parties, %d bon, %d partiel, %d aucun, %d documents.\n'%(len(S),c['bon'],c['partiel'],c['aucun'],c['n/a']))
A('## Points d\'attention sur le classement\n')
A('- Les 71 images « abbaye-exterieur-divers » et la série « abbatiale-exterieur-fleche » côté nord ont été classées en les regardant ; les autres d\'après les étiquettes de la source (tag), le titre ou la plage de temps pour la vidéo (confiance notée dans "conf" : tag, visuel, titre, plage-video).')
A('- Aucune photo n\'est étiquetée « tourelle d\'escalier » : les références viennent de clichés où elle apparaît (clocher sud-ouest, vues de drone). Tour Denis : démolie en 1732, fondations à ~1,5 m sous la grève ; il n\'y a rien à photographier. Tour de la Reine : classée par les étiquettes, mais introuvable dans OpenStreetMap.')
A('- Intérieur de l\'église : beaucoup de photos « nef ou chœur ? » restent à départager.')
A('- Panoramax : l\'ensemble de la marche de thosam du 14/07/2024 compte ~203 vues (baie → Grand Degré) ; le dépôt n\'en a enregistré que 91, on a pris celles-là.\n')
A('## LiDAR : ce que nous avons et ce qu\'il donne\n')
A(LIDAR_GEN+'\n')
A('Limite générale : c\'est un levé **aérien**. Les toits et les sommets sont très bien captés (25 à 40 pts/m²), mais les murs verticaux ne le sont que par des retours rasants (0,5 à 2 pts/m²) : on lit la silhouette, les hauteurs et l\'emprise ; on ne lit ni fenêtres, ni remplages, ni étages, et les parties sous un surplomb ou sous un toit sont des trous. Pas d\'intérieurs. Le maillage photogrammétrique « scan » du dépôt (Traverse.blend, 587 Mo) n\'a pas été ouvert ici.\n')
A('Hauteurs mesurées (NGF, max. des points) : flèche de l\'Archange 158,08 m (la valeur du relevé est 158,72 m : le LiDAR sous-estime la pointe fine d\'environ 0,6 m) ; bras nord ≈ 102,05 m (bâti) et jusqu\'à 104,85 m (pointes) ; toit de la Merveille 92,76 m ; tour de la Liberté 25,88 m ; tour Basse 24,45 m ; tour du Roy 26,19 m ; tour de l\'Arcade 21,79 m.\n')
A('Figure d\'ensemble : "site/vues-aeriennes/lidar/lidar_overview_topdown.png".\n')
A('| zone lacune | verdict LiDAR | ce qu\'on peut en tirer / ce qui manque | figure |')
A('|---|---|---|---|')
order=['abbaye/exterieur/pignon-nord','abbaye/exterieur/nef-flancs','abbaye/exterieur/merveille-faces','site/bois-nord-rochers','abbaye/exterieur/tourelle-escalier','remparts/tour-de-la-liberte','remparts/tour-basse','remparts/tour-du-roi','remparts/tour-denis','remparts/tour-de-la-reine','village/grande-rue','village/ruelles-escaliers']
for p in order:
    v=LIDAR[p];fg=sorted(glob.glob(R+'/'+p+'/lidar/*.png'))
    A('| %s | %s | %s | %s |'%(p,v[0],v[1],'; '.join('"%s"'%os.path.relpath(f,R) for f in fg) or '—'))
A('')
A('Pignon nord, flanc nord de la nef et face nord de la Merveille : même figure de zone (élévation vue du nord + coupe). Tour Boucle, tour Gabriel, tour du Nord : non traitées ; relancer "tools/lidar/zones2.py" en changeant la fenêtre.\n')
A('## Contenu technique\n')
A('- "tools/registry.py" : parties, descriptions, problèmes connus. "tools/classify.py" : règles de classement → "tools/assignments.csv". "tools/link.py" : crée les liens. "tools/build.py" et "tools/build_index.py" : README, planches, manifestes, INDEX. "tools/dl_panoramax.py" : télécharge les vues Panoramax.')
A('- "_sources/" : index Panoramax et images téléchargées (local).')
open(R+'/INDEX.md','w',encoding='utf8').write('\n'.join(L))
print(len('\n'.join(L)))
