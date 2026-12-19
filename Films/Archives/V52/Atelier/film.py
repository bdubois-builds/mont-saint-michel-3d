"""Contrôle des 192 images décodées et des fichiers de tournage."""
import subprocess as sp,numpy as np,csv,json,shutil,hashlib
from PIL import Image
from pathlib import Path as P
s=json.loads(P('Mesures/Film.json').read_text())['streams']
assert len(s)==1
s=s[0];assert s['codec_name']=='h264' and s['width']==768 and s['height']==432
assert s['avg_frame_rate']=='24/1' and int(s['nb_frames'])==192 and float(s['duration'])==8
p=sp.Popen(['ffmpeg','-loglevel','error','-nostdin','-i','Drone-V52.mp4','-vf','zscale=matrixin=709:rangein=limited:range=full,format=gbrp','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
a=[];h=set()
with open('Mesures/lecture.csv','w')as f:
 w=csv.writer(f);w.writerow(['image','sha256_jpeg','erreur_moyenne_sur_255','biais_R','biais_V','biais_B','variation_sur_255'])
 for j in range(192):
    src=P('vol/%04d.jpg'%j)
    X=np.array(Image.open(src)).astype('f')
    B=p.stdout.read(X.size)
    assert len(B)==X.size
    z=hashlib.sha256(B).hexdigest()
    assert z not in h;h.add(z)
    Y=np.frombuffer(B,'uint8').reshape(X.shape).astype('f')
    diff=np.mean(abs(X-Y))
    dv=0 if j==0 else np.mean(abs(Y-old))
    old=Y
    couleur=np.mean(Y-X,(0,1))
    w.writerow([j+1,hashlib.sha256(src.read_bytes()).hexdigest(),round(diff,4),*np.round(couleur,4),round(dv,4)])
    a.append([diff,dv,*couleur])
 assert p.stdout.read(1)==b'' and p.wait()==0
q=np.array(a);print('Moyenne',q.mean(0),'max absolu',abs(q).max(0),'coupe',q[:,1].argmax()+1)
assert q[:,1].argmax()==96 and q[:,0].max()<5.
for i,j in [(44,''),(144,'2')]:shutil.copyfile('vol/%04d.jpg'%i,'Images/Survol'+j+'.jpg')

