"""Lecture des deux passages dans la scène complète, matériaux et modificateurs évalués."""
from controles import sous_ensemble
from repere import *
from niveaux import *
from trace import A0,A1,A2,A3,G0,G1,G2
import csv,json
def parcours(s):
    cast=sous_ensemble(s,[-68,-30,78.1],[-23,13,83.7])
    resultat={};points=[]
    def profil(k,start,end,fixes,inverse,ordre):
        directions=np.linspace(start,end,round(abs(start-end)*100)+1)
        tabl=[];ecarts=[];bloques=[]
        for w in fixes:
            lignes=[]
            for j,t in enumerate(directions):
                u,v=(w,t)if inverse else(t,w)
                x,y=monde([u,v])
                nom,z=cast((x,y,80.66),(0,0,-1),3.)
                assert z>78.4,(k,w,t,nom,z)
                haut,_=cast((x,y,z+.023),(0,0,1),2.03)
                if haut!='vide':bloques.append((round(u,3),round(v,3),haut))
                points.append([k,w,round(t,3),round(x,4),round(y,4),round(z,4),nom,haut])
                lignes.append(z)
            d=np.diff(lignes)
            if len(ordre):
                groups=np.flatnonzero(d>.085)
                print(k,w,'ruptures',[(round(float(directions[j]),3),round(float(d[j]),3))for j in groups])
                assert len(groups)==len(ordre)
                assert min(d[groups])>.105 and max(d[groups])<.185
                err=np.abs(directions[groups]-np.asarray(ordre))
                assert max(err)<.038
                ecarts+=list(d[groups])
            assert d.min()>-.052
            tabl.append(lignes)
        assert not bloques,(k,bloques[:6],len(bloques))
        resultat[k]=dict(profils=len(fixes),stations=len(directions)*len(fixes),longueur_m=round(abs(end-start),3),
            hauteurs_m=[round(float(d),4)for d in ecarts],obstacles=len(bloques),ressauts=len(ordre),
            variations_transversales_max_m=round(float(np.ptp(tabl,axis=0).max()),4))
    profil('Portail',31.3,1.3,[-1.77,-1.16,-.55,.06,.67],False,[G0,G1,G2])
    profil('Merveille',4.8,16.8,[23.17,23.43,23.69,23.95,24.21],True,[A0,A1,A2,A3])
    profil('Vers le passage nord',27.5,23.69,[4.97,5.4,5.83],False,[])
    profil('Seuil sud',-7.6,-9.735,[13.72,14.02,14.31],True,[-9.56])
    with open(D/'Mesures/marche.csv','w',newline='')as f:
        w=csv.writer(f);w.writerow(['parcours','profil_m','station_m','x','y','z','appui','obstacle']);w.writerows(points)
    (D/'Mesures/parcours.json').write_text(json.dumps(resultat,ensure_ascii=False,indent=2))
    print('Profils contrôlés',len(points))

