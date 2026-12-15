"""Échantillonner le master aux mêmes points du décor entre images consécutives."""
import numpy as np
from pathlib import Path
import csv,subprocess as sp,sys
d=Path(__file__).resolve().parent
coord=np.load(sys.argv[1] if len(sys.argv)>1 else 'reperes.npz')['coord']
W,H=1280,536
# Décodage et moyennage sur des plages d'environ 10 × 10 pixels natifs.
cmd=['ffmpeg','-nostdin','-v','error','-xerror','-threads','3','-i',str(d/'Roue-Master-10bits.mp4'),'-vf','scale=1280:536:flags=area,format=gray,boxblur=2:1','-vsync','0','-f','rawvideo','pipe:1']
video=np.frombuffer(sp.check_output(cmd),np.uint8).reshape((360,H,W))
def bil(f,u,v):
    x,y=u*W-.5,v*H-.5
    a,b=x.astype('i'),y.astype('i')
    x-=a;y-=b
    return (video[f,b,a]*(1-x)+video[f,b,a+1]*x)*(1-y)+(video[f,b+1,a]*(1-x)+video[f,b+1,a+1]*x)*y
i=coord[:,0].astype('i')
assert set(i)==set(range(1,361))-{1,145,241}
dif=bil(i-1,*coord[:,3:].T)-bil(i-2,*coord[:,1:3].T)
print('Suivi de la luminance du master aux coordonnées reprojetées du décor')
print(len(i),'paires de points sur 357 transitions internes. Échelle de 0 à 255.')
with (d/'Stabilite.csv').open('w') as f:
    w=csv.writer(f)
    w.writerow(['image','points','variation_mediane_signee','variation_absolue_mediane','variation_absolue_P95'])
    for a,b in ((2,144),(146,240),(242,360)):
        biais=[];ecart=[];q=[]
        for n in range(a,b+1):
            v=dif[i==n]
            assert len(v)>120
            biais.append(np.median(v))
            ecart.append(np.median(abs(v)))
            q.append(np.percentile(abs(v),95))
            w.writerow([n,len(v),round(biais[-1],3),round(ecart[-1],3),round(q[-1],3)])
        print(f'{a-1:03d}–{b:03d} • maximum du décalage médian {np.max(np.abs(biais)):.2f} • écart absolu médian du plan {np.median(np.abs(dif[(i>=a)&(i<=b)])):.2f} • médiane la plus élevée {np.max(ecart):.2f} à l’image {a+np.argmax(ecart)}')
print('Les reflets, le changement de perspective, les arêtes et la compression contribuent aux écarts. Le contrôle porte sur une grille de points visibles.')
