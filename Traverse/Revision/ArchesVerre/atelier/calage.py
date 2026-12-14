"""Projection en coupe de la baie E033. Mesures manuelles sur le fichier 658 x 900."""
from pathlib import Path
import sys,json,math
from hashlib import sha256
import numpy as np
from scipy.optimize import least_squares
from espace import nef

R=Path(__file__).resolve().parent.parent

# Points repérés sur un détail à 240 % du cliché du pignon.
def point(x,y):
    return (54+x/2.4,252+y/2.4)

# Centres des trois oculi et axes des lancettes à la base et en haut.
# Le photographe est au nord. La droite de la photo est à l'ouest dans la nef.
def bases():
    a=[(1.936,19.82,14.24,point(212,155)),(0,19.82,14.961,point(401,110)),(-1.936,19.82,14.24,point(588,142))]
    for k,(x,j,l,m,n) in enumerate([(2.5305,83,679,134,274),(.8435,274,671,304,267),(-.8435,478,670,484,260),(-2.5305,660,664,656,255)]):
        a.extend([(x,19.748,7.258,point(j,l)),(x,19.748,12.43,point(m,n))])
    return a

def vise(p,donnees):
    x,y,z,az,inc,roll,f=p
    a,i,t=np.radians([az,inc,roll])
    d=np.array([np.sin(a)*np.cos(i),-np.cos(a)*np.cos(i),np.sin(i)])
    r=np.cross(d,[0,0,1]);r/=np.linalg.norm(r)
    u=np.cross(r,d)
    r,u=r*np.cos(t)+u*np.sin(t),u*np.cos(t)-r*np.sin(t)
    delta=np.array([e[:3] for e in donnees])-[x,y,z]
    loc=delta@np.stack([r,u,d]).T
    im=loc[:,:2]*[f,-f]/loc[:,2:]+[329,450]
    return im,d

def calage():
    ref=bases()
    def erreurs(p):
        uv,_=vise(p,ref)
        return (uv-np.array([e[3]for e in ref])).ravel()
    sol=least_squares(erreurs,[1,38,1.1,0,21,0,820],bounds=([-17,26,-.4,-50,4,-9,350],[17,68,6,50,61,9,1750]))
    x,y,z,az,inc,roll,f=sol.x
    im,d=vise(sol.x,ref)
    obs=np.array([e[3]for e in ref])
    a=np.array([x,y,z]);a[0]-=6.549997
    cam=dict(eye=nef(*a),target=nef(*(a+d*17)),fov=math.degrees(2*math.atan(329/f)),roll=roll,aspect=658/900,
             expo=.1,photo='E033',format='g')
    pts=[]
    for i,(sx,sy,g,droite)in enumerate([(139,224,62,178),(305,201,215,369),(486,194,405,561),(656,207,596,720)]):
        points=[point(sx,sy),point(g,398),point(droite,398)]
        def lire(x,w,h):
            sommet=vise(sol.x,[(x,19.748,7.258+h)])[0][0]
            r=[float(np.linalg.norm(sommet-points[0]))]
            conf=[sommet.tolist()]
            for sens,p in zip([1,-1],points[1:]):
                q=vise(sol.x,[(x+sens*w/2,19.748,v)for v in (7.258,12.235)])[0]
                xx=np.interp(p[1],q[::-1,1],q[::-1,0])
                conf.append([float(xx),p[1]])
                r.append(abs(xx-p[0]))
            return dict(projection=conf,ecarts_px=r)
        s=1 if i<2 else -1
        lat=i in (0,3)
        pts.append(dict(observation=points,avant=lire((1.5-i)*1.687,1.412,6.025),
                        apres=lire(s*(2.5305 if lat else .8935),1.15 if lat else 1.46,5.77 if lat else 6.025)))
    return dict(camera=cam,photo='E033.jpg',taille=[658,900],reglage=ref,projection=im.tolist(),
                ecart_reglage_px=float(np.linalg.norm(im-obs,axis=1).mean()),points=pts,
                moyenne_px={k:float(np.mean([o[k]['ecarts_px']for o in pts]))for k in ('avant','apres')})

if __name__=='__main__':
    q=calage()
    (R/'mesures/calage.json').write_text(json.dumps(q,ensure_ascii=False,indent=2)+'\n')
    print(q['camera'],q['ecart_reglage_px'],q['moyenne_px'])
