
import json, os, sys, time, io, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
ROOT='/workspace/msm-references'
UA={'User-Agent':'MSM-reference-collector/1.0 (Baptiste Dubois personal 3D reconstruction; bap@mail.grokbot.com)'}
C=json.load(open(ROOT+'/work/commons_candidates.json'))
os.makedirs(ROOT+'/work/raw',exist_ok=True)
def fetch(i):
    x=C[i]; out=f"{ROOT}/work/raw/wmc_{i:04d}.jpg"
    if os.path.exists(out): return i,'skip'
    u=x['thumb'] or x['url']
    for k in range(5):
        try:
            b=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=120).read()
            im=Image.open(io.BytesIO(b)); im=im.convert('RGB')
            if max(im.size)>2560: im.thumbnail((2560,2560),Image.LANCZOS)
            im.save(out,'JPEG',quality=90); return i,'ok'
        except Exception as e:
            err=str(e); time.sleep(5*(k+1))
    return i,'ERR '+err
with ThreadPoolExecutor(3) as ex:
    for i,s in ex.map(fetch, range(len(C))):
        if s!='skip': print(i,s,flush=True)
print('DONE')
