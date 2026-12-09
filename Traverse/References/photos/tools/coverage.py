
import json, csv, collections, math
from pyproj import Transformer
T=Transformer.from_crs('EPSG:4326','EPSG:2154',always_xy=True)
ROOT='/workspace/msm-references'
R=json.load(open(ROOT+'/manifest.json'))
for r in R:
    r['blender_x']=r['blender_y']=r['blender_cam_hint']=''
    if r['gps']:
        la,lo=map(float,r['gps'].split(',')); x,y=T.transform(lo,la); bx,by=x-367760,y-6846810
        r['blender_x']=round(bx,1); r['blender_y']=round(by,1)
        d=math.hypot(bx,by)
        if d>350: r['blender_cam_hint']=f'camera at ({bx:.0f}, {by:.0f}, sol+1.6 m) looking at (0, 0, 90); GPS précision ~5-30 m'
        else: r['blender_cam_hint']=f'position approx. ({bx:.0f}, {by:.0f}) sur le rocher - GPS souvent imprécis à cette échelle, indice seulement'
json.dump(R,open(ROOT+'/manifest.json','w'),ensure_ascii=False,indent=1)
with open(ROOT+'/manifest.csv','w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=list(R[0].keys())); w.writeheader(); w.writerows(R)
ORDER=[('exterieur-vue-baie','Extérieur (scan Drones-Center) + baie','Le Mont entier vu de la baie, de la passerelle, des herbus'),('aerien','Extérieur (scan Drones-Center)','Vues aériennes / drone'),
 ('nuit','Extérieur (scan Drones-Center)','Le Mont de nuit'),('passerelle-barrage','Extérieur / baie (hors modèle)','Pont-passerelle, barrage du Couesnon, ancienne digue'),
 ('village-portes-entree','Village','Porte de l\'Avancée, Porte du Boulevard, Porte du Roy, michelettes'),('village-grande-rue','Village','Grande Rue, venelles, maisons, bourg de nuit'),
 ('village-saint-pierre-cimetiere','Village','Église Saint-Pierre (ext./int.), cimetière, Jeanne d\'Arc'),('remparts-tours','Village','Remparts, chemin de ronde, tours'),
 ('jardins','Village','Jardins du bourg et de l\'abbaye'),('chapelle-saint-aubert','Village (hors parcours continu)','Chapelle et fontaine Saint-Aubert'),
 ('montee-chatelet-grand-degre','Montée','Châtelet, Belle-Chaise/salle des Gardes, Grand Degré, ponts'),('terrasse-ouest-facade','Terrasse + Seuils','Terrasse de l\'Ouest, façade occidentale, vues depuis la terrasse'),
 ('abbatiale-exterieur-fleche','Abbatiale (extérieur)','Flèche, statue de saint Michel, chevet, arcs-boutants, portails'),('abbatiale-interieur','Abbatiale','Nef romane, chœur gothique, transept'),
 ('merveille-exterieur','Merveille','Face nord de la Merveille'),('merveille-cloitre','Merveille','Cloître'),('merveille-refectoire','Merveille','Réfectoire'),('merveille-salle-des-chevaliers','Merveille','Salle des Chevaliers'),
 ('fondations-salle-des-hotes','Fondations','Salle des Hôtes'),('fondations-crypte-gros-piliers','Fondations','Crypte des Gros Piliers'),
 ('abbaye-autres-salles','Fondations / Merveille (hors parcours du modèle)','Cryptes Saint-Martin et N.-D.-sous-Terre, promenoir, grande roue, aumônerie, chapelle Saint-Étienne...'),
 ('abbaye-exterieur-divers','Abbaye (extérieur, à reclasser)','Vues extérieures de l\'abbaye sans emplacement précis')]
c=collections.Counter(r['location_slug'] for r in R)
L=['# Couverture du jeu de références - Mont-Saint-Michel','',f'Total : **{len(R)} images** ({sum(1 for r in R if r["video_url"])} images extraites de 2 vidéos Wikimedia Commons, le reste vient de Wikimedia Commons). {sum(1 for r in R if max(map(int,r["saved_size"].split("x")))>=1600)} images font au moins 1600 px sur le grand côté. {sum(1 for r in R if r["gps"])} images sont géolocalisées, avec une position convertie en coordonnées Blender (§blender_x§, §blender_y§).','',
 'Les zones de la colonne « Zone du modèle » reprennent les zones de §Traverse/Construction/zones.py§ du dépôt : Village, Fondations, Terrasse, Abbatiale, Merveille, Seuils, Montée. Le scan Drones-Center couvre l\'extérieur.','',
 '| Dossier | Zone du modèle | Contenu | Images | Intérieur | Ext./rue | Détail | Géolocalisées | Planche contact |','|---|---|---|---:|---:|---:|---:|---:|---|']
for s,z,d in ORDER:
    S=[r for r in R if r['location_slug']==s]
    vt=collections.Counter(r['view_type'] for r in S)
    sheets=' '.join(f'[{i+1}](contact_sheets/{s}{"" if len(S)<=60 else "_"+str(i+1)}.jpg)' for i in range(math.ceil(len(S)/60)))
    L.append(f'| §images/{s}/§ | {z} | {d} | {len(S)} | {vt["interior"]} | {vt["exterior"]+vt["street-level"]+vt["from-bay"]+vt["aerial"]+vt["panorama"]} | {vt["detail"]} | {sum(1 for r in S if r["gps"])} | {sheets} |')
L+=['','## Sous-emplacements par dossier','']
for s,z,d in ORDER:
    sc=collections.Counter(r['sub_location'] for r in R if r['location_slug']==s)
    L.append(f'- **{s}** : '+', '.join(f'{k} ({v})' for k,v in sc.most_common()))
L+=['','## Conditions de prise de vue','']
for k,t in [('time_of_day','Moment de la journée'),('tide_state','Marée'),('view_type','Type de vue')]:
    L.append(f'- **{t}** : '+', '.join(f'{a} ({b})' for a,b in collections.Counter(r[k] for r in R).most_common()))
L+=['','## Manques par rapport au modèle','','| Zone du modèle | Élément | Photos | Commentaire |','|---|---|---:|---|']
def cnt(f): return sum(1 for r in R if f(r))
gaps=[('Montée','Salle des maquettes (passage vers la terrasse ouest)',0,'Aucune photo trouvée sur Commons. La salle est fermée ou peu photographiée. Il faut une visite sur place ou les plans du CMN.'),
('Seuils','Seuils et portes intérieures nord/sud de l\'église (dix marches restituées)',cnt(lambda r:any(k in (r['title']+r['description']).lower() for k in ['porte sud','south door','portail sud','porte_sud'])),'Le portail sud est visible sur quelques vues extérieures, mais l\'intérieur des seuils n\'a presque pas de photos. C\'est cohérent avec le fait que le dépôt les qualifie de restitution.'),
('Montée','Terrasse du Saut-Gaultier',cnt(lambda r:'gaultier' in (r['title']+r['description']).lower()),'Elle apparaît dans §terrasse-ouest-facade/§, mais peu de vues sont nommées ainsi.'),
('Village','Six intérieurs de maisons (auberge, fournil...)',0,'Ce sont des interprétations du dépôt. Il n\'existe pas de référence réelle, sauf le musée du Logis Tiphaine Raguenel.'),
('Village','Ruelle des Cocus',cnt(lambda r:'cocus' in (r['title']+r['description']).lower()),'La ruelle n\'est presque jamais nommée. Elle se trouve peut-être parmi les venelles non précisées de §village-grande-rue/§.'),
('Village','Tour de la Liberté / Tour Basse / Tour du Roy / Tour Denis',cnt(lambda r:any(k in r['sub_location'] for k in ['Liberté','Tour Basse','Tour du Roy','Tour Denis'])),'Il n\'y a que 2 ou 3 photos par tour, et aucune pour la Tour Denis.'),
('Village','Porte du Boulevard / corps de garde des Bourgeois',cnt(lambda r:'Boulevard' in r['sub_location']),'La Commons n\'a que 2 photos utilisables.'),
('Extérieur','Vues aériennes',c['aerien'],'Il y en a peu. Pour un recalage, l\'orthophoto IGN déjà utilisée dans le dépôt reste la meilleure source.'),
('Extérieur','Vues lointaines prises du nord ou de l\'ouest (cap connu)',cnt(lambda r:r['location_slug'] in ('exterieur-vue-baie','aerien','nuit') and r['camera_direction'].split()[0] in ('S','SE','SW','E','W')),'La plupart des vues lointaines sont prises du sud, depuis la passerelle ou les herbus. Les vues prises du nord (Tombelaine) ou de l\'ouest sont rares.'),
('Toutes','État de la marée renseigné',cnt(lambda r:r['tide_state'].startswith(('haute','basse'))),'Il n\'est connu que pour une minorité d\'images. Les autres sont marquées « non déterminé ».'),
('Toutes','Cap de la caméra renseigné',cnt(lambda r:r['camera_direction']!='non déterminé'),'Il est déduit du GPS (vues lointaines) ou du cap Commons. Il manque pour la plupart des vues rapprochées.'),
('Vidéo','Images de vidéos',sum(1 for r in R if r['video_url']),'YouTube a refusé le téléchargement depuis mon ordinateur (contrôle anti-robot). Seules 2 vidéos libres de Wikimedia Commons ont été utilisées, dont l\'une est ancienne et en définition SD.')]
for g in gaps: L.append(f'| {g[0]} | {g[1]} | {g[2]} | {g[3]} |')
open(ROOT+'/COVERAGE.md','w').write(('\n'.join(L)+'\n').replace('§',chr(96)))
print('\n'.join(L)[-2500:])
