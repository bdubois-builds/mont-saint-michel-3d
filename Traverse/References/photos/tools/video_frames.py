
import os, sys, json, subprocess, glob
from PIL import Image, ImageFilter, ImageStat
import imagehash, numpy as np
ROOT='/workspace/msm-references/work'
V={'aerial_tellementdrone':'Vue_a%C3%A9rienne_du_Mont_Saint_Michel.webm','normandy_hd':'Mont_Saint_Michel%2C_Normandy_France_%28HD%29.webm','tides_bay':'Tides_in_the_Mont-Saint-Michel_Bay%2C_France_%2849983232718%29.webm'}
STEP={'aerial_tellementdrone':2,'normandy_hd':2,'tides_bay':1}
res={}
for k,f in V.items():
    d=f'{ROOT}/frames_all/{k}'; os.makedirs(d,exist_ok=True)
    if not glob.glob(d+'/*.jpg'):
        subprocess.run(['ffmpeg','-loglevel','error','-i',f'{ROOT}/videos/{f}','-vf',f'fps=1/{STEP[k]}','-q:v','2',d+'/f_%05d.jpg'],check=True)
    fs=sorted(glob.glob(d+'/*.jpg')); kept=[]; hs=[]
    for i,p in enumerate(fs):
        im=Image.open(p); g=np.asarray(im.convert('L').resize((480,270)),dtype=float)
        lap=np.abs(4*g[1:-1,1:-1]-g[:-2,1:-1]-g[2:,1:-1]-g[1:-1,:-2]-g[1:-1,2:]).var()
        mean=g.mean()
        if lap<60 or mean<12: continue
        h=imagehash.phash(im)
        if any(h-x<14 for x in hs[-40:]): continue
        hs.append(h); t=i*STEP[k]; kept.append((p,t,round(lap),round(mean)))
    res[k]=kept; print(k,len(fs),'->',len(kept))
json.dump(res,open(ROOT+'/frames_selected.json','w'))
