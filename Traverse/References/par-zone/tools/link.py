# -*- coding: utf-8 -*-
# Etape 1 : cree l'arborescence et les liens physiques (hardlinks) ; ecrit tools/items.json
import csv,os,json,math,re,sys,shutil
sys.path.insert(0,'/workspace/msm-refs-par-zone/tools')
from registry import P
from PIL import Image
R='/workspace/msm-refs-par-zone'; REF='/workspace/msm-references'
man={r['filename']:r for r in csv.DictReader(open(REF+'/manifest.csv'))}
fr={r['zone']+'/'+r['file']:r for r in csv.DictReader(open('/workspace/msm-video-refs/frames.csv'))}
pidx={ 'panoramax_%s_%s.jpg'%(e['id'],e['photo'][:8]):e for e in json.load(open(R+'/_sources/pano_index.json'))}
pv={v['photo']:v for v in json.load(open(R+'/_sources/pano_vues.json'))}
asg=list(csv.DictReader(open(R+'/tools/assignments.csv')))
SECT=['N','NE','E','SE','S','SO','O','NO']
def sector(x,y):
    d=math.hypot(x,y)
    if d<60 or d>6000: return '',round(d)
    b=(math.degrees(math.atan2(x,y)))%360
    return SECT[int(((b+22.5)%360)//45)],round(d)
def fl(s):
    try:return float(s)
    except:return None
items=[]
for a in asg:
    src=a['source'];key=a['key']
    it=dict(a)
    if src=='commons':
        m=man[key]; it['origin']=REF+'/'+key; name=os.path.basename(key); folder='commons'
        x,y=fl(m['blender_x']),fl(m['blender_y'])
        sec,dist=sector(x,y) if x is not None and y is not None else ('','')
        it.update(title=m['title'],author=m['author'],license=m['license'],license_url=m['license_url'],page_url=m['source_url'],image_url=m['image_url'],
                  video_url=m['video_url'],timestamp=m['video_timestamp'],date=m['date_taken'],gps=m['gps'],bx=m['blender_x'],by=m['blender_y'],
                  sector=sec,dist=dist,heading=m['camera_direction'] if m['camera_direction']!='non déterminé' else '',view_type=m['view_type'],orig_size=m['orig_size'],sub=m['sub_location'],cc='oui',
                  src_kind='commons-video' if m['video_url'] else 'commons')
    elif src=='panoramax':
        e=pidx[key]; v=pv.get(e['photo'],{}); it['origin']=R+'/_sources/panoramax/'+key; name=key; folder='panoramax'
        sec,dist=sector(v['x'],v['y']) if v else ('','')
        it.update(title='Panoramax %s (%s)'%(e['id'],e['zone']),author=e['credit'],license=e['licence'],license_url=e['licence_url'],page_url=e['url'],image_url=e['url'],video_url='',timestamp='',
                  date=e['date'],gps='',bx=v.get('x',''),by=v.get('y',''),sector=sec,dist=dist,heading=('az %s deg'%v['az']) if v else '',view_type='street-level',orig_size='',sub=e['zone'],cc='oui',src_kind='panoramax')
    else:
        f=fr[key]; it['origin']='/workspace/msm-video-refs/'+key; name=os.path.basename(key); folder='video'
        t=float(f['t_sec'])
        it.update(title=f['video_title'],author='(voir titre de la video)',license='YouTube - droits reserves ; reference uniquement',license_url='',page_url=f['video_url'],image_url='',
                  video_url=f['video_url']+'&t=%ds'%int(t),timestamp=f['timestamp'],date='',gps='',bx='',by='',sector='',dist='',heading='',view_type='video',orig_size=f['size'],sub=f['note'],cc='non',src_kind='video-youtube',sharp=f['sharpness_lapvar'])
    sub=''
    if a['part'] in('site/vues-lointaines-baie','site/vues-aeriennes') and folder!='video':
        sub=('depuis-'+it['sector']) if it['sector'] else 'secteur-inconnu'
    rel=os.path.join(a['part'],folder,sub,name) if sub else os.path.join(a['part'],folder,name)
    it['libpath']=rel
    items.append(it)
for p in P: os.makedirs(os.path.join(R,p),exist_ok=True)
n=0
for it in items:
    dst=os.path.join(R,it['libpath']); os.makedirs(os.path.dirname(dst),exist_ok=True)
    if os.path.exists(dst): os.remove(dst)
    try: os.link(it['origin'],dst)
    except OSError: shutil.copy2(it['origin'],dst)
    try:
        with Image.open(dst) as im: it['w'],it['h']=im.size
    except Exception as e: it['w']=it['h']=0
    n+=1
json.dump(items,open(R+'/tools/items.json','w'),ensure_ascii=False)
print(n,'liens')
