import json,os,shutil,sys
sys.path.insert(0,'/workspace/msm-refs-par-zone/tools')
from registry import P
R='/workspace/msm-refs-par-zone';W=sys.argv[1]+'/Traverse/References/par-zone'
items=json.load(open(R+'/tools/items.json'))
# incremental : on garde les vignettes deja poussees (evite de dupliquer l'historique git)
os.makedirs(W,exist_ok=True)
def cp(a,b):
    os.makedirs(os.path.dirname(b),exist_ok=True)
    if os.path.exists(b): os.remove(b)
    try: os.link(a,b)
    except OSError: shutil.copy2(a,b)
for f in ['INDEX.md','manifest.csv','LICENCES.md']: cp(R+'/'+f,W+'/'+f)
for f in ['registry.py','classify.py','link.py','build_docs.py','build_index.py','gitthumbs.py','dl_panoramax.py','stage_git.py','assignments.csv','summary.json','lidar_notes.json']: cp(R+'/tools/'+f,W+'/tools/'+f)
for f in os.listdir(R+'/tools/lidar'): cp(R+'/tools/lidar/'+f,W+'/tools/lidar/'+f)
for p in P:
    for f in ['README.md','manifest_partie.csv','contact_sheet_cc.jpg']:
        if os.path.exists(R+'/'+p+'/'+f): cp(R+'/'+p+'/'+f,W+'/'+p+'/'+f)
    ld=R+'/'+p+'/lidar'
    if os.path.isdir(ld):
        for f in os.listdir(ld): cp(ld+'/'+f,W+'/'+p+'/lidar/'+f)
n=0;new=0;want=set()
for it in items:
    if it['src_kind'] in('commons','panoramax'):
        dst=W+'/'+it['libpath'];want.add(os.path.normpath(dst))
        if not os.path.exists(dst):
            os.makedirs(os.path.dirname(dst),exist_ok=True);shutil.copy2(R+'/_gitthumbs/'+os.path.basename(it['libpath']),dst);new+=1
        n+=1
rm=0
for root,ds,fs in os.walk(W):
    if ('/commons' in root or '/panoramax' in root) and '/lidar' not in root:
        for f in fs:
            p=os.path.normpath(os.path.join(root,f))
            if p not in want: os.remove(p);rm+=1
print('images voulues',n,'ajoutees',new,'supprimees',rm)
