"""Sorties de validation. Mesure le verre et la stabilité des quatre prises sur les PNG natifs avant encodage."""
import cv2 as cv,numpy as np,imageio_ffmpeg as h264
import sys,os,time,json,subprocess,hashlib,shutil,concurrent.futures
from pathlib import Path
from PIL import Image
from prises import cadre,proj
cv.setNumThreads(2)
d=Path('film')
e=Path('sortie')
e.mkdir(exist_ok=True)
idx=int(sys.argv[1])
first=(idx-1)*60+1
last=idx*60
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,a):
    (e/p).write_text(json.dumps(a,ensure_ascii=False,separators=(',',':'))+'\n')
def lire(f):return json.loads((d/f).read_text())
def pret(f):return (d/f'image_{f:04d}.png').is_file()and lire('temps.json')[-1][0]>=f
def attendre(f):
    for i in range(960):
        try:
            if pret(f):return
        except (FileNotFoundError,IndexError,json.JSONDecodeError):pass
        time.sleep(3)
    raise TimeoutError(f)
def liste(nom,files):
    for p in files:assert p.is_file()and p.stat().st_size>0,p
    texte=''.join(f'{sha(p)} {p.stat().st_size} {p.name}\n'for p in files)
    print(nom,texte,flush=True)
    (e/'liste.tmp').write_text(texte)
    (e/'liste.tmp').replace(e/(nom+'.txt'))
def photo(etat):
    f=Path("lecture")
    paths=[]
    for p in [f/(etat+'.json'),*[f/(etat+'-'+k+'.jpg')for k in ['Mont','Pierre','Ciel']]]:
        if p.suffix=='.jpg':
            with Image.open(p)as im:
                assert im.size==(2160,3840)
                im.verify()
        paths.append(e/p.name)
        shutil.copy2(p,e/p.name)
    if etat=='apres':
        paths.append(e/'E03.blend')
        shutil.copy2('apres/E03.blend',paths[-1])
    liste('elevation',paths)
def encoder(debut,moitie):
    attendre(debut+29)
    chemin=e/f'Plan-{idx:02d}{moitie}.mp4'
    # Aucune mise à l'échelle spatiale. Conversion RVB plein vers BT.709 limité.
    subprocess.run([h264.get_ffmpeg_exe(),'-v','error','-nostdin','-y','-threads','4','-framerate','24','-start_number',str(debut),'-i',str(d/'image_%04d.png'),'-frames:v','30','-an','-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','slow','-crf','16','-maxrate','34000k','-bufsize','25000k','-threads','6','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(chemin)],check=True)
    return chemin
def lire_image(i):
    im=cv.imread(str(d/f'image_{i:04d}.png'))
    assert im.shape==(2160,3840,3),im.shape
    vitre=None
    if idx==3:
        x,y,z=proj(cadre(i),(14.474,-4.933,100.039),1536,864)
        dep=np.interp(x,[667,690,723,770,829,873],[41,42,45,60,75,80])
        u,v=round((x-dep+.5)*2.5-.5),round((y+.5)*2.5-.5)
        sy=cv.transform(im[v-65:v+175,u-25:u+25].astype('f'),np.float32([[.0722,.7152,.2126]]))
        assert sy.shape==(240,50)
        vitre=[i,u,v,round(float(sy.mean()),5),round(float(sy.std()),5)]
    xa,ya,xb,yb=np.rint(np.array(zone)*[3840,2160,3840,2160]).astype(int)
    y=cv.transform(im[ya:yb,xa:xb].astype('f'),np.float32([[.0722,.7152,.2126]]))
    return np.rint(y).astype('uint8'),cv.GaussianBlur(y,(13,13),2.),vitre
def mesure(prev,act):
    a,y,_=prev;b,z,_=act
    h,w=a.shape
    p=cv.goodFeaturesToTrack(a,1250,.003,10,blockSize=7)
    opt=dict(winSize=(27,27),maxLevel=4)
    q,o,_=cv.calcOpticalFlowPyrLK(a,b,p,None,**opt)
    r,v,_=cv.calcOpticalFlowPyrLK(b,a,q,None,**opt)
    ok=(o&v).ravel().astype(bool)&(np.linalg.norm(r-p,axis=2).ravel()<.5)
    for s in (p,q):
        ok&=(s[:,0,0]>10)&(s[:,0,0]<w-10)&(s[:,0,1]>10)&(s[:,0,1]<h-10)
    diff=cv.remap(z,q[ok],None,cv.INTER_LINEAR)-cv.remap(y,p[ok],None,cv.INTER_LINEAR)
    assert len(diff)>12
    return [len(p),int(ok.sum()),*[round(float(k),4) for k in [np.median(diff),np.median(abs(diff)),np.percentile(abs(diff),95)]]]
zone=[(.22,.09,.705,.82),(.36,.15,.64,.72),(.417,.285,.54,.89),(.26,.62,.68,.845)][idx-1]
if idx in (3,4):
    try:photo('avant' if idx==3 else 'apres')
    except Exception as ex:print('ERREUR PHOTO',repr(ex))
attendre(first)
conf=lire('reglages.json')
assert conf['plage']==[first,last] and conf['resolution']==[3840,2160]and conf['echantillons']==24 and conf['arbre']and conf['absentes']==[]
poses=conf.pop('poses')
paires=[];verre=[]
prev=None
for i in range(first,last+1):
    attendre(i)
    cur=lire_image(i)
    if cur[-1]is not None:verre.append(cur[-1])
    if prev is not None:paires.append([i,*mesure(prev,cur)])
    prev=cur
    if i==first+29:
        img=e/f'Vue-{idx:02d}.jpg'
        Image.open(d/f'image_{i:04d}.png').save(img,quality=94,subsampling=0)
        film=encoder(first,'a')
        liste('mi',[img,film])
temps=lire('temps.json')
assert [k[0]for k in temps]==list(range(first,last+1))
for num,dur,ev,champ,xyz in temps:
    pose=poses[num-1]
    assert abs(ev-.2)<.0001 and abs(champ-pose['champ'])<.001 and np.max(abs(np.subtract(xyz,pose['oeil'])))<.0001
stats=e/f'Plan-{idx:02d}.json'
save(stats.name,dict(reglages=conf,chronos=temps,reprises=lire('reprises.json'),zone=zone,colonnes=['image','points','suivis','mediane_signee','mediane_absolue','p95_absolu'],paires=paires,vitre=verre))
fichiers=[stats]
if idx==1:
    save('poses.json',poses)
    shutil.copy2(d/'Travellings.blend',e/'Travellings.blend')
    fichiers.extend([e/'poses.json',e/'Travellings.blend'])
fichiers.append(encoder(first+30,'b'))
liste('fin',fichiers)
