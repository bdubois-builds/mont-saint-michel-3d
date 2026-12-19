"""Recherche des paires de murets dans le premier retour vertical, à 10 cm.
Séparer les doublons probables des deux vraies rives d’une circulation étroite.
"""
import numpy as np,json,csv,sys,re
from collections import Counter
from scipy import ndimage as ndi
from altitude import tableau,base
def rechercher(nom):
    p=np.load(nom+'-z.npz')
    n=json.load(open(nom+'.json'))
    # Les objets qui ne sont visibles qu'en dessous d’une toiture échappent à ce test.
    motif=r'muret|^murs? • |courtines? • |garde.corps|parapet|mur de|chaperons|couronnements? du|crénelage|pierre[s]? des retours|tablettes|soutènement|claustras|lisse|rives? du jardin|murs? du jardin|murs? du parvis|terrasses et garde'
    objets=np.array([bool(re.search(motif,x[0],re.I)) for x in n])
    z=p['z'];i=p['i']>>12
    murs=objets[i]&(z>=6.25)
    ys=[];xs=[];cols=[];paires=[];deltas=[];fiches=[]
    for trans in [False,True]:
        h=(z.T if trans else z);masque=murs.T if trans else murs
        ids=i.T if trans else i
        for j,m in enumerate(masque):
            k=np.flatnonzero(m[1:]!=m[:-1])
            if len(k)<2:continue
            for l,r in zip(k,k[1:]):
                if not m[l] or r-l<2 or r-l>10:continue
                # Une variation de profondeur seule ne démontre pas un doublon.
                a=h[j,l];b=h[j,r+1]
                if abs(a-b)>2.75 or min(a,b)-h[j,l+1:r+1].min()<.224:continue
                if not m[max(0,l-1)] or not m[min(len(m)-1,r+2)]:continue
                p1=(l+r+1)//2
                y,x=(p1,j)if trans else(j,p1)
                ys.append(y);xs.append(x);cols.append((r-l)*.1);deltas.append(abs(a-b))
                x0,x1=l-p1,r+1-p1
                fiches.append([int(y),int(x),int(trans),round((r-l)*.1,2),[-int(x1),-int(x0)] if trans else [int(x0),int(x1)]])
                paires.append(tuple(sorted([n[ids[j,l]][0],n[ids[j,r+1]][0]])))
    ys=np.array(ys);xs=np.array(xs);cols=np.array(cols);deltas=np.array(deltas)
    # Grouper les milieux distants de 50 cm au plus sur la grille.
    milieu=np.zeros_like(murs);milieu[ys,xs]=True
    L,N=ndi.label(ndi.maximum_filter(milieu,size=5),np.ones((3,3)))
    gr=L[ys,xs];lignes=[]
    for k in range(1,N+1):
        sl=gr==k
        if sl.sum()<16:continue
        x=(xs[sl]+.5)/10-182;y=175-(ys[sl]+.5)/10
        ab=np.c_[x-x.mean(),y-y.mean()]
        U,S,V=np.linalg.svd(ab,full_matrices=False)
        p,q=(ab@V.T).T;l=np.ptp(p)
        if l<2. or sl.sum()<l*5. or S[1]>S[0]*.415:continue
        noms=Counter(paires[t]for t in np.flatnonzero(sl))
        a,b=noms.most_common(1)[0][0]
        ids=np.flatnonzero(sl)
        score=np.hypot(*ab.T)+1.5*abs(cols[sl]-np.median(cols[sl]))+.35*abs(deltas[sl]-np.median(deltas[sl]))
        score+=np.array([200.*(paires[i]!=(a,b)) for i in ids])
        temoin=fiches[ids[np.argmin(score)]]
        lignes.append([round(x.mean(),2),round(y.mean(),2),round(l,2),round(float(np.median(cols[sl])),2),round(float(np.median(deltas[sl])),2),int(sl.sum()),a,b,temoin])
    lignes.sort(key=lambda x:-x[2])
    t=[l.pop() for l in lignes]
    if nom=='apres':(base/'temoins.json').write_text(json.dumps(t))
    tableau('paralleles-'+nom+'.csv','x,y,portee_m,intervalle_projete_m,difference_z_m,coupes,a,b',lignes)
    print(nom,len(lignes),'groupes à vérifier sur plan')
if __name__=='__main__':
    for nom in sys.argv[1:]:rechercher(nom)

