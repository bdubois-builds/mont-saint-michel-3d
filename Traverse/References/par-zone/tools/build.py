# -*- coding: utf-8 -*-
# Genere README par partie, planches-contact, manifests, INDEX.md.  Usage: python3 build.py
import json,csv,os,sys,math,collections,re,glob,shutil
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,os.path.dirname(__file__))
from registry import P
from extras import BENCH,RUEB,RUE,LIDAR,LIDAR_GEN
R='/workspace/msm-refs-par-zone'
IT=json.load(open(R+'/tools/items.json'))
SECT8=['N','NE','E','SE','S','SO','O','NO']
SHOW='--sheets' in sys.argv or '--all' in sys.argv
def mp(i):
    s=i.get('orig_size') or ''
    m=re.match(r'(\d+)x(\d+)',s)
    if m: return int(m.group(1))*int(m.group(2))/1e6
    return (i.get('w',0)*i.get('h',0))/1e6
CW={'visuel':1.5,'tag':1.0,'titre':0.8,'plage-video':0.3}
def score(i):
    s=2.0 if i['role']=='primaire' else 0
    s+=CW.get(i['conf'],0.5)+min(mp(i),12)/12
    if i.get('heading'): s+=0.4
    if i.get('gps') or i.get('bx')!='' : s+=0.2
    if 'confirmer' in i['flag'] or 'identifier' in i['flag'] or '?' in i['flag']: s-=1.0
    if i.get('sharp'):
        try: s+=min(float(i['sharp']),3000)/3000*0.5
        except: pass
    if i['src_kind']=='commons-video': s-=0.3
    return s
def uncertain(i): return any(k in i['flag'] for k in ('confirmer','identifier','?'))
def why(i):
    b=[]
    if i['src_kind'] in('commons','commons-video'): b.append('Commons '+i['license'])
    elif i['src_kind']=='panoramax': b.append('Panoramax '+i['license'])
    else: b.append('vidéo YouTube (non redistribuable)')
    m=mp(i)
    if m: b.append('%.1f Mpx'%m)
    b.append({'tag':'étiquette source','visuel':'identifié à l\'œil','titre':'titre/description','plage-video':'plage temporelle'}.get(i['conf'],i['conf']))
    if i['role']=='secondaire': b.append('vue secondaire')
    if i.get('heading'): b.append('cap '+str(i['heading']))
    elif i.get('sector'): b.append('prise depuis le secteur '+i['sector']+(' à %s m'%i['dist'] if i.get('dist')!='' else ''))
    return ', '.join(b)
def fname(i): return os.path.basename(i['libpath'])
def rel(i,part): return os.path.relpath(R+'/'+i['libpath'],R+'/'+part)
by=collections.defaultdict(list)
for i in IT: by[i['part']].append(i)
def isCC(i): return i['cc']=='oui'
def font(sz=13):
    for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf','/usr/share/fonts/dejavu/DejaVuSans.ttf'):
        if os.path.exists(f): return ImageFont.truetype(f,sz)
    return ImageFont.load_default()
def sheet(items,out,cols=6,tw=240,th=170,maxn=48):
    items=items[:maxn]
    if not items: return False
    rows=math.ceil(len(items)/cols);W=cols*tw;H=rows*(th+18)
    S=Image.new('RGB',(W,H),(30,30,30));d=ImageDraw.Draw(S);f=font(12)
    for k,i in enumerate(items):
        x=(k%cols)*tw;y=(k//cols)*(th+18)
        try:
            im=Image.open(R+'/'+i['libpath']);im.draft('RGB',(tw*2,th*2));im=im.convert('RGB');im.thumbnail((tw-4,th-2))
            S.paste(im,(x+2,y+16+(th-2-im.size[1])//2))
        except Exception as e: d.text((x+4,y+40),'?',fill=(255,0,0))
        lab='%d %s'%(k+1,fname(i)[:30]);d.text((x+3,y+2),lab,fill=(255,255,255),font=f)
    S.save(out,quality=78);return True
def yesno(n): return n
# --- manifests
metrics={}
def cnt(items):
    c=collections.Counter(i['src_kind'] for i in items)
    return c['commons']+c['commons-video'],c['panoramax'],c['video-youtube']
def verdict(part,items):
    cc=[i for i in items if isCC(i)]
    ok=[i for i in cc if not uncertain(i)]
    pok=[i for i in ok if i['role']=='primaire']
    unc=(len(cc)-len(ok))/len(cc) if cc else 0
    if part.startswith('documents'): return 'n/a',len(pok),'documents, pas des photos'
    if len(pok)>=8 and unc<=0.5: v='bon'
    elif len(pok)>=2 or len(ok)>=8: v='partiel'
    else: v='aucun'
    note=''
    if part=='remparts/tour-denis': v='aucun';note='tour détruite en 1732, fondations enfouies'
    elif v=='aucun': note='vidéo seulement' if any(i['src_kind']=='video-youtube' for i in items) and not ok else 'indices à confirmer seulement'
    elif v=='partiel':
        if len(pok)<2: note='surtout vues secondaires'
        elif unc>0.5: note='%d%% des photos CC à confirmer'%round(unc*100)
        elif len(cc)<=len(items)//4: note='surtout vidéo'
    return v,len(pok),note
rows_all=[];summary=[]
for part,meta in P.items():
    items=sorted(by.get(part,[]),key=lambda i:-score(i))
    d=R+'/'+part
    os.makedirs(d,exist_ok=True)
    cc=[i for i in items if isCC(i)];vid=[i for i in items if not isCC(i)]
    nc,np_,nv=cnt(items)
    v,nok,note=verdict(part,items)
    # best 5
    pick=[];used=set()
    for i in cc+vid:
        if len(pick)>=5: break
        if i['source']=='video-youtube' and sum(1 for p in pick if p['source']=='video-youtube')>=2: continue
        if uncertain(i) and len(pick)>=3 and any(not uncertain(j) for j in cc[:10]): continue
        pick.append(i)
    # directions
    sec=collections.Counter(i['sector'] for i in cc if i.get('sector'))
    hdg=sum(1 for i in cc if i.get('heading'))
    sub=collections.Counter(i['sub'] for i in items if i.get('sub'))
    ext=not part.startswith('abbaye/interieur') and not part.startswith('documents')
    L=[]
    L.append('# %s\n'%meta['titre'])
    L.append('Chemin : "'+part+'"  ·  verdict de couverture : **'+v+'**'+(' ('+note+')' if note else '')+('  ·  *lacune connue du modèle*' if meta['gap'] else '')+'\n')
    L.append(meta['desc']+'\n')
    L.append('## Contenu\n')
    L.append('| source | fichiers | licence |\n|---|---|---|')
    L.append('| Wikimedia Commons (photos) | %d | CC (voir manifest.csv) |'%sum(1 for i in items if i['src_kind']=='commons'))
    L.append('| Commons : images extraites de vidéos CC | %d | CC BY 3.0 (vidéo source) |'%sum(1 for i in items if i['src_kind']=='commons-video'))
    L.append('| Panoramax (rue, 14/07/2024, thosam/msm50170/amcrepin) | %d | CC BY-SA 4.0 |'%np_)
    L.append('| Images extraites de vidéos YouTube | %d | © auteurs, **ne pas redistribuer** |'%nv)
    L.append('\nPhotos primaires sûres (CC, non marquées à confirmer) : **%d**. À confirmer : %d.\n'%(nok,sum(1 for i in items if uncertain(i))))
    L.append('Dossiers : "commons/", "panoramax/", "video/" (liens en dur vers la bibliothèque ; un fichier peut apparaître dans plusieurs parties). Toutes les métadonnées de chaque fichier sont dans "manifest.csv".\n')
    L.append('## Les 5 meilleures références\n')
    if pick:
        L.append('| # | fichier | pourquoi |\n|---|---|---|')
        for k,i in enumerate(pick,1):
            f=rel(i,part) if isCC(i) else rel(i,part)+' (local seulement)'
            extra='' if isCC(i) else ' — '+i['video_url']+' à '+i['timestamp']
            L.append('| %d | %s | %s%s |'%(k,f,why(i),extra))
    else: L.append('Aucune référence pour cette partie.')
    L.append('\n## Directions de vue\n')
    if ext and cc:
        L.append('Secteur de prise de vue (position du photographe vue du Mont, CC seulement) : '+', '.join('%s %d'%(s,sec.get(s,0)) for s in SECT8)+'. ')
        miss=[s for s in SECT8 if sec.get(s,0)==0]
        L.append('Secteurs sans photo : '+(', '.join(miss) if miss else 'aucun')+'. Cap connu : %d photos sur %d.'%(hdg,len(cc))+(' (secteur uniquement valable quand le photographe est à plus de 60 m de la croisée.)' if part.startswith('abbaye/exterieur') else '')+'\n')
    elif not ext: L.append('Intérieur : pas de cap. Sous-sujets étiquetés : '+(', '.join('%s (%d)'%(k,n) for k,n in sub.most_common(8)) or '—')+'\n')
    else: L.append('Aucune photo CC.\n')
    if ext and sub: L.append('Étiquettes de lieu les plus fréquentes : '+', '.join('%s (%d)'%(k,n) for k,n in sub.most_common(6))+'.\n')
    L.append('## Problèmes connus du modèle\n')
    L.append((meta['pb'] or 'Rien de précis noté pour cette partie.')+'\n')
    ex=[]
    for f in BENCH.get(part,[]): ex.append('- dépôt : "'+f+'" (comparaison modèle / photo existante)')
    for z,f in RUEB.get(part,[]): ex.append('- branche rue-fidelite-photos : "Traverse/Construction/Rue/zones/%s/RAPPORT.md" et "Traverse/Controle/Rue/%s"'%(z,f))
    if ex: L.append('Références déjà dans le dépôt :\n'+'\n'.join(ex)+'\n')
    flagged=[i for i in items if uncertain(i)]
    if flagged:
        L.append('## À confirmer (%d)\n'%len(flagged))
        L.append('| fichier | note |\n|---|---|')
        for i in flagged[:25]: L.append('| %s | %s |'%(fname(i),i['flag']))
        if len(flagged)>25: L.append('| … | %d autres dans manifest.csv |'%(len(flagged)-25))
        L.append('')
    lv=LIDAR.get(part)
    figs=sorted(glob.glob(d+'/lidar/*.png'))
    if lv or figs:
        L.append('## LiDAR\n')
        if lv: L.append('**'+lv[0]+'**\n\n'+lv[1]+'\n')
        for fg in figs: L.append('![LiDAR]('+os.path.relpath(fg,d)+')\n')
        L.append('Données : '+LIDAR_GEN+'\n')
    if SHOW:
        a=sheet(cc,d+'/contact_sheet_cc.jpg')
        b=sheet(vid,d+'/contact_sheet_video.jpg',maxn=30)
    else:
        a=os.path.exists(d+'/contact_sheet_cc.jpg');b=os.path.exists(d+'/contact_sheet_video.jpg')
    L.append('## Planches-contact\n')
    if a: L.append('![CC](contact_sheet_cc.jpg)\n\nPhotos CC (%d premières sur %d, par score). Numéros = ordre de la planche.\n'%(min(48,len(cc)),len(cc)))
    if b: L.append('Planche vidéo locale (non versionnée) : "contact_sheet_video.jpg".\n')
    if not a and not b: L.append('Aucune image.\n')
    open(d+'/README.md','w',encoding='utf8').write('\n'.join(L))
    # manifest part
    cols=['libpath','part','src_kind','role','conf','flag','title','author','license','license_url','page_url','image_url','video_url','timestamp','date','gps','bx','by','sector','dist','heading','orig_size','sub','view_type']
    with open(d+'/manifest.csv','w',newline='',encoding='utf8') as fh:
        w=csv.writer(fh);w.writerow(cols)
        for i in items:
            w.writerow([i.get(c,'') for c in cols])
    for i in items: rows_all.append([i.get(c,'') for c in cols])
    summary.append(dict(part=part,titre=meta['titre'],gap=meta['gap'],commons=nc,panoramax=np_,video=nv,ok=nok,flag=len(flagged),verdict=v,note=note,lid=(lv[0] if lv else ''),n=len(items)))
json.dump(summary,open(R+'/tools/summary.json','w'),ensure_ascii=False,indent=1)
with open(R+'/manifest.csv','w',newline='',encoding='utf8') as fh:
    w=csv.writer(fh);w.writerow(['libpath','part','src_kind','role','conf','flag','title','author','license','license_url','page_url','image_url','video_url','timestamp','date','gps','bx','by','sector','dist','heading','orig_size','sub','view_type']);w.writerows(rows_all)
print('parts',len(summary),'rows',len(rows_all))
