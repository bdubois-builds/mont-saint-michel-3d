"""Cartes hypsométriques locales des alertes au sol et en toiture."""
from pathlib import Path as P
from PIL import Image,ImageDraw
import numpy as np,json,csv,sys
def secteur(g,x,y,z,taille):
    L=taille//2
    ix=int(np.floor(1820+10*x));iy=int(np.floor(1750-10*y))
    a=g[iy-L:iy+L,ix-L:ix+L].astype('f')
    h,w=np.gradient(a)
    u=(.42*w+.53*h+.705)/np.sqrt(1+w*w+h*h)
    lum=.74+.349*u
    val=np.clip((a-z+8)/12,0,1)
    rgb=(np.where((val>.54)[:,:,None],np.array([143,135,126])+np.array([71,62,46])*(val[:,:,None]-.54)*2,
              np.array([55,76,76])+np.array([88,59,50])*val[:,:,None]/.54)*lum[:,:,None])
    rgb[a<-9]=[25,40,44]
    return Image.fromarray(np.clip(rgb,0,255).astype('B'))
def cartes(rep='controle',final=False):
    av=np.load('avant-z.npz')['z'];ref=np.load('cmn.npz')['z']
    if final:ap=np.load('apres-z.npz')['z']
    P(rep).mkdir(exist_ok=True)
    fg=list(csv.DictReader(open('Mesures/cellules-avant.csv')))
    for r in csv.DictReader(open('Mesures/ecarts-avant.csv')):
        g=r['id'];x,y,z=[float(r[k]) for k in ['x','y','z_laser_moyen']]
        x=np.floor(x*10)/10;y=-np.floor(-y*10)/10
        t=296 if g in ['G015','G004']else 182
        images=[]
        for tab in ([av,ref,ap]if final else [av,ref]):
            u=secteur(tab,x,y,z,t).resize((364,364),Image.Resampling.BICUBIC);p=ImageDraw.Draw(u)
            for b in fg:
                if b['id']!=g:continue
                i=182+(float(b['x'])-x)*3640/t;j=182-(float(b['y'])-y)*3640/t;a=1820/t
                p.rectangle((i-a,j-a,i+a,j+a),outline='#ffd477',width=1)
            images.append(u)
        im=Image.new('RGB',(len(images)*366-2,364),'#fffbf1')
        for i,p in enumerate(images):im.paste(p,(366*i,0))
        im.save(P(rep)/(g+'.jpg'),quality=88)
if __name__=='__main__':cartes('Reperes',True)if 'fin'in sys.argv else cartes()

