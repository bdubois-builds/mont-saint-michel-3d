"""L06. La toiture est mesurée. Maçonnerie sous les rampants et percements interprétés."""
from tour_boucle import Maille, M_ARDOISE, M_MOELLON, M_FER, M_TAILLE, M_BOIS, M_VITRE, M_PLOMB
import numpy as np
from secteur import laser
from scipy.optimize import least_squares

def axes():
    x,y,z,c,num,b=laser()
    k=(num==1)&(x>81)&(x<94)&(y>17)&(y<29)&(c==6)&(z>39.3)
    X,Y,Z=x[k]-87,y[k],z[k]
    def ecart(p):
        return p[0]-abs(Y-p[1]-p[2]*X)*p[3]+p[4]*X-Z
    u=least_squares(ecart,[43.4,23.5,-.2,1.1,0],loss='cauchy',f_scale=.1).x
    a=np.arctan(u[2])
    return np.array([87,u[1]]),np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]]),len(Z)

def appliquer(s,col):
    c,R,n=axes()
    def P(x,y,z):
        return (*(c+np.array([x,y])@R),z)
    toit=Maille('V41 • L06 • Ardoises du verger')
    mur=Maille('V41 • L06 • Pignons et assise du verger')
    vitres=Maille('V41 • L06 • Menuiseries et ferrures')
    def boite(m,x,X,y,Y,z,Z,mat):
        m.boite(P(x,y,0)[:2],(X-x)*R[0],(Y-y)*R[1],z,Z,mat)
    def bande(m,x,X,v,w,z,Z,d,mat):
        a=[P(x,v,z),P(X,v,z),P(X,w,Z),P(x,w,Z)]
        m.prisme([(p,q,r-d)for p,q,r in a],a,mat)
    # Pignons en retrait de la sente basse. Les longs pans restent en deçà du mur du verger.
    boite(mur,-3.85,3.18,-2.87,2.77,25.9,39.76,M_MOELLON)
    for x,X in [(-3.85,-3.6),(2.93,3.18)]:
        mur.prisme([P(t,y,z) for t in (x,) for y,z in [(-2.87,39.75),(2.77,39.75),(0,43.04)]],
                   [P(X,y,z)for y,z in [(-2.87,39.75),(2.77,39.75),(0,43.04)]],M_MOELLON)
    # Les ruptures de pente se lisent à 0,25 m, 2,35 m et 3,10 m des deux côtés.
    prof=[(0,43.08),(.24,43.025),(2.32,40.31),(3.1,39.74),(3.73,39.55)]
    for sign in (-1,1):
        for (u,z),(v,Z) in zip(prof,prof[1:]):
            a,b=sign*u,sign*v
            bande(toit,-4.12,3.78,a,b,z,Z,.142,M_ARDOISE)
            for x in (-4.12,3.735):
                bande(toit,x,x+.045,a,b,z+.019,Z+.019,.185,M_PLOMB)
            for x in np.linspace(-4.01,3.67,16):
                bande(mur,x,x+.095,a,b,z-.13,Z-.13,.128,M_BOIS)
        for t in np.arange(-3.83,3.19,.48):
            boite(mur,t,t+.195,sign*2.7,sign*3.12,39.22,39.59,M_TAILLE)
        boite(mur,-3.9,3.24,sign*2.75,sign*3.02,39.51,39.66,M_TAILLE)
        boite(toit,-4.14,3.8,sign*3.72,sign*3.82,39.439,39.57,M_PLOMB)
    boite(toit,-4.14,3.8,-.091,.091,43.048,43.13,M_PLOMB)
    # Appuis et linteaux sur les élévations interprétées. Pas de passage fictif sur la sente.
    for y,z in [(a,h)for a in (-1.71,0,1.71)for h in (34.55,37.31)]+[(0,40.21)]:
        for dy in (-.505,.38):
            boite(mur,3.16,3.302,y+dy,y+dy+.125,z-.015,z+1.23,M_TAILLE)
        for h in (z-.105,z+1.22):boite(mur,3.155,3.345,y-.536,y+.536,h,h+.117,M_TAILLE)
        boite(vitres,3.181,3.193,y-.38,y+.38,z,z+1.23,M_VITRE)
        for dy in (-.375,-.02,.335):boite(vitres,3.19,3.232,y+dy,y+dy+.04,z,z+1.224,M_BOIS)
        for dz in [0,.401,.802,1.19]:boite(vitres,3.198,3.226,y-.38,y+.38,z+dz,z+dz+.033,M_FER)
    for j in range(8):
        boite(vitres,-3.89,-3.849,-.56+j*.14,-.423+j*.14,36.57,38.85,M_BOIS)
    for a in (-.70,.56):boite(mur,-3.958,-3.84,a,a+.14,36.5,38.85,M_TAILLE)
    boite(mur,-3.96,-3.84,-.73,.73,38.85,39.04,M_TAILLE)
    for z in [36.96,38.49]:boite(vitres,-3.901,-3.88,-.54,.54,z,z+.055,M_FER)
    for m in (mur,vitres,toit):
        o=m.objet(col)
        o['source']='L06 • IGN 0367-6847 • volume de toiture mesuré, élévations et ouvertures hypothétiques'
        assert not o.data.validate()
    return dict(centre=c.tolist(),angle_deg=float(np.rad2deg(np.arctan2(*R[0,::-1]))),echos=n,faite=43.13)
