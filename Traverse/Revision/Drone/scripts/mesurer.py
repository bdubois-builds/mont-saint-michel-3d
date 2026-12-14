"""Indicateurs d'affichage en 8 bits, calculés sur les régions projetées de la maquette."""
import numpy as np
from PIL import Image
from album import R,D,lire,egal,enregistrer,sha

def signal(px):
    y=px@np.array([.2126,.7152,.0722])
    p=np.percentile(y,[5,50,95,99])
    return dict(moyenne=round(float(y.mean()),2),p05_p50_p95_p99=np.round(p,2).tolist(),
                minimum=int(px.min()),maximum=int(px.max()),presque_blancs=int(np.sum(np.min(px,axis=1)>=235)))
def contrechamps():
    epreuves={}
    for k in ('BaiesOuest','CloitreNord','Preau','RondPoint','Triforium','P044','P045'):
        a,b=[R/repertoire/(k+'.png') for repertoire in ('avant','apres')]
        assert egal(lire(a.with_suffix('.json')),lire(b.with_suffix('.json')))
        x,y=[np.asarray(Image.open(p))@np.array([.2126,.7152,.0722]) for p in (a,b)]
        delta=np.abs(x-y)
        epreuves[k]=dict(moyenne_avant=round(float(x.mean()),2),moyenne_apres=round(float(y.mean()),2),
                          ecart_absolu_moyen=round(float(delta.mean()),2),
                          ecart_absolu_p95=round(float(np.percentile(delta,95)),2))
    return epreuves

def mesurer():
    v=lire(D/'projection-verre.json')['vues']
    soleil=lire(R/'eclairage/soleil.json')
    r={}
    for k,donnees in v.items():
        a=R/'apres'/(k+'.png');b=R/'eclairage'/a.name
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
    couleur={}
    for n in ('avant','mesures/etape','apres'):
        x=np.asarray(Image.open(R/n/'09-chevet.png'))
        couleur[n]=dict(ecoincon=np.round(x[39:76,299:332].mean((0,1)),2).tolist(),
                        arc=np.round(x[105:185,259:277].mean((0,1)),2).tolist())
    enregistrer(D/'lumiere.json',dict(soleil=soleil,verre=r,chevet=couleur,contrechamps=contrechamps()))
if __name__=='__main__':mesurer()
