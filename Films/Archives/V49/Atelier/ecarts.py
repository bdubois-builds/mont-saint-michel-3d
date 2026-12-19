"""Même population XY sur les deux atlas de la scène complète, sans sélection selon l'écart."""
import numpy as np,json,csv
from pathlib import Path
from collections import Counter
from profils import *
def interieur(f,x,y):
    # 30 à 50 cm de réserve aux rives, contre-pignons et petits ouvrages sur l'égout.
    if f is C:return (x>.56)&(x<4.39)&(abs(y)<1.94)
    if f is R:return (x>1.97)&(x<36.)&(abs(y)<5.55)
    return (x> -5.90)&(x<2.36)&(y>13.55)&(y<19.35)
def grille(p):
    A=np.load('ign.npz');q=A['feat'];sel=(q[:,0]==6)&(q[:,1]==1)
    b=q[sel,2];X,Y,Z=A['xyz'][sel].astype(float).T*.01
    x,y=p.local(X,Y);sel=interieur(p,x,y)
    x,y,X,Y,Z,b=[k[sel]for k in (x,y,X,Y,Z,b)]
    # Retour le plus proche du centre de chaque maille par bande.
    u,v=X*2,Y*2
    code=(np.floor(u).astype(int)+400)*8192+np.floor(v).astype(int)*4+b-21
    q=np.lexsort(((u%1-.5)**2+(v%1-.5)**2,code))
    j=q[np.unique(code[q],return_index=True)[1]]
    return [k[j]for k in (x,y,X,Y,Z,b)]
def mesure(n):
    A=np.load(n+'.npz');F=A['r'][0];Z=A['d'][0];I=A['ids'][0]
    assert np.allclose(F[2],[0,0,1,0],atol=1.e-6)
    labels=json.load(open(n+'.json'))
    return Z,I,F,labels
def rayon(m,X,Y):
    Z,I,F,l=m
    u,v=np.rint(F[:2,:2]@np.asarray([X,Y])+F[:2,3,None]).astype(int)
    return Z[v,u].astype(float),[l[c//4096][0]for c in I[v,u]]
def bilan(e):
    return [round(float(x),4)for x in (np.median(e),np.median(abs(e)),np.quantile(abs(e),.90),np.max(abs(e)))]
if __name__=='__main__':
    avant=mesure('avant');apres=mesure('apres');d={};rows=[]
    for nom,p in SITES:
        x,y,X,Y,Z,b=grille(p);A,U=rayon(avant,X,Y);B,V=rayon(apres,X,Y)
        assert min(B)>8
        T=dict()
        for label,sel in [('ensemble',b>0),('21',b==21),('22',b==22)]:
            T[label]={'n':int(sel.sum()),'avant':bilan((A-Z)[sel]),'apres':bilan((B-Z)[sel])}
        T['avant_objets']=Counter(U);T['apres_objets']=Counter(V)
        for i in range(len(Z)):
            rows.append([nom,int(b[i]),*[round(float(w[i]),4)for w in (X,Y,Z,x,y,A,B,A-Z,B-Z)],U[i],V[i]])
        print(nom,T['ensemble'],T['apres_objets']);d[nom]=T
    with open('Mesures/points.csv','w',newline='')as f:
        t=csv.writer(f);t.writerow('secteur bande x y z_lidar u_local v_local z_avant z_apres erreur_avant erreur_apres objet_avant objet_apres'.split());t.writerows(rows)
    Path('Mesures/ecarts.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')

