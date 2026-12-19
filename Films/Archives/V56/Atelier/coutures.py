"""Premier contact le long de la normale et sondes verticales au-dessus de la toiture."""
from mesures import *
def tester(etat):
    bati,_,id,mat,infos=batir(etat);r=[]
    for nom,x0,x1,z0,z1,d,d1 in [
        ('Salle',-6.18,5.69,59.61,67.235,2.045,-.92),
        ('Travées',-5.81,4.936,67.24,75.504,1.97,-.91),
        ('Corniche',-5.81,4.93,75.515,76.621,2.05,-.85),
        ('Tour',-10.555,-6.20,59.654,68.98,1.89,-3.51),
        ('Toit',-5.41,4.39,-13.385,-.23,85.4,75.773)]:
        for z in np.arange(z0,z1,.052):
            for u in np.arange(x0,x1,.052):
                if nom=='Toit':
                    h,_,k,t=bati.ray_cast(nef(u,d,z),-vec[1],d-d1)
                else:h,_,k,t=bati.ray_cast(nef(u,z,d),-vec[2],d-d1)
                src='vide' if h is None else infos[str(id[k])][0]
                r.append([nom,round(u,4),round(z,4),None if h is None else round(d-t,4),src])
    return r
def tester_tout(etats):
    resultat={}
    with open('Mesures/coutures.csv','w',newline='')as f:
        w=csv.writer(f)
        w.writerow(['version','partie','u','z_ou_d','d_ou_z','premier_objet'])
        for ver,et in zip(('V55','V56'),etats):
            r=tester(et)
            w.writerows([[ver]+x for x in r])
            resultat[ver]={}
            for zone in ('Salle','Travées','Corniche','Tour','Toit','Total'):
                a=[i for i in r if i[0]==zone or zone=='Total']
                resultat[ver][zone]=dict(rayons=len(a),manques=sum(i[3] is None for i in a),nouveau=sum(i[4].startswith('V56 •')for i in a),photo=sum(i[4]=='Châtelet et logis'for i in a))
                print(ver,zone,resultat[ver][zone])
    (D/'Mesures/coutures.json').write_text(json.dumps(resultat,ensure_ascii=False,indent=2))
if __name__=='__main__':tester_tout(sys.argv[1:]or ['avant','apres'])

