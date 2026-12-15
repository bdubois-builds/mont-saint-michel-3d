"""Comparer les sommets et les naissances au détail de la photo D064 du Saut-Gaultier."""
from pathlib import Path
import json,math
import numpy as np
from scipy.optimize import least_squares
R=Path(__file__).resolve().parents[1]
# Lecture sur un détail triplé du cliché original 800 x 600 à partir de (240,150).
def calculer():
    reperes=[
        ('sous le contrefort',-22.60,78.69,160,186),
        ('sommet ouest',-21.671,78.795,201,183),
        ('clef centrale',-14.746,78.58,482,181),
        ('clef orientale',-9.226,78.625,705,173),
        ('pile ouest, gauche',-17.907,75.15,344,281),
        ('pile ouest, droite',-17.079,75.22,380,281),
        ('pile est, gauche',-12.413,75.22,584,281),
        ('pile est, droite',-11.542,75.23,619,281),
        ('bandeau ouest',-17.503,71.61,356,365),
        ('bandeau est',-11.976,71.61,605,358)]
    cibles=np.array([[x,-30.045+.055*(x+15)-(.6 if z<72 else .0),z]for _,x,z,*_ in reperes])
    points=np.array([[240+u/3,150+v/3]for *_,u,v in reperes])
    def projeter(p):
        x,y,z,az,inc,roll,f=p
        a,i,t=np.radians([az,inc,roll])
        d=np.array([np.sin(a)*np.cos(i),np.cos(a)*np.cos(i),np.sin(i)])
        r=np.cross(d,[0,0,1]);r/=np.linalg.norm(r)
        u=np.cross(r,d)
        r,u=r*np.cos(t)+u*np.sin(t),u*np.cos(t)-r*np.sin(t)
        pts=(cibles-[x,y,z])@np.stack([r,u,d]).T
        im=pts[:,:2]*[f,-f]/pts[:,2:]+[400,300]
        return im,d
    sol=least_squares(lambda p:(projeter(p)[0]-points).ravel(),[-17,-45,52,2,45,0,415],
        bounds=([-30,-66,41,-22,18,-9,320],[-5,-39,57,26,65,9,680]),loss='soft_l1')
    x,y,z,a,i,t,f=sol.x
    im,d=projeter(sol.x)
    # Recadrer sans modifier la perspective, pour ne montrer que le front étudié.
    cam=dict(eye=[x,y,z],target=(sol.x[:3]+d*20).tolist(),fov=math.degrees(2*math.atan(162/f)),
             roll=t,shift_y=54/324,aspect=1.60,expo=.1,photo='D064',format='g')
    erreurs=np.linalg.norm(im-points,axis=1)
    return dict(camera=cam,original=[800,600],recadrage=[238,144.75,324,202.5],
        mediane_px=float(np.median(erreurs)),maximum_px=float(max(erreurs)),
        points=[dict(nom=n[0],photo=list(q),modele=list(r),ecart_px=e) for n,q,r,e in zip(reperes,points,im,erreurs)])
if __name__=='__main__':
    result=calculer()
    (R/'mesures/calage.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(result['camera'],result['mediane_px'],result['maximum_px'])
