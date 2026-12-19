"""Chercher des jours accidentels sur la façade et ses deux abouts."""
from mesures import *
def tester(et):
    bati,_,id,mat,infos=batir(et)
    lignes=[]
    # Même enveloppe en V54 et V55. Les rayons s'arrêtent avant les espaces intérieurs.
    for nom,xa,za,nx,nz in [('Mur',-44.828,63.226,263,258),('Piédroit',-31.658,61.029,20,368),('Loge',-44.826,76.221,65,151)]:
        for j in range(nz):
            z=za+j*.05
            for i in range(nx):
                x=xa+i*.05
                hit,_,k,_=bati.ray_cast((x,-26.9,z),(0,1.,0),12.416 if nom=='Loge' else 9.916)
                d=None if hit is None else round(-hit.y,4)
                src='vide' if hit is None else infos[str(id[k])][0]
                lignes.append([nom,round(x,4),round(z,4),d,src])
    # Tir transversal dans le creux visible depuis la baie et non derrière la face V48.
    for j in range(139):
        z=70.834+.038*j
        for i in range(58):
            d=19.572+.034*i
            hit,_,k,_=bati.ray_cast((-32.63,-d,z),(1.,0,0),2.4)
            src='vide' if hit is None else infos[str(id[k])][0]
            lignes.append(['Retour',None if hit is None else round(hit.x,4),round(z,4),round(d,4) if hit is not None else None,src])
    return lignes
def tester_tout(etats):
    resultat={}
    with open('Mesures/coutures.csv','w',newline='')as f:
        w=csv.writer(f)
        w.writerow(['version','partie','x_nef','z_ngf','profondeur_sud','premier_objet'])
        for ver,et in zip(('V54','V55'),etats):
            r=tester(et)
            w.writerows([[ver]+x for x in r])
            resultat[ver]={}
            for zone in ('Mur','Piédroit','Loge','Retour','Total'):
                a=[i for i in r if i[0]==zone or zone=='Total']
                resultat[ver][zone]=dict(rayons=len(a),manques=sum(i[3] is None for i in a),nouveau=sum(i[4].startswith('V55 •')for i in a),photo=sum(i[4]=='Tribunes et bâtiments monastiques'for i in a))
                print(ver,zone,resultat[ver][zone])
    (D/'Mesures/coutures.json').write_text(json.dumps(resultat,ensure_ascii=False,indent=2))
if __name__=='__main__':tester_tout(sys.argv[1:]or ['avant','apres'])

