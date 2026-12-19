"""Tester les coutures du parement face à la baie, à pas constant sur un rectangle commun."""
from mesures import *
def tester(et):
    b,obj,mt,infos,sol=batir(et)
    # Rayons vers l'est, ni le terrain ni les feuillages ne peuvent fermer une brèche.
    rows=[]
    for j in range(204):
        z=58.527+.1*j
        ligne=[]
        for i in range(157):
            v=-10.548+.05*i
            a=np.asarray(nef(70.,v,z))
            d=np.asarray(nef(62.,v,z))-a
            hit,_,j0,l=b.ray_cast(a,d/np.linalg.norm(d),8.257)
            u=None if hit is None else round(float(repere(hit)[0]),4)
            src='vide' if hit is None else infos[str(obj[j0])][0]
            ligne.append([round(v,4),round(z,4),u,src])
        rows.extend(ligne)
    return rows
resultat={}
with open('Mesures/coutures.csv','w',newline='')as f:
    w=csv.writer(f)
    w.writerow(['version','v','z_ngf','u','premier_objet'])
    for ver,et in [('V53','avant'),('V54','apres')]:
        r=tester(et)
        w.writerows([[ver]+x for x in r])
        resultat[ver]=dict(rayons=len(r),manques=sum(i[2] is None for i in r),nouveau=sum(i[3].startswith('V54 •') for i in r),photo=sum(i[3]=='Tribunes et bâtiments monastiques'for i in r))
        print(ver,resultat[ver])
(D/'Mesures/coutures.json').write_text(json.dumps(resultat,ensure_ascii=False,indent=2))

