"""Comparer les couleurs représentatives des surfaces et isoler l’axe jaune–bleu.
La médiane de chaque canal sRGB provient des zones masquées de mesurer.py.
"""
from resultats import ouvrir,ecrire
import numpy as np
def lab(triplet):
    x=np.asarray(triplet,dtype=float)/255
    v=np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
    xyz=np.array([[.4124564,.3575761,.1804375],[.2126729,.7151522,.072175],[.0193339,.119192,.9503041]])@v
    t=xyz/[.95047,1,1.08883]
    d=6/29
    x,y,z=np.where(t>d**3,np.cbrt(t),t/(3*d*d)+4/29)
    return np.array([116*y-16,500*(x-y),200*(y-z)])
def calculer():
    assert np.linalg.norm(lab([255]*3)-[100,0,0])<.001
    assert np.linalg.norm(lab([0]*3))<.001
    assert np.linalg.norm(lab([255,0,0])-[53.24,80.09,67.2])<.01
    t={}
    for phase in ['avant','apres']:
        zones=ouvrir(phase)['zones']
        t[phase]={}
        for mode in ['mont','diffus','ciel']:
            s={n:lab(o[mode])for n,o in zones.items()}
            f=dict(Lab_D65={n:v.round(3).tolist()for n,v in s.items()})
            for k,a,b in [('pointe_bas','Pointe','Soubassement'),('pointe_fut','Pointe','Fut'),('au_joint','Fut','Appui'),('fleuron','Pointe','Fleuron')]:
                v=s[b]-s[a]
                f[k]=dict(haut=a,bas=b,delta_L=round(float(v[0]),2),delta_a=round(float(v[1]),2),delta_b=round(float(v[2]),2),deltaE76=round(float(np.linalg.norm(v)),2))
            t[phase][mode]=f
    return t
if __name__=='__main__':
    t=calculer()
    ecrire('teintes',t)
    for p in t:
        for m in t[p]:print(p,m,t[p][m]['pointe_bas'],t[p][m]['au_joint']['deltaE76'])
