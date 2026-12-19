"""Contrôler les 288 images 3D, le profil mobile, la coupe et la fidélité de la compression."""
from pathlib import Path
import csv,json,numpy as np,subprocess as sp
from PIL import Image
A=Path(__file__).resolve().parent
m=json.load(open(A/'Film.json'))
v=m['streams'][0];assert v['codec_name']=='h264' and v['pix_fmt']=='yuv420p'
assert v['width']==800 and v['height']==400 and v['avg_frame_rate']=='24/1'
assert int(v['nb_frames'])==288 and abs(float(v['duration'])-12)<.01
t=json.load(open(A/'Trajectoire.json'))
assert len(t)==288 and t[167]['plan']!=t[168]['plan']
process=sp.Popen(['ffmpeg','-hide_banner','-loglevel','error','-i',str(A/'Drone-V51.mp4'),'-threads','2','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=sp.PIPE)
rows=[];pics=set()
prev=None
for k in range(288):
    f=A/'vues'/f'{k:04d}.jpg'
    b=np.array(Image.open(f),dtype='int16')
    assert b.shape==(400,800,3) and b.std()>16
    a=np.frombuffer(process.stdout.read(800*400*3),dtype='uint8').reshape((400,800,3))
    assert a.std()>16
    delta=np.abs(a.astype('int16')-prev).mean() if k else 0.
    err=np.abs(b-a).mean()
    assert err<8,(k,err)
    rows.append([k+1,round(k/24,5),round(a.mean(),4),round(delta,4),round(err,4)])
    prev=a.astype('int16')
    pics.add(__import__('hashlib').sha256(f.read_bytes()).digest())
assert len(pics)>270
assert process.stdout.read(1)==b'' and process.wait()==0
q=np.array(rows)
assert np.argmax(q[:,3])==168
print('Images distinctes',len(pics),'coupe',np.argmax(q[:,3])+1,'écart RVB moyen à la source',q[:,4].mean(),flush=True)
with (A/'Controle.csv').open('w',newline='')as f:
    w=csv.writer(f);w.writerow(('image','temps_s','moyenne_RVB','variation_RVB','erreur_encodage_RVB'));w.writerows(rows)

