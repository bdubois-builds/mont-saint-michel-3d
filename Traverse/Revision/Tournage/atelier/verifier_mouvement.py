"""Analyse des trajectoires originales en excluant les coupes de montage."""
import csv,json,sys
import numpy as np
from pathlib import Path

def angle(a,b):
    a=np.array(a,dtype=float)
    b=np.array(b,dtype=float)
    dot=np.sum(a*b,axis=-1)/np.sqrt(np.sum(a*a,axis=-1)*np.sum(b*b,axis=-1))
    return np.degrees(2*np.arccos(np.minimum(1.,np.abs(dot))))

def mesurer(data):
    raccords=[]
    resultats=[]
    for k,v in data.items():
        x=np.array([q['eye'] for q in v])
        r=np.array([q['rotation'] for q in v])
        e=np.array([q['expo'] for q in v])
        l=np.array([q['lens'] for q in v])
        assert np.all(np.isfinite([*x.flat,*r.flat,*e,*l]))
        assert np.max(np.abs(np.linalg.norm(r,axis=1)-1))<1e-5
        assert np.min(l)>0
        assert all(q['image']==i+v[0]['image'] for i,q in enumerate(v))
        movement=np.linalg.norm(np.diff(x,axis=0),axis=1)
        rot=angle(r[:-1],r[1:])
        exposure=np.abs(np.diff(e))
        lens=np.abs(np.diff(l))
        calcul=dict(plan=k,debut=v[0]['image'],fin=v[-1]['image'],distance_m=round(float(movement.sum()),4),
            focale_min_mm=round(float(l.min()),4),focale_max_mm=round(float(l.max()),4),
            expo_min_IL=round(float(e.min()),4),expo_max_IL=round(float(e.max()),4))
        for label,val in [('pas_m',movement),('rotation_deg',rot),('expo_IL',exposure),('focale_mm',lens)]:
            calcul[label+'_max']=round(float(val.max()),6)
            calcul[label+'_image']=int(np.argmax(val))+v[0]['image']+1 if val.max()>0 else None
        resultats.append(calcul)
        if v[0]['image']>1:
            q=data[k[:2]+f'{int(k[2:])-1:02d}'][-1]
            raccords.append(dict(vers=k,image=v[0]['image'],distance_m=round(float(np.linalg.norm(x[0]-q['eye'])),4),
              rotation_deg=round(float(angle(r[0],q['rotation'])),4),
              expo_IL=round(float(e[0]-q['expo']),4),focale_mm=round(float(l[0]-q['lens']),4)))
    return resultats,raccords
if __name__=='__main__':
    p=Path(sys.argv[1]);data=json.loads(p.read_text())
    resultats,raccords=mesurer(data)
    for k,rows in [('mouvement',resultats),('coupes',raccords)]:
        with (p.parent/(k+'.csv')).open('w') as f:
            w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
            w.writeheader()
            w.writerows(rows)
