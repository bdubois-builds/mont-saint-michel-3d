import csv
"""Contrôle d'une translation latérale à hauteur d'épaule, le couloir étant maintenu en place."""
from axes import *
from section import coupe
from calage import lire,ecrire,table
def portes():
    out={};tab=[]
    for k,x,y,z in [('TC',-4.82,-14.28,71.85),('SM',4.3,9.23,73.04)]:
        # Coordonnée horizontale de la coupe = sud. Sondage des deux tableaux.
        lines=[];hits=[]
        for i,n,_,*r in R:
            if (k=='TC' and n.startswith(('TC • Deux travées','TC • Dallage de pierre','TC • Parois du passage','TC • Seuils'))) or (k=='SM' and n.startswith(('CR • SM •','SM • Retours','SM • Claveaux','CR • Parements • coude'))):
                v,t=geo(i);v[:,1]*=-1
                L=coupe(v,t,0,x,(1,2),(y-2.65,z-2.2,y+2.65,z+3.4))
                if L:lines.append([n,L])
                for a in L:
                    for (s,h),(u,g) in zip(a,a[1:]):
                        if min(h,g)<=z<max(h,g):hits.append([s+(u-s)*(z-h)/(g-h),n])
        l=max(r for r in hits if r[0]<y);d=min(r for r in hits if r[0]>y)
        print(k,x,z,l,d,d[0]-l[0])
        out[k]=dict(E=x,S=y,Z=z,gauche=l,droite=d,traits=lines,ecarts={})
        for line in list(csv.reader((p/'Pointes.csv').open(encoding='utf-8-sig')))[1:]:
            if line[1]!='Abside '+k:continue
            for mode,i in [('local',-1),('atlas',-2)]:
                ds=float(line[i]);over=d[0]-l[0]-abs(ds)
                tab.append([k,x,z,round(l[0],4),round(d[0],4),line[0],mode,ds,round(max(0,over),4),round(max(0,-over),4)])
                if mode=='local':out[k]['ecarts'][line[0]]=ds
    table('Raccords.csv',['Branche','Est','Z','Bord_N_en_S','Bord_S_en_S','Document','Ancrage','Decalage_S','Recouvrement_m','Separation_m'],tab)
    ecrire('Portes.json',out)
if __name__=='__main__':portes()
