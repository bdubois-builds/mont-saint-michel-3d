"""Statistiques sur les PNG après AgX. Luminance codée relative, sans interprétation physique."""
from pathlib import Path
import csv,json
from PIL import Image
import numpy as np

R=Path(__file__).resolve().parents[1]
def analyser(nom):
    mesures={}
    for f in sorted((R/nom).glob('*.png')):
        x=np.asarray(Image.open(f).convert('RGB')).astype(float)
        y=x@np.array([.2126,.7152,.0722])
        p=json.loads(f.with_suffix('.json').read_text())
        result=dict(cadre=f.stem,image=p.get('image',''),IL=round(p['expo'],4),
            P05=round(float(np.percentile(y,5)),1),mediane=round(float(np.median(y)),1),P95=round(float(np.percentile(y,95)),1),
            gris_moyen=round(float(y.mean()),1),noirs_pct=round(100*float((y<=10).mean()),4),
            blancs_pct=round(100*float((y>=249).mean()),4),
            magenta_pixels=int(((x[:,:,0]>220)&(x[:,:,1]<50)&(x[:,:,2]>220)).sum()))
        mesures[f.stem]=result
    if mesures:
        with (R/'mesures'/(nom+'.csv')).open('w') as s:
            c=csv.DictWriter(s,fieldnames=list(result),lineterminator='\n')
            c.writeheader()
            c.writerows(mesures.values())
    return mesures
if __name__=='__main__':
    for k in ['avant','apres','details-avant','details-apres','mouvement']:analyser(k)
