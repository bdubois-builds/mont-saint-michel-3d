"""Passages entre Hôtes, crypte et réfectoire, en coordonnées mondiales du Mont."""
from pathlib import Path
import numpy as np
from crypte_lien import h,c,ih,ic,ZH,AH,AC
WD=Path(__file__).resolve().parent
with np.load(next(p for p in (WD/'crypte.npz', WD.parent/'crypte.npz') if p.exists())) as data:
 heights=data['height'];x0=float(data['x']);y0=float(data['y']);d=float(data['d'])
def sol(x,y,z):
 a,b,t=ih(x,y,z)
 i,j=round((a-x0)/d),round((b-y0)/d)
 if 0<=j<heights.shape[1] and 0<=i<heights.shape[2]:
  for k in [0,1]:
   l=int(heights[k,j,i])*.001
   if l>9.1 or abs(t-l)>.202:continue
   if k and b>=-1.88:name="Réfectoire"
   elif b>=-1.38 and l<1.:name="Salle des Hôtes"
   elif b>-8.451:name="Escalier des Hôtes"
   elif ic(x,y,z)[1]>12.419 and b> -14.15:name="Passage des cryptes"
   else:name="Crypte des Gros Piliers"
   return ZH+l,name
CHEMIN=[h(19.11,.55,9),h(19.11,-4.64,9),h(23.63,-4.64,9),h(29.875,-4.64,5.55),h(30.83,-4.64,5.55),h(30.83,-7.38,5.55),h(29.83,-7.38,5.55),h(24.186,-7.38,2.44),h(23.11,-7.38,2.44),h(23.11,-4.88,2.44),h(23.11,.34),h(23.11,1.53),h(31.79,1.53),h(20.40,1.53),h(20.40,.312),h(20.40,-4.88,2.44),h(20.40,-8.94,2.44),c(5.50,12.92),c(5.50,8.35),c(5.50,2.50),c(10.63,2.1),c(10.63,.0)]
if __name__=='__main__':
 length=0
 for order in [CHEMIN,CHEMIN[::-1]]:
  z=order[0][2]
  for a,b in zip(order,order[1:]):
   l=np.linalg.norm(np.array(a)-b)
   length+=l
   for x,y,ref in np.linspace(a,b,int(l/.034)+1):
    hit=sol(x,y,z)
    assert hit is not None,(a,b,(x,y,z),ih(x,y,z),ic(x,y,z))
    z,n=hit
    assert abs(z-ref)<.265,(n,x,y,z,ref)
 print("Parcours des Hôtes et de la crypte, aller et retour",round(length,2),"m")
