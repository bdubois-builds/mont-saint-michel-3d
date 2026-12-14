"""Indicateurs d'affichage en 8 bits, calculés sur les régions projetées de la maquette."""
import numpy as np
from PIL import Image
from album import R,D,lire,egal,enregistrer,sha

def signal(px):
    y=px@np.array([.2126,.7152,.0722])
    p=np.percentile(y,[5,50,95,99])
    return dict(moyenne=round(float(y.mean()),2),p05_p50_p95_p99=np.round(p,2).tolist(),
                minimum=int(px.min()),maximum=int(px.max()),presque_blancs=int(np.sum(np.min(px,axis=1)>=235)))
def mesurer():
    v=lire(D/'projection-verre.json')['vues']
    soleil=lire(D/'soleil.json')
    r={}
    for k,donnees in v.items():
        a=R/'apres'/(k+'.png');b=R/'soleil'/a.name
        assert egal(lire(a.with_suffix('.json')),lire(b.with_suffix('.json')))
        result=r[k]=dict(pixels=donnees['pixels'],panneaux=len(donnees['polygones']))
        for label,f in (('maquette',a),('nord_est',b)):
            im=Image.open(f)
            assert list(im.size)==donnees['taille'] and im.mode=='RGB'
            p=np.asarray(im)
            px=np.concatenate([p[y,x:t]for y,x,t in donnees['lignes']])
            assert len(px)==donnees['pixels']
            result[label]=dict(sha256=sha(f),**signal(px))
        print(k,result['pixels'],result['panneaux'],[(result[q]['p05_p50_p95_p99'],result[q]['presque_blancs']) for q in ('maquette','nord_est')])
    enregistrer(D/'lumiere.json',dict(soleil=soleil,verre=r))
if __name__=='__main__':mesurer()
