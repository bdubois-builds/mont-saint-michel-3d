"""Cliché 78 de Zairon. Coordonnées manuelles sur une grille de lecture de 418 × 772, origine en haut à gauche.
Aucune modification de la géométrie. Ajustement des paramètres d'une vue approchée à partir de neuf repères.
"""
import numpy as np,math,csv,json
from scipy.optimize import least_squares
from repere import monde,T,D
from blocs import site
from comble import sommet,pan
p=[]
def add(n,v,xyz,g=True):p.append((n,v,xyz,g))
def bord(n,v1,v2,d,h,f=0,g=True):
    for s,rc,xy in ((-1,'g.',v1),(1,'d.',v2)):
        add(n+' '+rc,xy,site(-f,-s*d,h),g)
bord('Rive',(42,675),(354,672),5.597,114.951,6.492)
bord('Gargouille',(116.7,477.5),(290.3,477.5),3.74,128.944)
bord('Corniche',(141,480.5),(266,480.5),2.724,129.061,0,False)
add('Main courante',(204,418),site(-2.57,0,130.039))
bord('Épi',(171.3,297.5),(239.2,300.6),1.724,139.64)
add('Épi central',(207.3,275.5),site(-1.724,0.,139.64),False)
add('Base du globe',(204.5,91.8),site(0.,0.,154.59))
add('Collier haut',(204.4,103.6),site(0.,0.,153.738),False)
add('Gâble de la hampe',(205,126),site(-.24,0.,152.157),False)
add('Crochet latéral',(214.2,140.),site(0.,-.51,136.61+10*1.402),False)
add('Sommet de la statue',(194.,31.6),[-.0495,1.1782,158.724])
z=sommet(2)
add('Appui',(201,556),site(-pan(2,z)-.184,0,z),False)
add('Lucarne',(201,518),site(-pan(2,z)-.229,0,z+1.595),False)
P=np.array([a[2]for a in p])
obs=np.array([a[1] for a in p]);fit=np.array([a[3] for a in p])
def perspective(v):
    d,y,h,az,el,roll,k=v
    g=np.array([-d,y,h])
    sx,sy,cr,sr,cp,sp=math.cos(az),math.sin(az),math.cos(roll),math.sin(roll),math.cos(el),math.sin(el)
    u=np.array([sy,-sx,0])
    f=np.array([sx*cp,sy*cp,sp])
    vertical=np.cross(u,f)
    R=np.stack([u*cr+vertical*sr,vertical*cr-u*sr,-f],1)
    q=(P-g)@R
    return q[:,:2]/q[:,2:]*[-k,k]+[209,386],g,R,k
def proj(v):return perspective(v)[0]-obs
if __name__=='__main__':
    r=least_squares(lambda v:proj(v)[fit].ravel(),[49.,0.,82.,0.,.8,0.,1660.],bounds=([10,-8,35,-.4,.1,-.1,630],[135,8,108,.4,1.5,.1,4600]),loss='soft_l1',f_scale=2.)
    print(r.x,r.cost)
    q,g,R,k=perspective(r.x)
    dif=np.linalg.norm(q-obs,axis=1)
    d={'nom':'Zairon • 78','dimensions':[418,772],'origine_monde':monde(g).tolist(),'rotation':(T@R).tolist(),'focale_mm_36':36*k/772,'erreur_mediane_px':[float(np.median(dif[fit])),float(np.median(dif[~fit]))]}
    (D/'Mesures/optique.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
    with (D/'Mesures/reperes.csv').open('w')as f:
        wr=csv.writer(f);wr.writerow(['nom','groupe','image_x','image_y','local_x','local_y','local_z','proj_x','proj_y','distance_px'])
        for j,(n,v,w,ok) in enumerate(p):
            wr.writerow([n,'calage' if ok else 'lecture',*v,*np.round(w,4),*np.round(q[j],3),round(dif[j],3)])
            print(n, np.round(proj(r.x)[j],1),round(dif[j],1))
    print(d['erreur_mediane_px'])
