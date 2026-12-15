"""Parcours calme de la salle des Hôtes. Coordonnées de la Merveille en mètres."""
from math import atan2,hypot
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent/'cameras'))
from final import position,axe
plans=[
    ('Les deux vaisseaux',96,(22.6,1.30,1.41),(26.1,1.62,1.66),(44,3.87,3.86),20.8,.46),
    ('Le chapiteau',84,(34.04,1.72,3.86),(35.12,1.16,4.15),(36.272,3.47,4.69),48,.50),
    ('La lumière du verre',84,(45.56,2.43,1.93),(44.27,2.53,2.08),(43.43,-1.50,2.49),22.2,.31),
    ('Le retour sous les ogives',96,(43.2,5.58,1.53),(40.1,5.94,1.89),(29.6,3.18,5.28),19.3,.42)]
def poses():
    out=[]
    for j,(name,n,a,b,but,f,e) in enumerate(plans):
        for i in range(n):
            t=i/(n-1)
            u=.70*t+.30*t*t*(3-2*t)
            x,y,z=(i+(k-i)*u for i,k in zip(a,b))
            dx,dy,dz=but[0]-x,but[1]-y,but[2]-z
            q=axe(atan2(dy,dx),atan2(dz,hypot(dx,dy)))
            out.append(dict(frame=len(out),eye=position(x,y,z,69.36),rotation=q,lens=f,
                shift_y=0,expo=e,near=.035,shot='ogives',plan=name,focus=hypot(dx,dy,dz)))
    return out
if __name__=='__main__':
    Path('salle.json').write_text(json.dumps(poses(),ensure_ascii=False,indent=1))
