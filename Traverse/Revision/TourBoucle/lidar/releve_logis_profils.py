import numpy as np, math, json
A=np.load("boucle.npy"); X,Y,Z,C,RN,NR=A.T
F=json.load(open("faitage.json")); et=np.array([-F["dx"],-F["dy"]]); ew=np.array([-et[1],et[0]])   # t vers le nord-est (croupe), w vers le nord-ouest
O=np.array([127.67,32.25])      # origine provisoire : bout sud-ouest du faîtage
t=(X-O[0])*et[0]+(Y-O[1])*et[1]; w=(X-O[0])*ew[0]+(Y-O[1])*ew[1]
m=(t>-2.5)&(t<14)&(np.abs(w)<8)&(Z>19.0)
print("axes : t",et.round(4),"w",ew.round(4))
print("\nprofil en travers (t de 1 à 7 m) : w | n | z médian | z max   — puis pente locale")
prev=None
for w0 in np.arange(-7,7.01,.5):
    k=m&(t>1)&(t<7)&(w>=w0)&(w<w0+.5)&(Z>20.0)
    if k.sum()<3: print(f" {w0:+5.1f}  {k.sum():3d}"); prev=None; continue
    zm=np.median(Z[k]); print(f" {w0:+5.1f}  {k.sum():3d}  {zm:6.2f}  {Z[k].max():6.2f}" + (f"   pente {(zm-prev)/.5:+.2f}" if prev is not None else "")); prev=zm
print("\nprofil en long sur le faîtage (|w|<0,4) : t | n | z max | z médian")
for t0 in np.arange(-2.5,13.01,.5):
    k=m&(np.abs(w)<.4)&(t>=t0)&(t<t0+.5)
    print(f" {t0:+5.1f}  {k.sum():3d}  " + (f"{Z[k].max():6.2f}  {np.median(Z[k]):6.2f}" if k.sum() else ""))
print("\nrives : pour chaque tranche de t, w min et w max des échos > 20,4 m, et leur altitude la plus basse de chaque côté")
for t0 in np.arange(-2.0,13.01,1.0):
    k=m&(t>=t0)&(t<t0+1.0)&(Z>20.4)
    if k.sum()<5: print(f" {t0:+5.1f}  {k.sum():3d}"); continue
    ww,zz=w[k],Z[k]; a=ww<np.percentile(ww,3)+.3; b=ww>np.percentile(ww,97)-.3
    print(f" {t0:+5.1f}  {k.sum():4d}  w de {np.percentile(ww,1):+.2f} à {np.percentile(ww,99):+.2f}   z rive SE {np.percentile(zz[a],10):.2f}   z rive NO {np.percentile(zz[b],10):.2f}   zmax {zz.max():.2f}")
np.save("logis_tw.npy",np.column_stack([t[m],w[m],Z[m],X[m],Y[m]]))
