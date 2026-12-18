import numpy as np, math, json
A=np.load("boucle.npy"); X,Y,Z,C,RN,NR=A.T
R=json.load(open("releve_bastion.json"))["faces"]
def inter(f,g):
    (x1,y1),(x2,y2)=f["p0"],f["p1"]; (x3,y3),(x4,y4)=g["p0"],g["p1"]
    den=(x1-x2)*(y3-y4)-(y1-y2)*(x3-x4); a=x1*y2-y1*x2; b=x3*y4-y3*x4
    return ((a*(x3-x4)-(x1-x2)*b)/den,(a*(y3-y4)-(y1-y2)*b)/den)
ordre=["sud","est","nord","nord-ouest"]
for cle in ("mur","rive_exterieure","rive_interieure","crete"):
    try: print(cle,[tuple(round(v,2) for v in inter(R[ordre[i]][cle],R[ordre[i+1]][cle])) for i in range(3)], "extrémités",R["sud"][cle]["p0"],R["nord-ouest"][cle]["p1"])
    except Exception as e: print(cle,"?",e)
for n in ordre:
    f=R[n]["mur"]; print(n,"direction du mur (°)",round(math.degrees(math.atan2(f["p1"][1]-f["p0"][1],f["p1"][0]-f["p0"][0])),2))
# guérite : repère de l'angle NE des rives extérieures ; X vers l'ouest le long de la face nord, Y vers le sud le long de la face est
Aext=inter(R["est"]["rive_exterieure"],R["nord"]["rive_exterieure"]); print("angle NE des rives extérieures",[round(v,2) for v in Aext])
fn,fe=R["nord"]["rive_exterieure"],R["est"]["rive_exterieure"]
eo=np.array([fn["p1"][0]-fn["p0"][0],fn["p1"][1]-fn["p0"][1]]); eo/=np.linalg.norm(eo)
es=-np.array([fe["p1"][0]-fe["p0"][0],fe["p1"][1]-fe["p0"][1]]); es/=np.linalg.norm(es)
print("eo",eo.round(3),"es",es.round(3),"angle",round(math.degrees(math.acos(float(eo@es))),2))
gx=(X-Aext[0])*eo[0]+(Y-Aext[1])*eo[1]; gy=(X-Aext[0])*es[0]+(Y-Aext[1])*es[1]
m=(gx>-1)&(gx<6.5)&(gy>-1)&(gy<6.5)
print("\ncarte de la guérite : altitude max par case de 0,25 m (X vers l'ouest →, Y vers le sud ↓), en dm au-dessus de 17,93")
xs=np.arange(-0.5,5.01,.25); ys=np.arange(-0.5,5.01,.25)
print("      "+" ".join(f"{x:4.1f}" for x in xs[:-1]))
for j in range(len(ys)-1):
    row=[]
    for i in range(len(xs)-1):
        k=m&(gx>=xs[i])&(gx<xs[i+1])&(gy>=ys[j])&(gy<ys[j+1])
        row.append(f"{(Z[k].max()-17.93)*10:4.0f}" if k.any() and Z[k].max()>10 else ("   ." if not k.any() else "  ~~"))
    print(f"{ys[j]:5.2f} "+" ".join(row))
