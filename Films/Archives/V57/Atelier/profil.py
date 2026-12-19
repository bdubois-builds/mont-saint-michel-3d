"""Sélection pour les épreuves et les travellings.
Même union des surfaces cadrées sur V56 et V57. Les arbres très proches peuvent être
occultés pour le diagnostic du bâti. Pas de changement dans les fichiers de restitution."""
from vues import *
import numpy as np
from itertools import product
from visibles import lentille
def visibles(cles,etape):
    fichiers=[D/'Mesures'/('visibles-'+p+'.json') for p in ('avant','apres')]
    lectures=[json.loads(f.read_text())for f in fichiers]
    dist=cles[0].startswith('Vol0')or cles[0]in ('Arrivee','Panorama','Survol')
    details=cles[0] in ('Jumeaux','Bosquet','Palier','Comble','Terrasse','Loggia','Hauteurs','Angle','Calotte','Tete','Rue3','Rue5','Rue7','GrandeRue','RueHaute','Pans','Rue3','Lancettes','Rayon','Pres','Bases')
    tronc={}
    for cl in cles:
        for d in lectures:
            for n,(a,b)in d.get(cl,{}).items():
                A,B=tronc.get(n,(0,0))
                tronc[n]=(max(a,A),max(b,B))
    def garder(n,p,q):
        if dist:
            if q>500000 and any(m in n for m in ['Pavés des venelles','Moellons • Murets','Marches • pierres']):return False
            return q<7300 or p>55 or n.startswith(('V57 •','V56 •','Archange'))
        return q<26000 or p>2 or n.startswith(('V57 •','V56 •'))
    tous={n for n,(p,q)in tronc.items() if garder(n,p,q)}
    print('Triangles estimés',sum(tronc[n][1]for n in tous),len(tous),flush=True)
    if details:return tous
    arbres=json.loads((D/'Mesures'/('arbres-'+etape+'.json')).read_text())
    # Écarter les boîtes englobantes entièrement masquées, mesure prise
    # sur les projections disponibles dans le dossier de calcul.
    zf=D/('cadres-'+etape+'.npz');Z={}
    if zf.exists():
        with np.load(zf)as e: Z=dict(zip(e['cles'],e['z']))
    c=np.array(list(product((0.,1.),repeat=3)))
    naturels=set()
    for cl in cles:
        r=lentille(cl);h=512*.5*min(vues[cl][0],1/vues[cl][0])
        for n,obj,nt,a,b in arbres:
            if n in naturels:continue
            v=np.array(a)+np.subtract(b,a)*c
            if dist and v[:,1].min()>26.:continue
            t=v@r[:,:3].T+r[:,3]
            if t[:,2].max()<=0:continue
            if t[:,2].min()>0:
                uv=t[:,:2]/t[:,2,None]+256.
                x,y=uv.min(0);X,Y=uv.max(0)
                if x>508 or X<4 or y>256+h or Y<256-h:continue
                if cl in Z:
                    # Le tampon de visibilité conserve l'inverse de la profondeur.
                    q=Z[cl][max(0,int(y)-1):int(Y)+2,max(0,int(x)-1):int(X)+2]
                    if q.size and q.min()>1./t[:,2].min(): continue
            naturels.add(n)
    print('Parents',len(naturels),flush=True)
    return tous|naturels
