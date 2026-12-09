
import json, urllib.request, urllib.parse, re, os, sys, time, random, html
from concurrent.futures import ThreadPoolExecutor
UA={'User-Agent':'MSM-reference-collector/1.0 (Baptiste Dubois personal 3D reconstruction; bap@mail.grokbot.com)'}
ROOT='/workspace/msm-references'
def get(u, binary=False, tries=4):
    for k in range(tries):
        try:
            r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=90).read()
            return r if binary else json.loads(r)
        except Exception as e:
            if k==tries-1: raise
            time.sleep(3*(k+1))
def api(**p):
    p.update(format='json')
    return get('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(p))
def files(cat):
    out=[];cont={}
    while True:
        r=api(action='query',list='categorymembers',cmtitle=cat,cmtype='file',cmlimit=500,**cont)
        out+=[m['title'] for m in r['query']['categorymembers']]
        if 'continue' in r: cont={'cmcontinue':r['continue']['cmcontinue']}
        else: return out
# (category, slug, zone, sub_location, cap)
PLAN=[
 ("Crypte des Gros Piliers","fondations-crypte-gros-piliers","Fondations","Crypte des Gros Piliers",40),
 ("Guest's Hall, Mont Saint-Michel","fondations-salle-des-hotes","Fondations","Salle des Hôtes",35),
 ("Knight's Hall of Mont Saint-Michel","merveille-salle-des-chevaliers","Merveille","Salle des Chevaliers",35),
 ("Refectory of Mont Saint-Michel","merveille-refectoire","Merveille","Réfectoire",35),
 ("Reliefs of the cloister of Mont-Saint-Michel","merveille-cloitre","Merveille","Cloître - sculptures des écoinçons",10),
 ("Cloister of Mont-Saint-Michel","merveille-cloitre","Merveille","Cloître",55),
 ("Aumônerie (Abbey of Mont Saint-Michel)","abbaye-autres-salles","Merveille","Aumônerie",6),
 ("Cellier (Abbey of Mont Saint-Michel)","abbaye-autres-salles","Merveille","Cellier",4),
 ("Chapelle Sainte-Madeleine (Abbey of Mont Saint-Michel)","abbaye-autres-salles","Merveille","Chapelle Sainte-Madeleine",4),
 ("Merveille (Abbey of Mont Saint-Michel)","merveille-exterieur","Merveille","La Merveille",18),
 ("Crypte Saint Martin (Abbey of Mont Saint-Michel)","abbaye-autres-salles","Fondations","Crypte Saint-Martin",8),
 ("Notre-Dame-sous-Terre (Abbey of Mont Saint-Michel)","abbaye-autres-salles","Fondations","Notre-Dame-sous-Terre",10),
 ("Notre-Dame-des-Trente-Cierges (Abbey of Mont Saint-Michel)","abbaye-autres-salles","Fondations","Notre-Dame-des-Trente-Cierges",6),
 ("Salle de l'Aquilon","abbaye-autres-salles","Fondations","Salle de l'Aquilon",6),
 ("Cachot du diable","abbaye-autres-salles","Fondations","Cachot du diable",4),
 ("Promenoir (Abbey of Mont Saint-Michel)","abbaye-autres-salles","Fondations","Promenoir des moines",10),
 ("Chapelle Saint-Etienne (Abbey of Mont Saint-Michel)","abbaye-autres-salles","Fondations","Chapelle Saint-Étienne",8),
 ("Treadwheel crane of Mont Saint-Michel","abbaye-autres-salles","Fondations","Grande roue (poulain)",8),
 ("Escalier nord-sud (Abbey of Mont Saint-Michel)","abbaye-autres-salles","Fondations","Escalier nord-sud",5),
 ("Dortoir (Abbey of Mont Saint-Michel)","abbaye-autres-salles","Abbatiale","Dortoir",3),
 ("Belle Chaise","montee-chatelet-grand-degre","Montée","Belle-Chaise / salle des Gardes",9),
 ("Le Châtelet (Abbey of Mont Saint-Michel)","montee-chatelet-grand-degre","Montée","Châtelet",25),
 ("Escalier du Grand Degré (Abbey of Mont Saint-Michel)","montee-chatelet-grand-degre","Montée","Grand Degré",24),
 ("Cistern of the Chaplaincy of the Mont Saint-Michel Abbey","montee-chatelet-grand-degre","Montée","Citerne de l'Aumônerie",5),
 ("Façade occidentale de l'abbatiale de Mont Saint-Michel","terrasse-ouest-facade","Terrasse","Façade occidentale de l'abbatiale",30),
 ("West terrace of Mont Saint-Michel Abbey","terrasse-ouest-facade","Terrasse","Terrasse de l'Ouest (Saut-Gaultier / parvis)",25),
 ("Views from West terrace of Mont Saint-Michel Abbey","terrasse-ouest-facade","Terrasse","Vue depuis la terrasse de l'Ouest",10),
 ("Statue of Saint Michael and the dragon (Spire of Mont Saint-Michel Abbey)","abbatiale-exterieur-fleche","Abbatiale","Statue de saint Michel (flèche)",15),
 ("Spire of Mont Saint-Michel Abbey","abbatiale-exterieur-fleche","Abbatiale","Flèche et clocher",35),
 ("Exterior of Abbatiale de Mont Saint-Michel","abbatiale-exterieur-fleche","Abbatiale","Abbatiale - extérieur (chevet, arcs-boutants)",33),
 ("Sculptures in Abbatiale de Mont Saint-Michel","abbatiale-interieur","Abbatiale","Sculptures / mobilier",6),
 ("Interior of Abbatiale de Mont Saint-Michel","abbatiale-interieur","Abbatiale","Abbatiale - intérieur",80),
 ("Garden of Mont Saint-Michel abbey","jardins","Village","Jardin de l'abbaye",12),
 ("Gardens in Mont Saint-Michel","jardins","Village","Jardins du bourg",22),
 ("Jardins de la Croix de Jérusalem (Le Mont-Saint-Michel)","jardins","Village","Jardins de la Croix de Jérusalem",2),
 ("Maison et jardin du chapeau blanc (Le Mont-Saint-Michel)","jardins","Village","Jardin du Chapeau Blanc",2),
 ("Terrasse de la Maison-Rouge (Le Mont-Saint-Michel)","jardins","Village","Terrasse de la Maison-Rouge",1),
 ("Jardins Sainte-Catherine (Le Mont-Saint-Michel)","jardins","Village","Jardins Sainte-Catherine",1),
 ("Porte de l'Avancée du Village","village-portes-entree","Village","Porte de l'Avancée",12),
 ("Porte du Roy (Mont Saint-Michel)","village-portes-entree","Village","Porte du Roy",18),
 ("Corps-de-garde des Bourgeois","village-portes-entree","Village","Corps de garde des Bourgeois / Porte du Boulevard",13),
 ("Bombardes au Mont-Saint-Michel","village-portes-entree","Village","Michelettes (bombardes)",8),
 ("Immeubles et terrains de l'entrée (Le Mont-Saint-Michel)","village-portes-entree","Village","Entrée du bourg",10),
 ("Logis Tiphaine Raguenel (Le Mont-Saint-Michel)","village-grande-rue","Village","Logis Tiphaine Raguenel",12),
 ("Maison de l'Artichaut (Le Mont-Saint-Michel)","village-grande-rue","Village","Maison de l'Artichaut",6),
 ("Maison de la Truie-qui-File","village-grande-rue","Village","Maison de la Truie-qui-File",6),
 ("Hôtel Poulard (Mont-Saint-Michel)","village-grande-rue","Village","Hôtel / Mère Poulard",8),
 ("Vieux logis (Mont-Saint-Michel)","village-grande-rue","Village","Vieux logis",5),
 ("Ancien presbytère (Le Mont-Saint-Michel)","village-grande-rue","Village","Ancien presbytère",6),
 ("Streets in Mont Saint-Michel","village-grande-rue","Village","Grande Rue et venelles",70),
 ("Statue of Jeanne d'Arc (Mont Saint-Michel)","village-saint-pierre-cimetiere","Village","Statue de Jeanne d'Arc (Saint-Pierre)",6),
 ("Interior of Eglise Saint-Pierre du Mont Saint-Michel","village-saint-pierre-cimetiere","Village","Église Saint-Pierre - intérieur",25),
 ("Eglise Saint-Pierre du Mont Saint-Michel","village-saint-pierre-cimetiere","Village","Église Saint-Pierre",40),
 ("Cimetière communal (Le Mont-Saint-Michel)","village-saint-pierre-cimetiere","Village","Cimetière",25),
 ("Tour du Nord (Mont Saint-Michel)","remparts-tours","Village","Tour du Nord",13),
 ("Tour Boucle","remparts-tours","Village","Tour Boucle (bastion)",18),
 ("Tour Gabrielle (Mont Saint-Michel)","remparts-tours","Village","Tour Gabriel",22),
 ("Tour de la Liberté (Mont Saint-Michel)","remparts-tours","Village","Tour de la Liberté",3),
 ("Tour de la Reine (Mont Saint-Michel)","remparts-tours","Village","Tour de la Reine",11),
 ("Tour Basse (Mont Saint-Michel)","remparts-tours","Village","Tour Basse",3),
 ("Tour de l'Arcade (Mont Saint-Michel)","remparts-tours","Village","Tour de l'Arcade",4),
 ("Tour du Roy (Mont Saint-Michel)","remparts-tours","Village","Tour du Roy",2),
 ("Tour Denis (Mont Saint-Michel)","remparts-tours","Village","Tour Denis",1),
 ("Enceinte des Fanils (Mont-Saint-Michel)","remparts-tours","Village","Enceinte des Fanils",10),
 ("Ramparts of Mont Saint-Michel","remparts-tours","Village","Remparts / chemin de ronde",60),
 ("Chapelle Saint-Aubert (Le Mont-Saint-Michel)","chapelle-saint-aubert","Village (hors parcours)","Chapelle Saint-Aubert",20),
 ("Fontaine Saint-Aubert (Le Mont-Saint-Michel)","chapelle-saint-aubert","Village (hors parcours)","Fontaine Saint-Aubert",4),
 ("Christmas lights in Mont Saint-Michel","nuit","Extérieur (scan Drones-Center)","Illuminations de Noël",10),
 ("Mont Saint-Michel at night","nuit","Extérieur (scan Drones-Center)","Le Mont de nuit",50),
 ("Aerial views of Mont Saint-Michel","aerien","Extérieur (scan Drones-Center)","Vue aérienne",17),
 ("Satellite pictures of the Bay of Mont-Saint-Michel","aerien","Extérieur (scan Drones-Center)","Vue satellite de la baie",4),
 ("Pont-passerelle du Mont Saint-Michel","passerelle-barrage","Extérieur / baie","Pont-passerelle",35),
 ("Barrage sur le Couesnon","passerelle-barrage","Extérieur / baie","Barrage du Couesnon",12),
 ("Abbey of Mont Saint-Michel","abbaye-exterieur-divers","Abbaye (à reclasser)","Abbaye",40),
 ("Exterior of Mont Saint-Michel abbey","abbaye-exterieur-divers","Abbaye (à reclasser)","Abbaye - extérieur",90),
 ("Quality images of Mont Saint-Michel","exterieur-vue-baie","Extérieur (scan Drones-Center)","Qualité (Commons QI)",26),
 ("Mont Saint-Michel at sunset","exterieur-vue-baie","Extérieur (scan Drones-Center)","Coucher de soleil",15),
 ("Overview of Mont Saint-Michel","exterieur-vue-baie","Extérieur (scan Drones-Center)","Vue d'ensemble",30),
 ("General views of Mont Saint-Michel","exterieur-vue-baie","Extérieur (scan Drones-Center)","Vue générale",50),
 ("Remote views of Mont Saint-Michel","exterieur-vue-baie","Extérieur (scan Drones-Center)","Vue lointaine (depuis la baie / la côte)",50),
 ("Mudflat of Mont Saint-Michel","exterieur-vue-baie","Extérieur / baie","Grève / estran",15),
 ("Tombelaine from Mont Saint-Michel","exterieur-vue-baie","Extérieur / baie","Tombelaine (vue depuis le Mont)",3),
 ("Mont Saint-Michel","exterieur-vue-baie","Extérieur (scan Drones-Center)","Le Mont (divers)",40),
]
def strip(s):
    s=re.sub(r'<[^>]+>','',s or ''); return html.unescape(s).strip()
def main():
    seen=set(); cands=[]
    for cat,slug,zone,sub,cap in PLAN:
        t=[x for x in files('Category:'+cat) if x not in seen]
        rows=[]
        for i in range(0,len(t),50):
            r=api(action='query',prop='imageinfo|categories',titles='|'.join(t[i:i+50]),iiprop='url|size|mime|extmetadata',iiurlwidth=1920,
                  iiextmetadatafilter='Artist|LicenseShortName|LicenseUrl|DateTimeOriginal|ImageDescription|GPSLatitude|GPSLongitude|ObjectName',cllimit=500)
            for p in r['query']['pages'].values():
                if 'imageinfo' not in p: continue
                ii=p['imageinfo'][0]; em=ii.get('extmetadata',{})
                g=lambda k: strip(em.get(k,{}).get('value',''))
                rows.append(dict(title=p['title'],w=ii['width'],h=ii['height'],mime=ii['mime'],url=ii['url'],thumb=ii.get('thumburl'),page=ii['descriptionurl'],
                    author=g('Artist')[:200],license=g('LicenseShortName'),license_url=g('LicenseUrl'),date=g('DateTimeOriginal'),desc=g('ImageDescription')[:600],
                    lat=g('GPSLatitude'),lon=g('GPSLongitude'),cats=[c['title'][9:] for c in p.get('categories',[])]))
        ok=[]
        for x in rows:
            if x['mime'] not in ('image/jpeg','image/png','image/tiff','image/webp'): continue
            if max(x['w'],x['h'])<1200: continue
            m=re.search(r'(1[89]\d\d|20\d\d)',x['date'])
            if m and int(m.group(1))<1990: continue
            if not m and any(k in ' '.join(x['cats']).lower() for k in ['century','engraving','postcard','drawing','painting','médiathèque','historical']): continue
            ok.append(x)
        # diversify by author, prefer larger
        random.seed(slug+cat)
        ok.sort(key=lambda x:-(min(x['w'],x['h'])))
        by={}
        for x in ok: by.setdefault(x['author'][:40],[]).append(x)
        pick=[]
        while len(pick)<cap and any(by.values()):
            for a in list(by):
                if by[a] and len(pick)<cap: pick.append(by[a].pop(0))
        for x in pick:
            seen.add(x['title']); x.update(slug=slug,zone=zone,sub=sub,cat=cat); cands.append(x)
        print(f'{cat[:60]:60s} files={len(t):4d} ok={len(ok):4d} pick={len(pick)}',flush=True)
    json.dump(cands,open(ROOT+'/work/commons_candidates.json','w'),ensure_ascii=False,indent=0)
    print('total',len(cands))
if __name__=='__main__':
    os.makedirs(ROOT+'/work',exist_ok=True); main()
