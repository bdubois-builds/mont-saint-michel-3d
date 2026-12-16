"""Mesurer les six intrados et comparer trois échelles. Lancer avec Python 3.11+."""
import csv, hashlib, json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter
from scipy.optimize import least_squares
D=Path(__file__).resolve().parents[1]
A=D/'Documents'
def rows(path):
    with path.open(encoding="utf-8-sig") as f:return list(csv.DictReader(f))
def save(name,header,lines):
    with (D/name).open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        for line in lines:w.writerow([round(float(v),6) if isinstance(v,(float,np.floating)) else v for v in line])
from parametres import SEEDS
# Cotes des piles témoins tirées des coupes du maillage, sans hypothèse de symétrie.
pile=rows(D/'Piles.csv')
assert len(pile)==24
model=np.array([np.median([[-float(x['N']),-float(x['E'])] for x in pile if int(x['pile'])==i],axis=0) for i in range(1,9)])
cordes=rows(D/'Cordes.csv')
assert len(cordes)==156
axes={}
for zone in ('TC','SM'):
    for dz in (-.25,0,.25):
        part=[r for r in cordes if r['zone']==zone and float(r['ecart_Z'])==dz and 5.2<=float(r['E'])<=6.4]
        assert len(part)==25
        axes[zone,dz]=np.array([-float(x['milieu']) for x in part])
largeurs=np.concatenate([axes['SM',dz]-axes['TC',dz] for dz in (-.25,0,.25)])
b=float(np.median(largeurs))
out=dict(variant=dict(mediane=b,minimum=min(largeurs),maximum=max(largeurs),
    axes=[np.median(np.concatenate([a for (z,_),a in axes.items() if z==zone])) for zone in ('TC','SM')]),plans={})
# Règle publiée dans l'Atlas. D148 n'a pas de barre métrique exploitable.
archive=json.loads((A/'Etude.json').read_text())['plans']
def grid(arr,x,y,angle,r):
    h=x+np.cos(angle[:,None])*r
    v=y+np.sin(angle[:,None])*r
    return map_coordinates(arr,[v,h],order=1),h,v
def circle(p,c,r):
    def err(t):return np.linalg.norm(p-t[:2],axis=1)-t[2]
    return least_squares(err,[*c,r],loss='soft_l1',f_scale=.7).x
def pier(arr,c,r):
    # Contour des disques noirs. On écarte les filets du plan.
    rad=np.arange(.69*r,1.34*r,.125)
    v,x,y=grid(arr,*c,np.arange(180)*np.pi/90,rad)
    g=np.gradient(v,.125,axis=1)
    k=g.argmax(1)
    m=(g.max(1)>22)&(k>0)&(k<len(rad)-1)
    pts=np.column_stack([t[np.arange(len(k)),k][m] for t in (x,y)])
    assert len(pts)>70,(len(pts),c)
    return circle(pts,c,r)
def intrados(arr,c,r,trim=22):
    # Deux ailes de même étendue. On exclut la petite baie axiale et les piédroits.
    deg=np.r_[np.arange(9,91-trim),np.arange(90+trim,172)]
    rad=np.arange(.74*r,1.31*r,.1)
    v,x,y=grid(arr,*c,-np.deg2rad(deg),rad)
    g=-np.gradient(v,.1,axis=1)
    k=g.argmax(1)
    m=(g.max(1)>18)&(k>0)&(k<len(rad)-1)
    pts=np.column_stack([t[np.arange(len(k)),k][m] for t in (x,y)])
    q=circle(pts,c,r)
    ok=np.abs(np.linalg.norm(pts-q[:2],axis=1)-q[2])<max(1.35,r*.045)
    q=circle(pts[ok],q[:2],q[2])
    assert min(sum(pts[ok,0]<q[0]),sum(pts[ok,0]>q[0]))>=20,(c,len(pts),ok.sum())
    return q,pts[ok],np.sqrt(np.mean((np.linalg.norm(pts[ok]-q[:2],axis=1)-q[2])**2))
def align(src,dst):
    # Similitude plane directe, deux translations, une rotation et une échelle.
    x=src-src.mean(0);y=dst-dst.mean(0)
    u,s,v=np.linalg.svd(x.T@y)
    R=u@v
    assert np.linalg.det(R)>.99
    Q=R*(s.sum()/(x*x).sum())
    T=dst.mean(0)-src.mean(0)@Q
    return Q,T
piles,pts,circles,calages,results,exclus=[],[],[],[],[],[]
for code,cfg in SEEDS.items():
    vals=archive[code]
    ppm=vals['ppm']
    x0,y0,x1,y1=cfg['roi']
    # On ne distribue que les découpes nécessaires au calcul.
    im=Image.open(A/(code+'.png'))
    assert im.size==(x1-x0,y1-y0)
    arr=gaussian_filter(np.asarray(im.convert('L'),float),.85)
    anchor=np.array([pier(arr,np.array(p)-[x0,y0],.815*ppm) for p in cfg['piles']])
    anchor[:,:2]+=[x0,y0]
    pix=anchor[:,:2]
    Q,T=align(pix,model)
    pred=pix@Q+T
    res=np.linalg.norm(model-pred,axis=1)
    px=1/np.linalg.norm(Q[0])
    control=np.sqrt(np.mean(res**2))
    for i,(v,goal,r) in enumerate(zip(anchor,model,res)):
        piles.append([code,i+1,*v,*goal,r])
    centers=[];widths=[]
    for zone,(x,y,r) in zip(('TC','SM'),cfg['apses']):
        q,t,err=intrados(arr,(x-x0,y-y0),r)
        q[:2]+=[x0,y0]
        t+=[x0,y0]
        centers.append(q[:2])
        for xx,yy in t:pts.append([code,zone,xx,yy])
        circles.append([code,zone,*q,len(t),err,*((q[:2]@Q+T)*[1,-1])])
        widths.append(q[2])
    c=np.array(centers)
    pos=c@Q+T
    ecart=pos[1,0]-pos[0,0]
    for i in range(len(pix)):
        U,V=align(np.delete(pix,i,0),np.delete(model,i,0))
        test=(c[1]-c[0])@U
        exclus.append([code,i+1,1/np.linalg.norm(U[0]),test[0],np.linalg.norm(pix[i]@U+V-model[i])])
    spread=[row[3] for row in exclus if row[0]==code]
    angles=[]
    for trim in (17,22,27,32):
        ax=np.array([intrados(arr,(x-x0,y-y0),r,trim)[0][:2] for x,y,r in cfg['apses']])
        angles.append(((ax[1]-ax[0])@Q)[0])
    prev=(vals['points'][1][1][0]-vals['points'][0][1][0])/ppm
    measured=(c[1,0]-c[0,0])/ppm
    pairs=[np.linalg.norm(pix[-j-1]-pix[j])/np.linalg.norm(model[-j-1]-model[j]) for j in range(2)]
    calages.append([code,x0,y0,x1,y1,cfg['orientation'],*Q.flat,*T,ppm,px,*pairs,control])
    results.append([code,prev,measured,ecart,ecart-b,control,min(spread),max(spread),min(angles),max(angles),*pos[:,0]])
    out['plans'][code]=dict(roi=cfg['roi'],piles=anchor.tolist(),centres=c.tolist(),rayons=widths,model=pos.tolist(),
        ancien=prev,lecture=measured,local=ecart,ecart=ecart-b,ppm=ppm,local_ppm=px,paires=pairs,residu=control,
        retrait=[min(spread),max(spread)],secteurs=[min(angles),max(angles)],Q=Q.tolist(),T=T.tolist())
    print(code,'centres',np.round(c,1).tolist(),'r',np.round(widths,1),'échelles',np.round([ppm,px,*pairs],3),'axes',np.round(pos[:,0],3),'portées',np.round([prev,measured,ecart],3),'résidu',round(control,3))
print("Variante",out["variant"])
save('Amers.csv','feuille pile u_px v_px rayon_px S_m moins_E_m residu_m',piles)
save('Traces.csv','feuille zone u_px v_px',pts)
save('Intrados.csv','feuille zone u_px v_px rayon_px points residu_px S_local_m E_local_m',circles)
save('Similitudes.csv','feuille gauche haut droite bas horaire_deg Q00 Q01 Q10 Q11 T0 T1 atlas_px_m local_px_m paire18_px_m paire27_px_m residu_m',calages)
save('Retraits.csv','feuille pile_retiree px_m entraxe_m erreur_pile_retiree_m',exclus)
save('Distances.csv','feuille precedent_m courbes_m local_m local_moins_blender_m residu_piles_m retrait_min_m retrait_max_m secteurs_min_m secteurs_max_m S_TC_m S_SM_m',results)
(D/'Mesures.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')

# Estimations de sensibilité à la longueur de la règle et à ses extrémités.
traits=[]
for k,dep,fin,x0,x1 in [('C16',0,50,671,1267),('C16',10,40,796,1158),('G392',0,10,373,508)]:
    dx=out['plans'][k]['lecture']*out['plans'][k]['ppm']
    length=fin-dep
    p=x1-x0
    traits.append([k,dep,fin,x0,x1,p/length,dx*length/p,dx*length/(p+2),dx*length/(p-2)])
save('Regles.csv','feuille debut_m fin_m u_debut u_fin px_m largeur_m minimum_m maximum_m',traits)
