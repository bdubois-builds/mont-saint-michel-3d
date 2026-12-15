"""Finition à partir des prises 16 bits de Cycles. Aucun recadrage, aucun fondu."""
import os,time,concurrent.futures as cf,subprocess as sp,hashlib,shutil
from pathlib import Path
import cv2 as cv
import numpy as np
cv.setNumThreads(1)
W,H=2560,1072
X,Y=np.meshgrid(np.linspace(-1,1,W,dtype='f'),np.linspace(-1,1,H,dtype='f'))
bord=1.-.104*(X*X*.65+Y*Y*.5)**1.6
def etalon(im,i):
    # AgX en sortie de Blender. Les valeurs sont décodées en flottant avant
    # d'ajuster le point noir, le contraste des demi-teintes et l'éclat du jour.
    im=im.astype('f')*(1./65535.)
    g=cv.transform(im,np.float32([[.0722,.7152,.2126]]))
    haut=np.maximum(g-.66,0.)
    demi=g*(1.-g)
    contour=np.clip(g-cv.GaussianBlur(g,(0,0),1.12),-.066,.066)
    lum=g+(.31*(g-.48)-.061)*demi+.26*contour
    cor=lum-.952*g
    ret=cv.addWeighted(im,.952,cv.cvtColor(cor,cv.COLOR_GRAY2BGR),1.,0)
    ret[:,:,0]+=.018*(1.-g)**3-.013*g*g
    ret[:,:,1]+=.008*(1.-g)**2-.001*g*g
    ret[:,:,2]+=.007*g*g-.004*demi
    pic=cv.resize(haut,(320,134),interpolation=cv.INTER_AREA)
    glow=.116*cv.GaussianBlur(pic,(0,0),2.2)+.106*cv.GaussianBlur(pic,(0,0),9.)
    ret+=cv.resize(glow,(W,H),interpolation=cv.INTER_LINEAR)[:,:,None]*np.float32([.83,.93,1.])
    ret*=bord[:,:,None]
    # Corrections fixes par objectif, identiques sur toutes les images du plan.
    # Ne rien compenser d'après une moyenne mobile qui ferait varier la lumière.
    if i>=145:
        t=np.clip(ret,0.,1.)
        if i<=240:
            ret-=.137*t*(1.-t)
        else:
            ret+=.478*t*(1.-t)**2
    return (np.clip(ret,0.,1.)*65535+.5).astype(np.uint16)
def lire(i):
    png=Path(f'R{i:04d}.png')
    ok=png.with_suffix('.ok')
    for n in range(1500):
        if ok.is_file() and ok.stat().st_size and png.stat().st_size==int(ok.read_text()):break
        time.sleep(1)
    else:raise TimeoutError(i)
    im=cv.imread(str(png),cv.IMREAD_UNCHANGED)
    assert im is not None and im.dtype==np.uint16 and im.shape==(H,W,3),i
    return etalon(im,i)
def film():
    outil=shutil.which('ffmpeg')
    if not outil:
        import imageio_ffmpeg
        outil=imageio_ffmpeg.get_ffmpeg_exe()
    cmd=[outil,'-nostdin','-hide_banner','-v','error','-y','-f','rawvideo','-pix_fmt','bgr48le','-s','2560x1072','-framerate','24','-i','pipe:0','-an',
          '-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p10le',
          '-c:v','libx265','-preset','medium','-crf','13','-maxrate','28M','-bufsize','30M','-force_key_frames','6,10','-tag:v','hvc1',
          '-x265-params','log-level=error:pools=13:frame-threads=4:bframes=4:keyint=48:open-gop=0:repeat-headers=1:aq-mode=3:aq-strength=0.76:deblock=-1,-1',
          '-color_range','tv','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-movflags','+faststart',
          '-metadata','title=Mont-Saint-Michel | La salle de la Roue','-metadata','artist=Projet Mont-Saint-Michel 3D, bdubois-builds',
          '-metadata','comment=La Traversée. Trois plans du Saut-Gaultier. Reconstitution Blender, CC BY 4.0.',
          '-metadata','copyright=CC BY 4.0 dans la limite des droits détenus.','Roue-Master-10bits.mp4']
    t0=time.monotonic();p=sp.Popen(cmd,stdin=sp.PIPE)
    prev=None;en_cours={}
    with cf.ThreadPoolExecutor(4) as pool,Path('mesures.csv').open('w') as mesures:
        print('image,moyenne,ecart_type,hautes_lumieres,noirs,delta',file=mesures)
        for i in range(1,361):
            for j in range(i,min(i+8,361)):
                if j not in en_cours:en_cours[j]=pool.submit(lire,j)
            im=en_cours.pop(i).result()
            if i in (1,42,83,125,144,145,161,178,192,211,239,240,241,264,282,302,331,360):
                cv.imwrite(f'L{i}.jpg',(im//257).astype('uint8'),[cv.IMWRITE_JPEG_QUALITY,96])
            small=cv.resize(im,(480,201),interpolation=cv.INTER_AREA)
            luma=cv.transform(small.astype('f')*(1./257.),np.float32([[.0722,.7152,.2126]]))
            delta=0 if prev is None else cv.absdiff(luma,prev).mean()
            print('%d,%.4f,%.4f,%.6f,%.6f,%.5f'%(i,luma.mean(),luma.std(),(luma>250).mean(),(luma<5).mean(),delta),file=mesures,flush=True)
            prev=luma
            p.stdin.write(memoryview(im).cast('B'))
            if i%12==0 or i==1:print('IMAGE',i,int(time.monotonic()-t0),'secondes',flush=True)
    p.stdin.close();assert p.wait()==0
    assert Path('Roue-Master-10bits.mp4').stat().st_size>5000000
    print('FIN DU MONTAGE',flush=True)
def parts():
    data=Path('Roue-Master-10bits.mp4').read_bytes()
    lines=[hashlib.sha256(data).hexdigest()+' '+str(len(data))]
    step=4*1024**2
    for i in range(0,len(data),step):
        dst=Path(f'part{i//step}')
        buf=data[i:i+step]; dst.write_bytes(buf)
        lines.append(f'{hashlib.sha256(buf).hexdigest()} {len(buf)} {dst.name}')
    Path('index.txt').write_text('\n'.join(lines)+'\n')
    print('ARCHIVE',lines[0],flush=True)
if __name__=='__main__':
    film()
    if os.getenv('TRANSFERT'):parts()
