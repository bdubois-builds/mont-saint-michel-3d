"""Localiser les écarts d'altitude persistants sur les plages visibles de la couverture."""
from pathlib import Path
import numpy as np,json,csv
from collections import Counter
def toiture(n):
    # Seuls les premiers retours classés « bâtiment » contribuent au contrôle vertical.
    A=np.load('ign.npz')
    L=A['feat']
    choix=(L[:,0]==6)&(L[:,1]==1)
    x,y,z=A['xyz'][choix].astype(float).T*.01
    src=L[choix,2]
    etat=json.load(open(n+'.json'))
    Q=np.load(n+'.npz')
    R=Q['r'][0]
    assert np.allclose(R[2],[0,0,1,0],atol=1.e-6)
    h=Q['d'][0]
    idx=Q['ids'][0]
    u,v=np.rint(R[:2,:2]@np.asarray([x,y])+R[:2,3,None]).astype(int)
    m=(u>=1)&(u<h.shape[1]-1)&(v>=1)&(v<h.shape[0]-1)
    x,y,z,u,v,src=[p[m]for p in (x,y,z,u,v,src)]
    alt=h[v,u];id0=idx[v,u]//4096
    ok=(alt>8)&(z>8)&(id0>0)
    for i in [-1,0,1]:
        for j in [-1,0,1]:
            ok&=(abs(h[v+i,u+j]-alt)<.52)&(idx[v+i,u+j]//4096==id0)
    x,y,z,alt,src,id0=[p[ok]for p in (x,y,z,alt,src,id0)]
    # Un échantillon par carré de 50 cm et par bande pour limiter les biais de densité.
    ix=np.floor(x*2).astype('i');iy=np.floor(y*2).astype('i')
    code=(ix+512)*4096+(iy+512)*4+src-21
    val=alt-z
    tri=np.lexsort((val,code))
    b,k=np.unique(code[tri],return_counts=True)
    t=tri[np.cumsum(k)-k//2-1]
    # Sauvegarder le groupe qui a motivé le relevé. Les deux états seront comparés sur ces mêmes points.
    if n=='avant':
        j=t[(ix[t]//10==-10)&(iy[t]//10==-3)]
        assert len(j)==106
        np.savetxt('Mesures/alerte.csv',np.c_[x[j],y[j],z[j],src[j]],header='x,y,z,bande',comments='',fmt='%.4f',delimiter=',')
    cellules=(ix[t]//10+50)*100+(iy[t]//10+50)
    tri=np.argsort(cellules)
    rows=[]
    for bloc in np.split(tri,np.cumsum(np.unique(cellules,return_counts=True)[1])[:-1]):
        I=t[bloc]
        a,b=[I[src[I]==j]for j in (21,22)]
        if min(len(a),len(b))<15:continue
        ma,mb=np.median(val[a]),np.median(val[b])
        if abs(ma-mb)>.25 or np.quantile(val[I],.75)-np.quantile(val[I],.25)>.65:continue
        labels=[etat[j][0]for j in id0[I]]
        nom,k=Counter(labels).most_common(1)[0]
        if k<.58*len(I):continue
        d=np.median(val[I])
        rows.append((int(5*(ix[I[0]]//10)),int(5*(iy[I[0]]//10)),round(float(np.median(z[I])),2),
                     nom,len(a),len(b),round(float(ma),2),round(float(mb),2),round(float(d),2)))
    rows.sort(key=lambda r:-abs(r[-1]))
    with open('Mesures/toits-'+n+'.csv','w')as f:
        w=csv.writer(f)
        w.writerow(['x_min','y_min','z_ign_median','objet_majoritaire','cases_21','cases_22','med_21_m','med_22_m','modele_moins_ign_m'])
        w.writerows(rows)
    print(n,len(rows),rows[:4])
if __name__=='__main__':
    for v in ['avant','apres']:toiture(v)
