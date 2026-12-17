"""Contrôle des photogrammes Cycles, avant compression. Python 3.11+, NumPy, OpenCV, Pillow, OpenEXR et imageio-ffmpeg."""
from pathlib import Path
import os,sys,hashlib,time,json,subprocess
import cv2 as cv,numpy as np,OpenEXR,imageio_ffmpeg
from PIL import Image
cv.setNumThreads(2)
plan=int(sys.argv[1])
d=Path(os.getenv('DEST','final'))
e=Path(os.getenv('SORTIE','export'))
e.mkdir(exist_ok=True)
tag=f'{plan:02d}'
def lire(p):return json.loads((d/p).read_text())
def ecrire(p,data):(e/p).write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n')
f1=60*(plan-1)+1
f2=60*plan
for _ in range(720):
    try:
        temps=lire('temps.json')
        if temps[-1][0]==f2:break
    except (FileNotFoundError,IndexError,json.JSONDecodeError):pass
    time.sleep(3)
else:raise TimeoutError(d)
reg=lire('reglages.json')
assert reg['plage']==[f1,f2] and [x[0] for x in temps]==list(range(f1,f2+1))
for i,t,ev,champ,xyz in temps:
    q=reg['poses'][i-1]
    assert abs(ev-.2)<.0001 and abs(champ-q['champ'])<.001 and np.max(np.abs(np.subtract(xyz,q['oeil'])))<.0001
print('Caméras vérifiées',flush=True)
film=e/f'Plan-{tag}.mp4'
cmd=[imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-nostdin','-y','-framerate','24','-start_number',str(f1),'-i',str(d/'image_%04d.png'),'-frames:v','60','-an','-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','slow','-crf','16','-maxrate','10500k','-bufsize','12M','-threads','5','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(film)]
enc=subprocess.Popen(cmd)
centre=f1+29
Image.open(d/f'image_{centre:04d}.png').save(e/f'Vue-{tag}.jpg',quality=95,subsampling=0)
a=OpenEXR.File(str(d/f'matiere_{centre:04d}.exr')).channels()['RGB'].pixels.astype(np.float32)
a=np.clip(a,0,1)
albedo=np.uint8(np.round(255*np.where(a<.0031308,12.92*a,1.055*a**(1/2.4)-.055)))
Image.fromarray(albedo).save(e/f'Diffus-{tag}.jpg',quality=94,subsampling=0)
# Fenêtres de contrôle en coordonnées normalisées, un peu plus larges que les motifs.
zone=[(.22,.09,.705,.82),(.36,.15,.64,.72),(.417,.285,.54,.89),(.26,.62,.68,.845)][plan-1]
def photogramme(i):
    im=cv.imread(str(d/f'image_{i:04d}.png'))
    assert im.shape==(864,1536,3)
    y=cv.transform(im.astype(np.float32),np.float32([[.0722,.7152,.2126]]))
    return np.rint(y).astype(np.uint8),cv.GaussianBlur(y,(13,13),2.)
def echantillon(mat,points):
    return cv.remap(mat,points,None,cv.INTER_LINEAR).ravel()
def suivi(prev,actu):
    g,l=prev;g1,l1=actu
    h,w=g.shape
    masque=np.zeros_like(g)
    xa,ya,xb,yb=np.rint(np.array(zone)*[w,h,w,h]).astype(int)
    masque[ya:yb,xa:xb]=255
    p=cv.goodFeaturesToTrack(g,700,.003,7,mask=masque,blockSize=7)
    lk=dict(winSize=(23,23),maxLevel=3)
    q,ok,err=cv.calcOpticalFlowPyrLK(g,g1,p,None,**lk)
    r,ok2,_=cv.calcOpticalFlowPyrLK(g1,g,q,None,**lk)
    val=(ok&ok2).ravel().astype(bool)&(np.linalg.norm(p-r,axis=2).ravel()<.5)
    val&=(q[:,0,0]>10)&(q[:,0,0]<w-10)&(q[:,0,1]>10)&(q[:,0,1]<h-10)
    delta=echantillon(l1,q[val])-echantillon(l,p[val])
    assert len(delta)>5
    return [len(p),len(delta),*[round(float(v),3) for v in [np.median(delta),np.median(abs(delta)),np.percentile(abs(delta),95),max(abs(delta))]]]
pairs=[]
ref=photogramme(f1)
for i in range(f1+1,f2+1):
    act=photogramme(i)
    pairs.append([i,*suivi(ref,act)])
    ref=act
assert enc.wait()==0
if plan==1:
    import shutil
    shutil.copy2(d/'Travellings.blend',e/'Travellings.blend')
    ecrire('poses.json',reg['poses'])
reg.pop('poses')
ecrire(f'Plan-{tag}.json',dict(reglages=reg,reprises=lire('reprises.json'),chronos=temps,zone=zone,colonnes=['image','detectes','suivis','mediane_signee','mediane_absolue','p95_absolu','max_absolu'],paires=pairs))
def empreinte(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
fichiers=[film,e/f'Plan-{tag}.json',e/f'Diffus-{tag}.jpg',e/f'Vue-{tag}.jpg']
if plan==1:fichiers+=[e/'Travellings.blend',e/'poses.json']
manifest=''.join(f'{empreinte(p)} {p.stat().st_size} {p.name}\n'for p in fichiers)
print(manifest,flush=True)
(e/'liste.txt').write_text(manifest)

