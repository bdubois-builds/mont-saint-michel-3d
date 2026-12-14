import json,urllib.request,os,io,time
from PIL import Image
idx=json.load(open('/tmp/pano_index.json'))
out='/workspace/msm-refs-par-zone/_sources/panoramax'
os.makedirs(out,exist_ok=True)
ok=0
for e in idx:
    fn='%s/panoramax_%s_%s.jpg'%(out,e['id'],e['photo'][:8])
    if os.path.exists(fn): ok+=1;continue
    try:
        req=urllib.request.Request(e['url'],headers={'User-Agent':'msm-refs/1.0 (research; bdubois-builds)'})
        b=urllib.request.urlopen(req,timeout=60).read()
        im=Image.open(io.BytesIO(b)).convert('RGB');im.thumbnail((1920,1920));im.save(fn,quality=88);ok+=1
    except Exception as ex:
        print('ERR',e['id'],e['url'],ex)
    time.sleep(0.3)
print('done',ok,len(idx))
