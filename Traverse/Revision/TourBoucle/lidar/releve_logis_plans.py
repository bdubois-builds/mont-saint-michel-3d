import numpy as np, math, json
rng=np.random.default_rng(3)
A=np.load("boucle.npy"); X,Y,Z,C,RN,NR=A.T
R=json.load(open("releve_bastion.json"))["faces"]
# intérieur du bastion : en dedans des quatre rives intérieures (0,25 m de garde)
m=np.ones(len(X),bool)
for n in ("sud","est","nord","nord-ouest"):
    (x0,y0),(x1,y1)=R[n]["rive_interieure"]["p0"],R[n]["rive_interieure"]["p1"]; L=math.hypot(x1-x0,y1-y0); d=((x1-x0)/L,(y1-y0)/L); nn=(d[1],-d[0])
    m&=((X-x0)*nn[0]+(Y-y0)*nn[1])<-.25
m&=(X>122)&(Y<46.5)
T=A[m&(Z>20.2)]; print("échos du logis au-dessus de 20,2 m :",len(T),"classes",dict(zip(*np.unique(T[:,3].astype(int),return_counts=True))))
P=T[:,:3].astype(float)
plans=[]; reste=np.ones(len(P),bool)
for it in range(6):
    Q=P[reste]; best=None
    if len(Q)<60: break
    for _ in range(1500):
        i=rng.choice(len(Q),3,replace=False); a,b,c=Q[i]; nrm=np.cross(b-a,c-a); l=np.linalg.norm(nrm)
        if l<1e-6: continue
        nrm/=l
        if abs(nrm[2])<.3 or abs(nrm[2])>.97: continue
        dist=np.abs((Q-a)@nrm); k=dist<.07
        if best is None or k.sum()>best[0]: best=(k.sum(),nrm,a)
    n0,nrm,a=best; k=np.abs((P-a)@nrm)<.09; k&=reste
    # ajustement moindres carrés z = ax+by+c
    M=np.column_stack([P[k,0],P[k,1],np.ones(k.sum())]); co,*_=np.linalg.lstsq(M,P[k,2],rcond=None)
    k=(np.abs(P@np.array([co[0],co[1],-1])+co[2])/math.sqrt(co[0]**2+co[1]**2+1)<.08)&reste
    M=np.column_stack([P[k,0],P[k,1],np.ones(k.sum())]); co,*_=np.linalg.lstsq(M,P[k,2],rcond=None)
    pente=math.hypot(co[0],co[1]); az=math.degrees(math.atan2(-co[1],-co[0]))   # direction de descente
    cx,cy=P[k,0].mean(),P[k,1].mean()
    plans.append(dict(a=co[0],b=co[1],c=co[2],n=int(k.sum()),pente=pente,deg=math.degrees(math.atan(pente)),descend_vers=az,centre=(cx,cy),zmin=float(P[k,2].min()),zmax=float(P[k,2].max())))
    print(f"plan {it}: n={k.sum():5d} pente {pente:.3f} ({math.degrees(math.atan(pente)):.1f}°) descend vers {az:7.1f}° centre ({cx:.1f},{cy:.1f}) z {P[k,2].min():.2f}–{P[k,2].max():.2f}")
    reste&=~k
print("hors plans :",reste.sum(),"dont au-dessus de 24 m :",(reste&(P[:,2]>24)).sum())
np.save("logis_reste.npy",P[reste]); json.dump(plans,open("plans_logis.json","w"),indent=1)
# faîtage : intersection des deux grands versants
g=sorted(plans,key=lambda p:-p["n"])[:2]; a1,b1,c1=g[0]["a"],g[0]["b"],g[0]["c"]; a2,b2,c2=g[1]["a"],g[1]["b"],g[1]["c"]
# (a1-a2)x+(b1-b2)y+(c1-c2)=0
dx,dy=(b1-b2),-(a1-a2); l=math.hypot(dx,dy); dx,dy=dx/l,dy/l
x0=-(c1-c2)*(a1-a2)/((a1-a2)**2+(b1-b2)**2); y0=-(c1-c2)*(b1-b2)/((a1-a2)**2+(b1-b2)**2)
t=(P[:,0]-x0)*dx+(P[:,1]-y0)*dy; zr=lambda tt:a1*(x0+dx*tt)+b1*(y0+dy*tt)+c1
print(f"faîtage : direction ({dx:.3f},{dy:.3f}) soit {math.degrees(math.atan2(dy,dx)):.1f}°, passe par ({x0:.2f},{y0:.2f}), altitude {zr(0):.2f} → pente du faîtage {a1*dx+b1*dy:+.4f}")
hauts=P[:,2]>zr(t)-0.35; print("  étendue le long du faîtage des échos à moins de 0,35 m sous lui : t de",round(t[hauts].min(),2),"à",round(t[hauts].max(),2),
      "→",[round(x0+dx*t[hauts].min(),2),round(y0+dy*t[hauts].min(),2)],[round(x0+dx*t[hauts].max(),2),round(y0+dy*t[hauts].max(),2)])
json.dump(dict(x0=x0,y0=y0,dx=dx,dy=dy,z=zr(0)),open("faitage.json","w"))
