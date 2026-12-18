import numpy as np, math, json
T=np.load("logis_tw.npy"); t,w,z,x,y=T.T
toit=(z>20.6)
def droite(u,s,tol=.12):
    k=np.ones(len(u),bool)
    for _ in range(6):
        b,a=np.polyfit(u[k],s[k],1); r=s-(a+b*u); k=np.abs(r)<max(tol,1.5*np.median(np.abs(r[k])))
    return a,b,int(k.sum())
print("pignon sud-ouest : t minimal des échos de toiture par tranche de w")
ws=[];ts=[]
for w0 in np.arange(-5.5,5.6,.5):
    k=toit&(w>=w0)&(w<w0+.5)&(t<4)
    if k.sum()>5: ws.append(w0+.25); ts.append(np.percentile(t[k],1.5)); print(f"  w {w0+.25:+.2f}  t_min {ts[-1]:+.2f}  z là {np.median(z[k&(t<ts[-1]+.3)]):.2f}")
a,b,n=droite(np.array(ws),np.array(ts)); print(f"  → pignon : t = {a:+.3f} {b:+.4f}·w  (n={n})  soit t={a+b*5.4:+.2f} au nord-ouest (w=+5,4) et t={a-b*5.4:+.2f} au sud-est")
print("croupe : rives par tranche de t")
tt=[];wn=[];wsd=[]
for t0 in np.arange(9.0,14.6,.25):
    k=toit&(t>=t0)&(t<t0+.25)
    if k.sum()>4: tt.append(t0+.125); wn.append(np.percentile(w[k],98.5)); wsd.append(np.percentile(w[k],1.5)); print(f"  t {t0+.125:5.2f}  w de {wsd[-1]:+.2f} à {wn[-1]:+.2f}  n={k.sum()}")
tt,wn,wsd=map(np.array,(tt,wn,wsd)); k=(tt>11.2)&(tt<13.6)
aN,bN,_=droite(tt[k],wn[k]); aS,bS,_=droite(tt[k],wsd[k]); print(f"  pan nord : w = {aN:+.2f} {bN:+.3f}·t ; pan sud : w = {aS:+.2f} {bS:+.3f}·t")
k=toit&(np.abs(w)<1.5); print("  fin de la croupe d'axe : t max",round(np.percentile(t[k],99.5),2))
for wl,nom in ((5.62,"nord-ouest"),(-5.62,"sud-est")):
    print(f"  le pan coupé {nom} quitte le long pan à t = {( (wl if wl>0 else wl) - (aN if wl>0 else aS))/(bN if wl>0 else bS):.2f}")
# souches : échos au-dessus du toit théorique
zr=28.30
def surf(t_,w_):
    aw=np.abs(w_); zz=np.where(aw<4.3, zr-1.43*aw, zr-1.43*4.3-1.02*(aw-4.3))
    d=np.maximum(0,t_-8.7); zc=np.where(d<4.2, zr-1.36*d, zr-1.36*4.2-1.0*(d-4.2))
    return np.minimum(zz,zc)
res=z-surf(t,w); k=(res>.45)&(z>21.5)
P=np.column_stack([t[k],w[k],z[k],x[k],y[k]]); print("\néchos à plus de 0,45 m au-dessus du toit théorique :",len(P))
# regroupement simple par grille de 0,6 m
from collections import defaultdict
G=defaultdict(list)
for p in P: G[(round(p[0]/.7),round(p[1]/.7))].append(p)
vus=set(); gr=[]
for c in list(G):
    if c in vus: continue
    pile=[c]; vus.add(c); tas=[]
    while pile:
        q=pile.pop(); tas+=G[q]
        for dq in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
            r=(q[0]+dq[0],q[1]+dq[1])
            if r in G and r not in vus: vus.add(r); pile.append(r)
    gr.append(np.array(tas))
for g in sorted(gr,key=lambda g:-len(g)):
    if len(g)<6: continue
    print(f"  amas n={len(g):3d}  t {g[:,0].min():+.2f}…{g[:,0].max():+.2f}  w {g[:,1].min():+.2f}…{g[:,1].max():+.2f}  z {g[:,2].min():.2f}…{g[:,2].max():.2f} (P95 {np.percentile(g[:,2],95):.2f})  centre XY ({g[:,3].mean():.2f},{g[:,4].mean():.2f})")
