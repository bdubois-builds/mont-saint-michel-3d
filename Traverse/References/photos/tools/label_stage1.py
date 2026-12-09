
import json, re, os, math, shutil, csv, sys, glob
from PIL import Image
import imagehash, numpy as np
ROOT='/workspace/msm-references'; W=ROOT+'/work'
C=json.load(open(W+'/commons_candidates.json')); H=json.load(open(W+'/headings.json'))
picks=json.load(open(W+'/video_picks.json')); fsel=json.load(open(W+'/frames_selected.json'))
MONT=(48.63606,-1.51146)
ZONE={'fondations-crypte-gros-piliers':'Fondations','fondations-salle-des-hotes':'Fondations','merveille-salle-des-chevaliers':'Merveille','merveille-refectoire':'Merveille',
 'merveille-cloitre':'Merveille','merveille-exterieur':'Merveille','abbaye-autres-salles':'Fondations / Merveille (salles hors parcours du modèle)','montee-chatelet-grand-degre':'Montée',
 'terrasse-ouest-facade':'Terrasse + Seuils (portail occidental)','abbatiale-exterieur-fleche':'Abbatiale (extérieur, scan Drones-Center)','abbatiale-interieur':'Abbatiale',
 'jardins':'Village','village-portes-entree':'Village','village-grande-rue':'Village','village-saint-pierre-cimetiere':'Village','remparts-tours':'Village',
 'chapelle-saint-aubert':'Village (hors parcours continu)','nuit':'Extérieur (scan Drones-Center)','aerien':'Extérieur (scan Drones-Center)','passerelle-barrage':'Extérieur / baie (hors modèle)',
 'abbaye-exterieur-divers':'Abbaye extérieur (scan Drones-Center)','exterieur-vue-baie':'Extérieur (scan Drones-Center) + baie'}
VIEW={'fondations-crypte-gros-piliers':'interior','fondations-salle-des-hotes':'interior','merveille-salle-des-chevaliers':'interior','merveille-refectoire':'interior','merveille-cloitre':'interior',
 'abbaye-autres-salles':'interior','abbatiale-interieur':'interior','village-grande-rue':'street-level','village-portes-entree':'street-level','village-saint-pierre-cimetiere':'street-level',
 'remparts-tours':'exterior','jardins':'exterior','nuit':'from-bay','aerien':'aerial','passerelle-barrage':'from-bay','exterieur-vue-baie':'from-bay'}
INTERIOR={k for k,v in VIEW.items() if v=='interior'}
FEAT=[(r'fl[eè]che|spire|clocher|steeple|bell ?tower','flèche/clocher'),(r'saint[- ]michel.*(statue|archange)|statue.*saint[- ]michel|archangel|archange|st\.? michael','statue de saint Michel'),
 (r'arc[s]?-boutant|flying buttress|buttress|contrefort','arcs-boutants/contreforts'),(r'chevet|apse|abside','chevet'),(r'ch(œ|oe)ur|choir|chancel','chœur'),(r'\bnef\b|nave','nef'),
 (r'transept','transept'),(r'merveille','Merveille'),(r'clo[iî]tre|cloister','cloître'),(r'r[ée]fectoire|refectory','réfectoire'),(r'chevaliers|knight','salle des Chevaliers'),
 (r'h[ôo]tes|guest','salle des Hôtes'),(r'gros piliers','crypte des Gros Piliers'),(r'grand degr[ée]','Grand Degré'),(r'ch[âa]telet','Châtelet'),(r'belle[- ]chaise','Belle-Chaise'),
 (r'tour gabriel','tour Gabriel'),(r'tour du nord','tour du Nord'),(r'libert[ée]','tour de la Liberté'),(r'tour boucle','tour Boucle'),(r'tour de la reine','tour de la Reine'),
 (r'porte du roy|king.?s gate','porte du Roy'),(r'avanc[ée]e','porte de l\'Avancée'),(r'boulevard','porte du Boulevard'),(r'grande[- ]rue|main street','Grande Rue'),
 (r'saint[- ]pierre','église Saint-Pierre'),(r'cimeti[èe]re|cemetery','cimetière'),(r'rempart|rampart|chemin de ronde','remparts'),(r'm[âa]chicoulis|machicolation','mâchicoulis'),
 (r'vitrail|stained','vitraux'),(r'chapiteau|capital','chapiteaux'),(r'vo[ûu]te|vault','voûtes'),(r'passerelle|footbridge|bridge','pont-passerelle'),(r'barrage|\bdam\b','barrage'),
 (r'tombelaine','Tombelaine'),(r'terrasse|terrace','terrasse'),(r'fa[çc]ade','façade'),(r'roue|treadwheel|wheel','grande roue'),(r'jardin|garden','jardin'),(r'chemin[ée]e|fireplace','cheminées'),
 (r'portail|portal|doorway','portail'),(r'toit|roof','toitures'),(r'gargouille|gargoyle','gargouilles'),(r'colonnette|column','colonnes'),(r'saint[- ]aubert','chapelle Saint-Aubert'),(r'michelette|bombard','michelettes')]
def feats(t,slug):
    t=t.lower(); out=[]
    for rx,n in FEAT:
        if re.search(rx,t) and n not in out: out.append(n)
    return out
def bearing(a,b):
    la1,lo1,la2,lo2=map(math.radians,(*a,*b)); y=math.sin(lo2-lo1)*math.cos(la2); x=math.cos(la1)*math.sin(la2)-math.sin(la1)*math.cos(la2)*math.cos(lo2-lo1)
    return (math.degrees(math.atan2(y,x))+360)%360
def dist(a,b):
    la1,lo1,la2,lo2=map(math.radians,(*a,*b)); return 6371000*2*math.asin(math.sqrt(math.sin((la2-la1)/2)**2+math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2))
def card(d): return ['N','NE','E','SE','S','SW','W','NW'][int(((d+22.5)%360)//45)]
HEAD={'N':0,'NNE':22,'NE':45,'ENE':67,'E':90,'ESE':112,'SE':135,'SSE':157,'S':180,'SSW':202,'SW':225,'WSW':247,'W':270,'WNW':292,'NW':315,'NNW':337}
def reslug(slug,text,lum,ar):
    t=text.lower()
    if slug in ('exterieur-vue-baie','abbaye-exterieur-divers'):
        if re.search(r'\bnight\b|\bnuit\b|nocturn|illumin|by night|de nuit',t) or lum<38: return 'nuit'
        if re.search(r'a[ée]rien|aerial|from the air|vue du ciel|drone|helicopt|h[ée]licopt|from above|avion|airplane',t): return 'aerien'
        if re.search(r'passerelle|footbridge|barrage|couesnon dam|\bdam\b',t): return 'passerelle-barrage'
    if slug=='abbaye-exterieur-divers':
        for rx,s in [(r'merveille|north face|face nord|nordseite',  'merveille-exterieur'),(r'grand degr|ch[âa]telet|belle[- ]chaise|barbacane|barbican','montee-chatelet-grand-degre'),
                     (r'terrasse de l.ouest|west terrace|saut[- ]gaultier|parvis|westfassade|fa[çc]ade occidentale|west front','terrasse-ouest-facade'),
                     (r'fl[eè]che|spire|clocher|chevet|apse|abside|buttress|arc.?boutant|dentelle','abbatiale-exterieur-fleche'),(r'jardin|garden','jardins'),(r'clo[iî]tre|cloister','merveille-cloitre'),
                     (r'rempart|rampart|tour gabriel|tour du nord|tour boucle','remparts-tours'),(r'grande[- ]rue|main street','village-grande-rue')]:
            if re.search(rx,t): return s
    return slug
def subrefine(slug,sub,t):
    t=t.lower()
    if slug=='abbatiale-interieur':
        if re.search(r'ch(œ|oe)ur|choir|chancel|chor\b|apse|abside|ambulatory|d[ée]ambulatoire',t): return 'Chœur gothique / déambulatoire'
        if re.search(r'\bnef\b|nave|langhaus|schiff',t): return 'Nef romane'
        if re.search(r'transept|croisée|crossing',t): return 'Transept / croisée'
        if re.search(r'orgue|organ',t): return 'Orgue'
        if re.search(r'chapel|chapelle',t): return 'Chapelles'
        if re.search(r'statue|sculpt|relief|plaque|tomb|gisant|vitrail|stained',t): return 'Mobilier / sculptures / vitraux'
    return sub
def tod(date,lum,t,slug):
    t=t.lower()
    if slug in INTERIOR: return 'n/a (intérieur)'
    if re.search(r'sunset|coucher|couchant|sonnenuntergang',t): return 'coucher de soleil'
    if re.search(r'sunrise|lever du soleil|aube|dawn|sonnenaufgang',t): return 'lever de soleil'
    if re.search(r'\bnight\b|\bnuit\b|nocturn|blue hour|heure bleue',t) or lum<38: return 'nuit / heure bleue'
    m=re.search(r'\b(\d{4})[-:](\d\d)[-:](\d\d)[ T](\d\d):(\d\d)',date)
    if m:
        h=int(m.group(4))
        if h==0 and m.group(5)=='00': return 'jour (heure inconnue)'
        return 'matin' if 5<=h<11 else 'midi' if h<15 else 'après-midi' if h<19 else 'soir' if h<22 else 'nuit'
    return 'jour (heure inconnue)' if lum>=70 else 'non déterminé'
def tide(t,slug):
    t=t.lower()
    if slug in INTERIOR: return 'n/a'
    if re.search(r'high tide|mar[ée]e haute|haute mer|grande mar[ée]e|grandes mar[ée]es|spring tide|flut\b|hochwasser|island again|redevient une [îi]le|insular',t): return 'haute (île)'
    if re.search(r'low tide|mar[ée]e basse|mudflat|gr[èe]ve|estran|ebbe|niedrigwasser|sable|sand|quicksand|tidal flat',t): return 'basse (grève découverte)'
    return 'non déterminé'
def lum_of(p):
    im=Image.open(p).convert('L'); im.thumbnail((256,256)); return float(np.asarray(im).mean())
def autocrop(im):
    g=np.asarray(im.convert('L'),dtype=float); cols=np.where(g.mean(0)>14)[0]; rows=np.where(g.mean(1)>14)[0]
    if len(cols) and len(rows): return im.crop((cols[0],rows[0],cols[-1]+1,rows[-1]+1))
    return im
recs=[]
for i,x in enumerate(C):
    p=f'{W}/raw/wmc_{i:04d}.jpg'
    if not os.path.exists(p): continue
    text=' '.join([x['title'],x['desc'],' '.join(x['cats']),x['cat'],x['sub']])
    im=Image.open(p); w,h=im.size; lum=lum_of(p)
    slug=reslug(x['slug'],x['title']+' '+x['desc']+' '+' '.join(x['cats']),lum,w/h)
    sub=x['sub'] if slug==x['slug'] else {'nuit':'Le Mont de nuit','aerien':'Vue aérienne','passerelle-barrage':'Pont-passerelle / barrage','merveille-exterieur':'La Merveille (extérieur)',
        'montee-chatelet-grand-degre':'Châtelet / Grand Degré','terrasse-ouest-facade':'Terrasse de l\'Ouest / façade','abbatiale-exterieur-fleche':'Abbatiale - extérieur','jardins':'Jardins',
        'merveille-cloitre':'Cloître','remparts-tours':'Remparts','village-grande-rue':'Grande Rue'}.get(slug,x['sub'])
    if slug=='abbaye-exterieur-divers': sub='Abbaye - extérieur (vue non précisée)'
    sub=subrefine(slug,sub,text)
    vt=VIEW.get(slug,'exterior')
    if re.search(r'detail|d[ée]tail|chapiteau|capital|relief|statue|sculpt|gargo|close.?up|inscription|plaque|carving',text.lower()) and slug not in ('exterieur-vue-baie','aerien','nuit'): vt='detail'
    if w/h>2.3 or re.search(r'panoram',text.lower()): vt='panorama'
    hh=H.get(x['title'],{}); cam=None; camdir=''; vp=''
    try: cam=(float(x['lat']),float(x['lon'])) if x['lat'] and x['lon'] else None
    except: cam=None
    if cam and abs(cam[0]-48.6)<0.6 and abs(cam[1]+1.5)<0.8:
        d=dist(MONT,cam); bfrom=bearing(MONT,cam)
        if d>350:
            camdir=card(bearing(cam,MONT)); vp=f'caméra à {d/1000:.2f} km au {card(bfrom)} de l\'abbaye, regard vers le {camdir}'
        else: vp=f'caméra sur le rocher, à {d:.0f} m au {card(bfrom)} du sommet de l\'abbaye'
    else: cam=None
    if hh.get('heading'):
        hv=hh['heading'].upper(); deg=HEAD.get(hv)
        if deg is None:
            try: deg=float(hv)
            except: deg=None
        if deg is not None: camdir=card(deg)+' (cap EXIF/Commons)'
    recs.append(dict(src='commons',raw=p,slug=slug,location=ZONE.get(slug,slug),sub_location=sub,view_type=vt,camera_direction=camdir or 'non déterminé',viewpoint=vp or 'non géolocalisé',
        time_of_day=tod(x['date'],lum,text,slug),tide_state=tide(text,slug),notable_features='; '.join(feats(text,slug)),source_url=x['page'],image_url=x['url'],author=x['author'],license=x['license'],license_url=x['license_url'],
        date_taken=x['date'][:19],gps=f'{cam[0]:.6f},{cam[1]:.6f}' if cam else '',title=x['title'][5:],description=x['desc'][:300],commons_category=x['cat'],video_url='',video_timestamp='',orig_size=f"{x['w']}x{x['h']}",lum=round(lum)))
VID={'aerial_tellementdrone':('https://commons.wikimedia.org/wiki/File:Vue_a%C3%A9rienne_du_Mont_Saint_Michel.webm','Tellement Drone (exploitant ED8316)','CC BY 3.0','https://creativecommons.org/licenses/by/3.0/','Vue aérienne du Mont Saint Michel.webm'),
     'normandy_hd':('https://commons.wikimedia.org/wiki/File:Mont_Saint_Michel,_Normandy_France_(HD).webm','Kauko Helavuo (YouTube, republié sur Wikimedia Commons)','CC BY 3.0','https://creativecommons.org/licenses/by/3.0/','Mont Saint Michel, Normandy France (HD).webm')}
STEP={'aerial_tellementdrone':2,'normandy_hd':2}
for k,groups in picks.items():
    for key,ts in groups.items():
        slug,sub,vt=key.split('|')
        for t in ts:
            p=f'{W}/frames_all/{k}/f_{t//STEP[k]+1:05d}.jpg'
            if not os.path.exists(p): print('missing',p); continue
            im=autocrop(Image.open(p).convert('RGB')); q=f'{W}/frames_crop/{k}_{t:04d}.jpg'; os.makedirs(os.path.dirname(q),exist_ok=True); im.save(q,quality=92)
            lum=lum_of(q); u,a,l,lu,title=VID[k]
            recs.append(dict(src='video',raw=q,slug=slug,location=ZONE.get(slug,slug),sub_location=sub,view_type=vt,camera_direction='non déterminé',viewpoint='image de vidéo',
                time_of_day=tod('',lum,sub,slug),tide_state=tide(sub,slug),notable_features='; '.join(feats(sub,slug)),source_url=u,image_url='',author=a,license=l+' (vidéo source) - image extraite pour référence interne',license_url=lu,
                date_taken='',gps='',title=f'{title} @ {t//60:d}:{t%60:02d}',description='',commons_category='video frame',video_url=u,video_timestamp=f'{t//60:d}:{t%60:02d}',orig_size=f'{im.width}x{im.height}',lum=round(lum)))
# dedupe
for r in recs: r['_h']=imagehash.phash(Image.open(r['raw']))
recs.sort(key=lambda r:(r['src']!='commons',))
keep=[];drop=0
for r in recs:
    if any(r['_h']-k['_h']<=8 for k in keep if True): drop+=1; continue
    keep.append(r)
print('records',len(recs),'dupes dropped',drop,'kept',len(keep))
json.dump([{k:v for k,v in r.items() if k!='_h'} for r in keep],open(W+'/labeled_stage1.json','w'),ensure_ascii=False,indent=0)
from collections import Counter
for s,n in sorted(Counter(r['slug'] for r in keep).items(), key=lambda x:-x[1]): print(f'{n:4d} {s}')
