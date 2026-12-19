"""Caméras piétonnes, altitude relative à la ligne de passage V62, en mètres."""
from pathlib import Path
import numpy as np
import json,sys
from scipy.ndimage import gaussian_filter1d as lisser
R=Path(__file__).resolve().parent.parent/'Controle'
def calcul(p,fps):
    a=np.array(p['xyz'])
    d=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(a[:,:2],axis=0),axis=1))]
    assert np.all(np.diff(d)>0)
    def po(s):return np.column_stack([np.interp(s,d,b)for b in a.T])
    n=round(fps*p['duree_s'])
    x=np.linspace(0,d[-1],n)
    # Ralentir aux lacets, conserver la durée du tronçon et les deux extrémités.
    def cap(xs):
        t=po(xs+.61)-po(xs-.43)
        return np.unwrap(np.arctan2(t[:,1],t[:,0]))
    c=cap(x)
    densite=1.+np.minimum(np.abs(np.gradient(c,x))*1.20,2.4)
    tm=np.cumsum(lisser(densite,.32*fps));tm=(n-1)*(tm-tm[0])/(tm[-1]-tm[0])
    e=np.interp(np.arange(n),tm,x)
    o=po(e)
    base=lisser(o,.094*fps,axis=0,mode='nearest')
    # Amortir les changements de direction, sans couper à travers un angle de maison.
    delta=base-o
    o+=delta*np.minimum(1.,.024/np.maximum(1e-7,np.linalg.norm(delta,axis=1)))[:,None]
    o[0]=a[0];o[-1]=a[-1]
    z=lisser(o[:,2],.24*fps,mode='nearest')
    o[:,2]=np.clip(z,o[:,2]-.066,o[:,2]+.066)+1.596
    # Marges mesurées sur la géométrie évaluée, par rapport à la marche initiale.
    # Fenêtres en temps, transitions progressives sur les terrasses.
    sec=np.arange(n)/fps
    def bosse(image,largeur):
        return np.exp(-.5*((sec-(image-1)/15)/largeur)**2)
    if p['id']=='P012':o[:,2]+=.048*bosse(114,.5)
    if p['id']=='P023':o[:,2]+=.157*bosse(31,1.02)
    if p['id']=='P042':
        o[:,2]+=.157*bosse(6,.85)
        o[:,1]-=.147*bosse(142,.57)
    if p['id']=='P050':
        # Conserver le portail dans le cadre en gardant du recul au terminus.
        o[:,:2]-=bosse(54,.52)[:,None]*np.array([.255,.098])
    angle=lisser(cap(e),.235*fps,mode='nearest')
    diff=po(e+1.85)-po(e-.35)
    pente=np.arctan2(diff[:,2],np.maximum(.5,np.linalg.norm(diff[:,:2],axis=1)))
    pitch=np.clip(-7.+np.degrees(lisser(pente,.38*fps,mode='nearest'))*.67,-31.,11.)
    # Orienter le regard vers la rive ou l'escalier au lieu de viser la paroi
    # en bout d'impasse. Aucun raccourci ni axe retranché.
    k=np.linspace(0.,1.,n)
    def virage(a,b):
        r=np.clip((k-a)/(b-a),0.,1.)
        return r*r*(3.-2.*r)
    if p['id']=='P035':
        angle-=np.radians(9+59*virage(.28,1))
        pitch-=14
    if p['id']=='P036':
        pitch-=13
        angle-=np.radians(18*virage(.52,.94))
    if p['id']=='P037':
        angle=np.radians(75.-87.*virage(.04,1))
        pitch-=20
    if p['id']=='P050':
        angle=np.radians(133.+12*virage(.14,.96))
        pitch-=7
    if p['id'] in ['P004','P022','P031','P043','P047']:
        pitch-=12
    t=np.column_stack((o,np.degrees(angle),pitch))
    splits=np.cumsum([0]+[abs(q['debut']-q['fin'])for q in p['troncons']])
    assert splits[-1]+1==len(a)
    pts=np.rint(np.interp(d[splits[:-1]],e,np.arange(n))).astype(int).tolist()
    return dict(id=p['id'],images=n,axe_poses=pts,poses=t.round(5).tolist(),
        vitesse_max=round(float(fps*np.linalg.norm(np.diff(o,axis=0),axis=1).max()),3),
        rotation_max=round(float(fps*np.max(np.abs(np.diff(t[:,3])))),2))
def creer(fps):
    plans=json.loads((R/'chemins.json').read_text())['plans']
    tout=[calcul(p,fps)for p in plans]
    info=dict(fps=fps,champ_horizontal=86.,hauteur_cible=1.596,plans=tout)
    print(len(tout),sum(v['images']for v in tout),sorted([(v['rotation_max'],v['vitesse_max'],v['id'])for v in tout])[-5:])
    (R/'cameras.json').write_text(json.dumps(info,ensure_ascii=False,separators=(',',':'))+'\n')
if __name__=='__main__':creer(int(sys.argv[1]) if len(sys.argv)>1 else 15)

