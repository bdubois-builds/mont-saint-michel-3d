"""Lecture colorimétrique de zones fixes à la jonction du front est. Aucune écriture dans les images."""
import csv,json
from pathlib import Path
from PIL import Image
import numpy as np

def lab(rgb):
    s=rgb.astype(float)/255
    lin=np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4)
    xyz=lin@np.array([[.4124564,.2126729,.0193339],[.3575761,.7151522,.119192],[.1804375,.072175,.9503041]])
    f=xyz/[.95047,1.,1.08883]
    x,y,z=np.moveaxis(np.where(f>(6/29)**3,np.cbrt(f),f/(3*(6/29)**2)+4/29),-1,0)
    return np.stack((116*y-16,500*(x-y),200*(y-z)),axis=-1)
assert np.max(np.abs(lab(np.array([255,255,255]))-[100,0,0]))<.001
assert np.max(np.abs(lab(np.zeros(3))))<1.e-6
images={'Jour':'V56-Logis','Couleur':'Analyse-Couleur','Relief':'Analyse-Relief','Accord':'Accord-Logis'}
bandes=[465,558,677]
x0=[742,838]
w,h=64,40
data=[]
synthese={}
for nom,fic in images.items():
    src='Images/'+fic+'.jpg'
    with Image.open(src)as im:
        assert im.size==(1040,832) and im.mode=='RGB'
        v=np.array(im)
    bilans=[]
    for y in bandes:
        mesures=[]
        for x in x0:
            valeurs=lab(v[y:y+h,x:x+w])
            L,a,b=np.median(valeurs,axis=(0,1))
            mesures.append([L,a,b])
            data.append([nom,src,'logis'if x==x0[0]else'courtine',x,y,w,h,*np.round([L,a,b],3)])
        bilans.append(np.subtract(*mesures))
    d=np.round(np.array(bilans),2)
    synthese[nom]=dict(ecarts_Lab=d.tolist(),mediane_absolue_L=round(float(np.median(np.abs(np.asarray(bilans)[:,0]))),3),mediane=np.round(np.median(bilans,axis=0),2).tolist())
    print(nom,synthese[nom])
with Path('Mesures/teintes.csv').open('w',newline='')as f:
    a=csv.writer(f)
    a.writerow(['mode','image','mur','x_px','y_px','largeur_px','hauteur_px','L_med','a_med','b_med'])
    a.writerows(data)
Path('Mesures/teintes.json').write_text(json.dumps(synthese,indent=2)+'\n')
