"""V19, 0–34 s. Réveil dans la baie et spirale au-dessus du village.
Index à partir de zéro. Reconstitution d'après la projection V18.
Génération des clés indépendante de Blender (Python 3 et NumPy).
"""
from math import atan2, cos, degrees, hypot, radians, sin
from pathlib import Path
import json
import numpy as np

# Secondes, azimut de l'œil autour du Mont, rayon, altitude, cible verticale,
# correction horizontale en degrés, roulis, focale sur 36 mm, exposition.
# Départ sur la flèche virtuelle réfléchie à 2*5.95 - 158.72 m.
# La fondue des deux ambiances d'origine devient une élévation continue.
CLES = [
  (0,  94,   615,  10.2, -115,   .1,   0,    32.5, -.26),
  (3,  94.7, 586,  10.6, -111,   0,    0,    32.1, -.23),
  (5,  95.2, 567,  11.1,  -98,  -.3,   0,    31.4, -.22),
  (7,  96,   552,  11.7,  -62,  -.8,   0,    30,   -.21),
  (9,  97.3, 543,  12.3,  -26, -1.7,   0,    28.2, -.20),
  (11, 98.8, 531,  12.8,    5, -2.7,   0,    26.6, -.19),
  (13, 100,  503,  13.6,   36, -3.1,   0,    27.6, -.17),
  (15, 102,  462,  15.4,   61, -3.1,   0,    29,   -.15),
  (16, 107,  439,  17.7,   64, -3.0,  -.45,  28.8, -.15),
  (17, 117,  419,  22.1,   67, -2.3, -1.65,  28,   -.16),
  (18, 134,  399,  32,     70, -1.0, -3.45,  27.7, -.18),
  (19, 157,  378,  49,     73,   .1, -4.15,  27.2, -.20),
  (20, 184,  359,  68,     75,   .2, -3.6,   26.8, -.22),
  (22, 238,  328,  94,     80,  -.4, -2.7,   26.3, -.24),
  (24, 285,  305, 114,     85,  -.8, -2.3,   25.7, -.22),
  (26, 341,  282, 132,     90,   .0, -1.35,  25,   -.16),
  (28, 403,  252, 145,     95,   .8,  -.35,  24,   -.11),
  (29, 433,  234, 145,     98,   .6,  -.45,  23.4, -.08),
  (30, 461,  217, 139,    100,   .0,  -.9,   22.8, -.065),
  (31, 487,  195, 129,    101,   .0, -1.55,  22.1, -.05),
  (32, 514,  162, 116,     98,  1.0, -2.05,  21.4, -.04),
  (32.5, 523,141, 110,     95,  2.6, -2.35,  21.1, -.035),
  (33, 529,  121, 103,     89,  5.8, -2.75,  21,   -.03),
  (33.5, 530.6,102,95,     81.5,10.6,-2.95,  21,   -.03),
]
# Raccord mesuré sur le triplet du cloître et le portail ouest, image 816.
X,Y,Z = -82.23,17.975,90.51
VX,VY,VZ = 36.,6.,-7.
R = hypot(X,Y)
A = degrees(atan2(Y,X))+360.
CLES.append((34,A,R,Z,Z+R*np.tan(radians(-6.82)),542.29-A,-2.41,21,-.03))


def courbe():
    """Spline cubique C², dérivée de sortie imposée par le plan du cloître."""
    t,*v = np.array(CLES).T
    v=np.array(v).T
    v[:,3]=np.degrees(np.arctan2(v[:,3]-v[:,2],v[:,1]))
    v[:,4]+=v[:,0]+180.
    h=np.diff(t)
    n=len(t)
    s=np.diff(v,axis=0)/h[:,None]
    a=np.diag(h,1)+np.diag(h,-1)
    b=np.zeros_like(v)
    a[np.diag_indices(n)] = 2*np.r_[h[0],h[:n-2]+h[1:],h[-1]]
    b[1:-1]=6*np.diff(s,axis=0)
    b[-1]=6*(np.array([degrees((X*VY-Y*VX)/R**2),
                       (X*VX+Y*VY)/R,VZ,2.3,2.5,1.6,0,0])-s[-1])
    a[0,0]=1
    a[0,1]=0
    m=np.linalg.solve(a,b)
    for j in range(816):
        u=j/24.
        k=np.searchsorted(t,u,side="right")-1
        y=(u-t[k])/h[k]
        x=1-y
        yield x*v[k]+y*v[k+1]+h[k]**2/6*((x**3-x)*m[k]+(y**3-y)*m[k+1])


def poses():
    out=[]
    for j,(a,r,z,p,y,roll,f,e) in enumerate(courbe()):
        # Quaternion qZ(azimut-90) qX(90+site) qZ(roulis) ; axe optique -Z.
        az,el,b=[radians(x)/2 for x in (y-90,90+p,roll)]
        q=[cos(el)*cos(az+b),sin(el)*cos(az-b),sin(el)*sin(az-b),cos(el)*sin(az+b)]
        out.append(dict(frame=j,eye=[r*cos(radians(a)),r*sin(radians(a)),z],
            rotation=q,lens=f,expo=e,shift_y=0,shot='reflet' if j<352 else 'orbite',near=.05))
    return out


def miroir(active=True):
    """Mer étale pour le reflet, avant l'orbite. Appeler une fois par changement.
    Préserve la teinte, l'indice, les bancs et la perspective atmosphérique.
    Modifications réversibles en mémoire, sans sauvegarde du fichier source.
    """
    import bpy
    mer=bpy.data.objects['Pleine mer  •  niveau illustratif']
    original=bpy.data.materials['Marée   /   rides et reflet du ciel']
    nom='Étal de pleine mer • ouverture V19'
    m=bpy.data.materials.get(nom)
    if active and m is None:
        m=original.copy()
        m.name=nom
        for n in m.node_tree.nodes:
            if n.type=='BUMP':
                n.inputs['Distance'].default_value*=.045 if n.name=='Bump' else .013
        b=m.node_tree.nodes['Principled BSDF']
        r=b.inputs['Roughness']
        for link in list(r.links):
            m.node_tree.links.remove(link)
        r.default_value=.016
    mer.scale.z=.046 if active else 1.
    mer.data.materials[0]=m if active else original


if __name__=='__main__':
    Path(__file__).with_suffix('.json').write_text(json.dumps(poses(),separators=(',',':'))+'\n')
