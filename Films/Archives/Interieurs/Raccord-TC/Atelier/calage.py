"""Comparer les pointés de colonne. Jamais de déformation de la maquette ni d'ajustement sur la colonne."""
import numpy as np,json,math,csv
from pathlib import Path
D=Path(__file__).resolve().parents[1]
TC=D.parent/'Trente-Cierges'
AT=TC/'Matrices-Atlas.json'
pts={'D148':[(1534.8,4104.94),(1536.67,3956.79),(1538.34,3816.43),(1540.09,3657.94),(1541.42,3501.18),(1532.56,3110.39)],
     'C16':[(773.21,1501.27),(774.22,1445.88),(773.18,1387.37),None,(777.22,1265.59),(771.20,1111.91)],
     'G392':[(753.89,1617.08),(754.71,1550.53),(755.47,1485.70),(757.39,1415.98),(756.88,1347.46),(753.58,1186.53)]}
HT=np.array([(-35.535,-21.265),(-30.855,-20.465),(-26.365,-19.7),(-21.32,-18.84),(-16.37,-18.)])
col=np.array([.16,.11])
a=.162
R=np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]])
def local(x):return (x+[2.12,16.33])@R
def stats():
    sources=json.loads(AT.read_text());m=local(HT)
    assert np.linalg.norm(m[-1]-[-14.332,.6554])<.01 # PR5 de l’atlas est arrondi au centimètre.
    result={};lignes=[];n=np.linalg.norm
    for k,marks in pts.items():
        ind=[i for i,p in enumerate(marks[:-1]) if p]
        q=np.asarray([marks[i] for i in ind]+marks[-1:])
        mat=np.array(sources[k]['vers_HT'])
        w=local(np.c_[q,np.ones(len(q))]@mat)
        obs=w[:-1];c=w[-1]
        ref=m[ind];dd=ref-obs
        t=dd.mean(0);corr=c+t
        loo=dd-np.array([np.delete(dd,i,axis=0).mean(0) for i in range(len(dd))])
        # Similitude sur la seule file pour tester la sensibilité à l'échelle.
        z=lambda p:p[...,0]+1j*p[...,1]
        u,v=z(obs-obs.mean(0)),z(ref-ref.mean(0))
        b=np.vdot(u,v)/np.vdot(u,u)
        s=z(c-obs.mean(0))*b+z(ref.mean(0))
        sim=np.array([s.real,s.imag])
        for i,j in enumerate(ind+[5]):
            mode='PR'+str(j+1) if j<5 else 'Colonne'
            f=m[j] if j<5 else col
            lignes.append([k,mode,*q[i],*np.round(np.r_[f,w[i],w[i]+t,n(w[i]-f),n(w[i]+t-f)],4),round(n(loo[i]),4) if j<5 else ''])
        result[k]=dict(n=len(ind),brut=c,decalage=t,corrige=corr,similitude=sim,delta_brut=n(c-col),
             delta_local=n(corr-col),delta_sim=n(sim-col),ech=abs(b),angle=np.angle(b)*180/math.pi,
             rms=np.sqrt((loo**2).sum()/len(dd)),maxi=max(n(loo,axis=1)),portee=n(c-obs[-1]),portee_PR_TC=n(col-m[-1]))
    return result,lignes
def produire():
    res,l=stats()
    with (D/'Pointes.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('Feuille,Point,u_px,v_px,modele_X,modele_Y,atlas_X,atlas_Y,local_X,local_Y,ecart_atlas_m,ecart_local_m,ecart_retrait_m'.split(','));w.writerows(l)
    arr=json.loads(json.dumps(res,default=lambda p:p.tolist()))
    j={k:{s:np.round(v,4).tolist() for s,v in o.items()} for k,o in arr.items()}
    (D/'Calage.json').write_text(json.dumps(j,indent=1,ensure_ascii=False))
    print(j)
if __name__=='__main__':produire()
