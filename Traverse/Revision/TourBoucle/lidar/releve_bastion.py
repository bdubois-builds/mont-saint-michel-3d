"""Relevé du bastion de la tour Boucle sur le LiDAR HD : droites du mur, du parapet (rive intérieure, crête, rive extérieure),
niveaux de la plate-forme, des rives et de la crête, bas du parement en encorbellement. Repère de la maquette."""
import numpy as np, math, json, sys
A=np.load("boucle.npy"); X,Y,Z,C,RN,NR=A.T
B=[(135.90,25.60),(143.45,32.40),(144.45,45.50),(130.90,46.60),(122.40,40.50)]
noms=["sud","est","nord","nord-ouest"]
def droite(u,s,it=6,tol=.12):
    k=np.ones(len(u),bool)
    for _ in range(it):
        if k.sum()<4: break
        b,a=np.polyfit(u[k],s[k],1); r=s-(a+b*u); k=np.abs(r)<max(tol,1.5*np.median(np.abs(r[k])))
    return a,b,int(k.sum()),float(np.sqrt(np.mean(r[k]**2)))
R={"faces":{}}
for i in range(4):
    a_,b_=B[i],B[i+1]; L=math.hypot(b_[0]-a_[0],b_[1]-a_[1]); d=((b_[0]-a_[0])/L,(b_[1]-a_[1])/L); n=(d[1],-d[0])
    u=(X-a_[0])*d[0]+(Y-a_[1])*d[1]; s=(X-a_[0])*n[0]+(Y-a_[1])*n[1]
    u0,u1=(2.8,L-2.8) if i not in (1,2) else ((2.8,L-4.6) if i==1 else (4.6,L-2.8))
    dans=(u>u0)&(u<u1)
    def xy(a,b,uu): ss=a+b*uu; return [round(a_[0]+d[0]*uu+n[0]*ss,3),round(a_[1]+d[1]*uu+n[1]*ss,3)]
    F={}
    m=dans&(Z>8)&(Z<14.5)&(s>-3.6)&(s<1.2); a,b,k,e=droite(u[m],s[m]); F["mur"]=dict(p0=xy(a,b,0),p1=xy(a,b,L),s_moyen=round(a+b*L/2,3),pente=round(b,4),n=k,eqm=round(e,3)); sw=(a,b)
    ub=np.arange(u0,u1,.4); ri=[];re=[];cr=[];zc=[];zi=[];ze=[]
    haut=dans&(Z>19.0)&(s>sw[0]+sw[1]*u-2.2)&(s<sw[0]+sw[1]*u+1.6)
    for q in ub:
        kk=haut&(u>=q)&(u<q+.4)
        if kk.sum()<6: continue
        ss,zz=s[kk],Z[kk]; o=np.argsort(ss)
        ri.append((q+.2,np.percentile(ss,2))); re.append((q+.2,np.percentile(ss,98)))
        j=zz>np.percentile(zz,90); cr.append((q+.2,np.median(ss[j]))); zc.append(np.percentile(zz,97))
        zi.append(np.median(zz[ss<np.percentile(ss,2)+.25])); ze.append(np.median(zz[ss>np.percentile(ss,98)-.25]))
    for nom,L_ in (("rive_interieure",ri),("crete",cr),("rive_exterieure",re)):
        uu,ss=np.array(L_).T; a,b,k,e=droite(uu,ss,tol=.10); F[nom]=dict(p0=xy(a,b,0),p1=xy(a,b,L),s_moyen=round(a+b*L/2,3),pente=round(b,4),n=k,eqm=round(e,3))
    F["z_crete"]=round(float(np.median(zc)),2); F["z_rive_interieure"]=round(float(np.median(zi)),2); F["z_rive_exterieure"]=round(float(np.median(ze)),2)
    # plate-forme : sol entre la rive intérieure et 1,2 m en dedans
    sri=F["rive_interieure"]["s_moyen"]; m=dans&(s<sri-.25)&(s>sri-1.3)&(Z<18.6)&(Z>17.2); F["z_plateforme"]=round(float(np.median(Z[m])),2); F["n_plateforme"]=int(m.sum())
    # parement en encorbellement : échos entre le mur et la rive extérieure, sous 19 m
    sre=F["rive_exterieure"]["s_moyen"]; swm=F["mur"]["s_moyen"]
    m=dans&(s>swm+.30)&(s<sre+.15)&(Z>14.5)&(Z<19.0); zz=np.sort(Z[m])
    F["parement_n"]=int(m.sum()); F["parement_z"]=[round(float(np.percentile(zz,p)),2) for p in (1,5,25,50)] if len(zz)>5 else None
    F["parement_s_median"]=round(float(np.median(s[m&(Z>17)&(Z<18.8)])),3) if (m&(Z>17)&(Z<18.8)).sum()>3 else None
    m=dans&(s>swm-.25)&(s<swm+.25)&(Z>14.5)&(Z<17.5); F["mur_z_max_sous_corbeaux"]=round(float(np.percentile(Z[m],98)),2) if m.sum()>3 else None
    m=dans&(s>sre+.6)&(s<sre+2.5)&(Z<9); F["z_pied"]=round(float(np.median(Z[m])),2)
    F["epaisseur_en_tete"]=round(sre-sri,2); F["encorbellement"]=round((F["parement_s_median"] or sre)-swm,2)
    R["faces"][noms[i]]=F
    print(f"\n== {noms[i]} : mur s={swm:+.2f} (n={F['mur']['n']}, eqm {F['mur']['eqm']}) | rive int. {sri:+.2f} | crête {F['crete']['s_moyen']:+.2f} | rive ext. {sre:+.2f} | parement {F['parement_s_median']}")
    print(f"   niveaux : plate-forme {F['z_plateforme']} | rive int. {F['z_rive_interieure']} | crête {F['z_crete']} | rive ext. {F['z_rive_exterieure']} | bas du parement (P1,P5,P25,P50) {F['parement_z']} | mur vu jusqu'à {F['mur_z_max_sous_corbeaux']} | pied {F['z_pied']}")
    print(f"   épaisseur en tête {F['epaisseur_en_tete']} | encorbellement {F['encorbellement']}")
json.dump(R,open("releve_bastion.json","w"),ensure_ascii=False,indent=1)
