import os,shutil,sys,json
R='/workspace/msm-refs-par-zone'; W=sys.argv[1]+'/Traverse/References/par-zone'
def cp(a,b):
    os.makedirs(os.path.dirname(b),exist_ok=True)
    if os.path.exists(b): os.remove(b)
    try: os.link(a,b)
    except OSError: shutil.copy2(a,b)
for f in ['INDEX.md','manifest.csv','LICENCES.md']: cp(R+'/'+f,W+'/'+f)
for f in os.listdir(R+'/tools'):
    if f.endswith(('.py','.json','.csv')): cp(R+'/tools/'+f,W+'/tools/'+f)
for root,ds,fs in os.walk(R):
    rel=os.path.relpath(root,R)
    if rel.startswith(('_','tools','.')): ds[:]=[]; continue
    parts=rel.split(os.sep)
    for f in fs:
        if f in('README.md','manifest_partie.csv') and parts[-1] not in('plans','sources-complementaires') and rel!='.': cp(root+'/'+f,W+'/'+rel+'/'+f)
        if parts[-1] in('plans','sources-complementaires') and f.lower().endswith(('.jpg','.jpeg','.png','.csv','.md','.json','.txt',  '.jgw','.prj')): cp(root+'/'+f,W+'/'+rel+'/'+f)
        if rel=='documents' and f.endswith('.md'): cp(root+'/'+f,W+'/'+rel+'/'+f)
print('ok')
