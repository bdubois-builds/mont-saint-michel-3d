# -*- coding: utf-8 -*-
# Prepare l'arbre a versionner (sans video YouTube) dans un worktree git
import json,os,sys,csv,shutil,hashlib
from PIL import Image
R='/workspace/msm-refs-par-zone'
W=sys.argv[1]; D=W+'/Traverse/References/par-zone'
MAXPX=int(sys.argv[2]) if len(sys.argv)>2 else 900; Q=int(sys.argv[3]) if len(sys.argv)>3 else 65
IT=json.load(open(R+'/tools/items.json'))
cache=R+'/_sources/thumbs_%d_%d'%(MAXPX,Q); os.makedirs(cache,exist_ok=True)
if os.path.exists(D): shutil.rmtree(D)
os.makedirs(D)
tot=0;n=0;gi={}
for i in IT:
    if i['cc']!='oui' or i['src_kind']=='video-youtube': continue
    src=R+'/'+i['libpath']
    h=hashlib.md5((i['source']+i['key']).encode()).hexdigest()
    c=cache+'/'+h+'.jpg'
    if not os.path.exists(c):
        im=Image.open(src);im.draft('RGB',(MAXPX*2,MAXPX*2));im=im.convert('RGB');im.thumbnail((MAXPX,MAXPX),Image.LANCZOS)
        im.save(c,'JPEG',quality=Q,optimize=True,progressive=True)
    dst=D+'/'+i['libpath'];os.makedirs(os.path.dirname(dst),exist_ok=True)
    if not os.path.exists(dst): shutil.copyfile(c,dst);tot+=os.path.getsize(dst);n+=1
    gi[i['libpath']]='Traverse/References/par-zone/'+i['libpath']
# docs
for root,ds,fs in os.walk(R):
    if root.startswith(R+'/_sources') or root.startswith(R+'/tools/__pycache__') : continue
    rel=os.path.relpath(root,R)
    if rel.startswith('_sources'): continue
    for f in fs:
        if rel=='.' and f not in ('INDEX.md','manifest.csv'): continue
        if f in ('README.md','manifest.csv','contact_sheet_cc.jpg','INDEX.md') or (f.endswith('.png') and '/lidar' in '/'+rel) or (rel.startswith('tools') and (f.endswith('.py') or f.endswith('.json') or f.endswith('.csv'))):
            if rel.startswith('tools') and f in ('items.json',): continue
            dst=D+'/'+rel+'/'+f if rel!='.' else D+'/'+f
            os.makedirs(os.path.dirname(dst),exist_ok=True);shutil.copyfile(R+'/'+rel+'/'+f if rel!='.' else R+'/'+f,dst)
# manifest global avec colonne git_image
rows=list(csv.reader(open(R+'/manifest.csv',encoding='utf8')))
h=rows[0]+['git_image'];out=[h]+[r+[gi.get(r[0],'')] for r in rows[1:]]
csv.writer(open(D+'/manifest.csv','w',newline='',encoding='utf8')).writerows(out)
# manifests par partie : on garde tels quels (libpath) ; ajouter note
print('thumbs',n,'bytes',tot)
