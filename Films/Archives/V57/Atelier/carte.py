"""Plan de repérage, produit par relief ombré sur la première surface à 10 cm.
La position des étiquettes numériques est distincte des coordonnées de mesure."""
from pathlib import Path as P
from PIL import Image,ImageDraw,ImageFont
import numpy as np,json,csv
from scipy.ndimage import gaussian_filter,maximum_filter
from altitude import base
def lignes(n):return list(csv.DictReader((base/(n+'.csv')).open()))
def carte():
    # 320 m de large et 286 m du nord au sud. Un pixel source pour 10 cm.
    z=np.load('apres-z.npz')['z'][360:3220,220:3420].copy()
    z=np.maximum(z,5.9)
    mer=(z<=6.13)
    grad=gaussian_filter(z,1.32)
    v,u=np.gradient(grad)
    li=(.514*v+.454*u+.073)/np.sqrt(.01+u*u+v*v)
    ombre=(maximum_filter(grad,16)-z).clip(0,3)
    val=np.clip(.795+.284*li-.075*ombre,0,1.2)
    teinte=np.clip((z-5)/90.,0,1)
    # Reporter les principaux niveaux du Mont en nuances de grès et de jade.
    eau=gaussian_filter((~mer).astype('f'),15)
    img=np.empty((*z.shape,3),'B')
    for j,(lum,vert,blanc) in enumerate([(32,132,254),(61,149,241),(65,130,214)]):
        img[:,:,j]=np.clip(np.where(mer,lum+18*eau,(vert+(blanc-vert)*np.sqrt(teinte))*val),0,255)
    im=Image.fromarray(img).resize((1920,1716),Image.Resampling.LANCZOS)
    im.save('Images/Relief.jpg',quality=94)
    zones=lignes('ecarts-avant');s=set(json.load((base/'memes-points.json').open())['sorties'])
    points=np.array([[(float(t['x'])+160)*6,(139-float(t['y']))*6] for t in zones])
    q=points.copy()
    for j in range(1900):
        d=q[None,:,:]-q[:,None,:]
        dist=np.linalg.norm(d,axis=-1)
        v=(d*np.maximum(0,61-dist)[:,:,None]/np.maximum(.002,dist)[:,:,None]).sum(0)
        q+=.25*v+.005*(points-q)
        q[:,0]=np.clip(q[:,0],36,1884);q[:,1]=np.clip(q[:,1],36,1680)
    np.fill_diagonal(dist,1000);assert dist.min()>52
    d=ImageDraw.Draw(im)
    PTS=[]
    for a,b in zip(points,q):
        if np.linalg.norm(a-b)>23:
            d.line([tuple(a),tuple(b)],fill='#fffdf0',width=3)
            d.ellipse((*a-4,*a+4),fill='#fffaea')
    f=ImageFont.truetype('/usr/share/fonts/truetype/open-sans/OpenSans-Bold.ttf',26)
    for i,(a,b,r) in enumerate(zip(points,q,zones)):
        e=0 if r['id'] in s and r['id']!='G004' else 1 if r['deux_bandes']=='1' and r['classe']=='6' else 2
        PTS.append(dict(id=r['id'],etat=e,xy=[round(x,2)for x in b],point=[round(x,2)for x in a]))
        d.ellipse((*b-25,*b+25),outline='#fffdf3',width=3,fill=('#007360','#a34325','#324457')[e])
        d.text((b[0],b[1]-1),str(i+1),fill='#ffffff',font=f,anchor='mm')
    (base/'legende.json').write_text(json.dumps(PTS,indent=1))
    # Nord de la grille Lambert. La barre représente cinquante mètres.
    d.polygon([(108,65),(130,143),(108,130),(86,143)],fill='#fff6df')
    d.text((108,165),'N',anchor='mm',font=f,fill='#fff6df')
    for i in range(5):
        x=66+60*i
        d.rectangle((x,1624,x+60,1636),fill='#fff5e4' if i%2==0 else '#1a3135',outline='#fff5e4',width=2)
    d.text((66,1659),'0',font=f,anchor='lm',fill='#fff5e4')
    d.text((366,1659),'50 m',font=f,anchor='rm',fill='#fff5e4')
    im.save('Images/Atlas.jpg',quality=96,subsampling=0)
if __name__=='__main__':carte()
