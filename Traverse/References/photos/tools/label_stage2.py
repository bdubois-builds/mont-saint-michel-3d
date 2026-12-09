
import json, os, re, shutil, csv, sys
sys.path.insert(0,'/workspace/msm-references/tools')
from contact_sheet import sheet
import importlib.util
ROOT='/workspace/msm-references'; W=ROOT+'/work'
R=json.load(open(W+'/labeled_stage1.json'))
DROP={1157,1159,1171,1167,1177,1287,1292,1293,1298,1338,1371,1449,1485,1446,1418,1447,1493,700,829,870,873,875,876,877,878,879,860,1162,1095,1097,1105,1106,1108,1118,1146}
PLAN={1172,203,82,126}
MOVE={}
def mv(slug,ids):
    for i in ids: MOVE[i]=slug
mv('merveille-cloitre',[1161,1174,1179,1181,1183,1185,1186,1187,1188,1189,1191,1194])
mv('merveille-refectoire',[1184]); mv('terrasse-ouest-facade',[1160,1193,297])
mv('abbaye-autres-salles',[1164,1165,1173,1175,1178,1182,1190,1180,1192])
mv('exterieur-vue-baie',[1169,1200,1214,1236,1247,1255,1268,1269,1270,1202,1204,1221,1225,1234,1235,1238,1241,1242,1246,1259,1280,952,976,1011,991,1048,1067,1078])
mv('chapelle-saint-aubert',[1294]); mv('remparts-tours',[1308,1478,1479,1480])
mv('village-grande-rue',[1288,1337,1468,1472,1475,1477,1482,1483,1487,1491,1495,1496,1497,1503,1037,1039,1041,1044,1063,1073,1081,1084,1466,1473,1498])
mv('village-portes-entree',[1488,1494]); mv('abbaye-exterieur-divers',[1469,1470,1481,1489,1492,1499,1502,298])
mv('abbatiale-exterieur-fleche',[1474]); mv('jardins',[1501])
HIGH={1345,1350,1358,1484,1534}
SUBDEF={'merveille-cloitre':'Cloître','merveille-refectoire':'Réfectoire','terrasse-ouest-facade':'Façade occidentale / terrasse de l\'Ouest','abbaye-autres-salles':'Salle de l\'abbaye non identifiée (à confirmer)',
 'exterieur-vue-baie':'Le Mont vu de près ou depuis la baie','chapelle-saint-aubert':'Chapelle Saint-Aubert','remparts-tours':'Remparts / chemin de ronde','village-grande-rue':'Bourg (rue ou façade non précisée)',
 'village-portes-entree':'Entrée du bourg / portes','abbaye-exterieur-divers':'Abbaye - extérieur (vue non précisée)','abbatiale-exterieur-fleche':'Abbatiale - extérieur','jardins':'Jardins'}
spec=importlib.util.spec_from_file_location('l1',ROOT+'/tools/label_stage1.py')
src=open(ROOT+'/tools/label_stage1.py').read().split('recs=[]')[0].replace("aube|dawn","\\baube\\b|dawn")
ns={}; exec(src,ns)
out=[]
for r in R:
    i=r['id']
    if i in DROP: continue
    if i in MOVE and MOVE[i]!=r['slug']:
        r['slug']=MOVE[i]; r['location']=ns['ZONE'][r['slug']]; r['sub_location']=SUBDEF[r['slug']]
        if r['slug']=='village-grande-rue' and r['lum']<45: r['sub_location']='Bourg de nuit (rue non précisée)'
        r['view_type']=ns['VIEW'].get(r['slug'],'exterior') if r['view_type'] not in ('detail','panorama') else r['view_type']
        if r['slug']=='exterieur-vue-baie' and r['view_type']=='from-bay' and i in (1202,1204,1221,1225,1234,1235,1238,1241,1242,1246,1259,1280): r['view_type']='exterior'
    if i in PLAN: r['view_type']='plan / dessin'
    if 300<=i<=308 or i==330: r['sub_location']='Belle-Chaise / salle des Gardes (intérieur)'; r['view_type']='interior'
    if 674<=i<=682: r['sub_location']='Logis Tiphaine Raguenel (musée, intérieur)'; r['view_type']='interior'
    if r['slug']=='nuit' and r['src']=='commons': pass
    text=' '.join([r['title'],r['description'],r['sub_location']])
    if r['src']=='commons': r['time_of_day']=ns['tod'](r['date_taken'],r['lum'],text,r['slug'])
    if r['view_type']=='interior' or r['slug'] in ns['INTERIOR']: r['time_of_day']='n/a (intérieur)'; r['tide_state']='n/a'
    if r['slug'].startswith('village') and r['view_type']=='interior': r['tide_state']='n/a'
    if i in HIGH: r['tide_state']='haute (île) [vérifié visuellement]'
    elif r['tide_state'].startswith(('haute','basse')): r['tide_state']+=' [d\'après la description]'
    out.append(r)
# write files
IMG=ROOT+'/images'
if os.path.exists(IMG): shutil.rmtree(IMG)
from collections import defaultdict
g=defaultdict(list)
for r in out: g[r['slug']].append(r)
FIELDS=['filename','location_slug','location','sub_location','view_type','camera_direction','viewpoint','time_of_day','tide_state','notable_features','source_url','image_url','author','license','license_url','date_taken','gps','video_url','video_timestamp','title','description','orig_size','saved_size']
rows=[]
from PIL import Image
for s,L in g.items():
    os.makedirs(f'{IMG}/{s}',exist_ok=True)
    L.sort(key=lambda r:(r['sub_location'],r['src'],r['id']))
    for n,r in enumerate(L,1):
        fn=f'{s}_{n:03d}.jpg'; shutil.copy(r['raw'],f'{IMG}/{s}/{fn}')
        im=Image.open(f'{IMG}/{s}/{fn}')
        row={k:r.get(k,'') for k in FIELDS}; row.update(filename=f'images/{s}/{fn}',location_slug=s,saved_size=f'{im.width}x{im.height}')
        rows.append(row)
with open(ROOT+'/manifest.csv','w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=FIELDS); w.writeheader(); w.writerows(rows)
json.dump(rows,open(ROOT+'/manifest.json','w'),ensure_ascii=False,indent=1)
os.makedirs(ROOT+'/contact_sheets',exist_ok=True)
for f in os.listdir(ROOT+'/contact_sheets'): os.remove(ROOT+'/contact_sheets/'+f)
for s in g:
    L=[x for x in rows if x['location_slug']==s]
    for k in range(0,len(L),60):
        part='' if len(L)<=60 else f'_{k//60+1}'
        sheet([(ROOT+'/'+x['filename'],x['filename'].split('/')[-1].replace('.jpg','')[-3:]+' '+x['sub_location'][:30]) for x in L[k:k+60]],f'{ROOT}/contact_sheets/{s}{part}.jpg',cols=6,tw=320,title=f'{s}  ({len(L)} images)  - {L[0]["location"]}')
from collections import Counter
c=Counter(x['location_slug'] for x in rows); print(len(rows)); 
for s,n in sorted(c.items(),key=lambda x:-x[1]): print(n,s)
