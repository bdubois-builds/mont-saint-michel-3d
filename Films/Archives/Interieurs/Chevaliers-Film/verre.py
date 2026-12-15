"""Suivi des centres de carreaux de la grande verrière pendant le travelling.
Valeurs de luma 8 bits en plage complète. Aucune retouche des rendus.
"""
import numpy as np, json,subprocess as sp,csv
from pathlib import Path
P=json.loads(Path('parcours.json').read_text())

def points(i,W,H):
    p=P[i]
    w,x,y,z=p['rotation']
    R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
                [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
                [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
    a=np.array([(-28.324,-8.515+(j-9.5)*.1996,2.003+(k+.5)*(6.541-2.003)/24)
                 for k in range(1,11) for j in range(1,19)])
    dx,dy,dz=((a-np.array(p['eye']))@R).T
    f=W*p['lens']/36.
    return (W*.5-f*dx/dz-.5),(H*.5+f*dy/dz-.5)

def centres(i,a,W,H,ox=0,oy=0):
    x,y=points(i,W,H)
    x=np.rint(x-ox).astype(int);y=np.rint(y-oy).astype(int)
    assert (x.min()>1 and y.min()>1 and x.max()<a.shape[1]-2 and y.max()<a.shape[0]-2)
    groupe=np.asarray([a[y+v,x+u] for u in range(-1,2) for v in range(-1,2)])
    return np.median(groupe,axis=0).reshape(10,18)

def vers_film():
    W,H=2560,1072
    ff=['ffmpeg','-v','error','-threads','3','-i','Chevaliers-Master-10bits.mp4','-frames:v','144','-vf','format=gray','-f','rawvideo','pipe:1']
    suite=[]
    with sp.Popen(ff,stdout=sp.PIPE) as pipe,open('Controle-verriere.csv','w') as o:
        c=csv.writer(o);c.writerow(['image','mediane_180_centres','min','max','mediane_centrale','mediane_laterale','ecart'])
        for i in range(1,145):
            buf=pipe.stdout.read(W*H)
            a=np.frombuffer(buf,dtype=np.uint8).reshape(H,W)
            v=centres(i,a,W,H)
            suite.append(v)
            centre=np.median(v[1:6,3:15]);cote=np.median(v[1:6,[0,-1]])
            c.writerow((i,np.median(v),v.min(),v.max(),centre,cote,centre-cote))
    assert pipe.wait()==0
    lum=np.median(np.stack(suite),axis=(1,2))
    print('Travelling • 144 images, 180 carreaux suivis dans la partie basse de la baie ouest.')
    print('Luma médiane des centres de carreaux  %.1f à %.1f / 255, écart maximal entre deux images  %.1f.'%(lum.min(),lum.max(),np.max(abs(np.diff(lum)))))
    print('Médianes des centres par image et par carreau  %.1f à %.1f / 255.'%(np.min(suite),np.max(suite)))
if __name__=='__main__':vers_film()
