"""Contrôle des proportions sur le document oblique E030, après gel du modèle."""
import json
from pathlib import Path
import numpy as np

R=Path(__file__).resolve().parents[1]
# Le détail de travail part du pixel (366, 162), avec un agrandissement de 4.
def pixels(p):
    return np.array((366.,162.))+np.asarray(p,dtype=float)*.25

# Croisements du fer axial avec les traverses 1 et 8 des deux lancettes latérales.
REF=pixels([[196,813],[192,373],[739,681],[714,180]])
VUES=pixels([[195,312],[147,513],[243,513],[345,228],[281,513],[417,513],
             [525,156],[459,513],[617,513],[707,112],[663,513],[796,513]])

def proj(a):
    # Homographie du plan de vitrage vers la photographie.
    A=[]
    for (x,z),(u,v) in zip([(-2.5305,1),(-2.5305,8),(2.5305,1),(2.5305,8)],a):
        y=z*6.025/9.34
        A.extend([[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]])
    return np.r_[np.linalg.solve(A,a.ravel()),1.].reshape(3,3)
def resultat(a,q,baies):
    h=proj(a)
    def xy(x,z):
        r=h@np.array((x,z,1.))
        return r[:2]/r[2]
    points=[]
    for i,(x,w,z) in enumerate(baies):
        points.append(xy(x,z))
        for j,x0 in enumerate((x-w/2,x+w/2)):
            y=q[3*i+1+j,1]
            a,b,c=h[1]-h[2]*y
            points.append(xy(x0,-(a*x0+c)/b))
    diff=np.linalg.norm(points-q,axis=1)
    return dict(projection=np.asarray(points).tolist(),ecarts_px=diff.tolist(),
            moyenne_px=float(diff.mean()),sommets_px=float(diff[::3].mean()),
            bords_px=float(diff.reshape(4,3)[:,1:].mean()))
def mesure():
    z=json.loads((R/'mesures/operations.json').read_text())['lateral']
    baies={'avant':[(i*1.687,z['largeur_avant'],z['hauteur_avant'])for i in (-1.5,-.5,.5,1.5)],
           'apres':[(b['axe'],b['largeur'],b['hauteur'])for b in z['baies']]}
    vals={k:resultat(REF,VUES,b)for k,b in baies.items()}
    rng=np.random.default_rng(935)
    e=[]
    for _ in range(2000):
        a=REF+rng.uniform(-1.,1.,REF.shape)
        q=VUES+rng.uniform(-1.,1.,VUES.shape)
        old,new=(resultat(a,q,b)['moyenne_px']for b in baies.values())
        e.append(old-new)
    vals.update(photo='E030.jpg',taille=[900,643],reperes=REF.tolist(),observation=VUES.tolist(),
        sensibilite=dict(tirages=len(e),amplitude_px=1,difference_avant_moins_apres_p05_p50_p95=np.quantile(e,[.05,.5,.95]).tolist(),
                        diminutions=int((np.asarray(e)>0).sum())))
    return vals
if __name__=='__main__':
    d=mesure()
    (R/'mesures/oblique.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
    for k in ('avant','apres'):print(k,d[k]['moyenne_px'],np.round(d[k]['ecarts_px'],2),d[k]['bords_px'],d[k]['sommets_px'])
    print(d['sensibilite'])
