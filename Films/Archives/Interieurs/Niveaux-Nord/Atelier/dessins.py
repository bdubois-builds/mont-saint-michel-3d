from pathlib import Path
import csv,json,gzip,math
import numpy as np
D=Path(__file__).resolve().parents[1]
def charger(n):return json.loads((D/(n+'.json')).read_text())
def liste(n):
    with (D/(n+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def nb(v,p=2):return f'{float(v):.{p}f}'.replace('.',',').replace('-','−')
data=charger('Intersections');R=charger('Reperes');res=charger('Resultats');act=charger('Controle-master')
com=liste('Niveaux');vol=liste('Volées');controle=liste('Controle-seuils');apps=liste('Appuis')
sections={'O':'Merveille ouest','E':'Merveille est','V':'Vestibule','T':'Transept','P':'Promenoir et Aquilon','A':'Trémie','D':'Porte de l’avant-salle'}
with gzip.open(D/'Sondages.csv.gz','rt',encoding='utf-8-sig') as f:
    rows=list(csv.reader(f))[1:]
def point(k):
    # abscisse, X, Y, Z de départ, sol, haut, minimum transversal
    a=np.array([[u[2],*u[4:9]] for u in rows if u[0]==k],float).reshape((-1,5,6))
    if k=='22':
        for frame,j,z,v in act['sondes_22_corrigees']:a[frame-1,4,4]=v
    q=a[:,0,:].copy();q[:,0]-=q[0,0]
    return np.c_[q,(a[:,:,5]-a[:,:,4]).min(axis=1)]
routes={k:point(k) for k in res}
def dxf():
    import ezdxf
    from ezdxf import units
    out=D/'Plans';out.mkdir(exist_ok=True)
    def feuille():
        doc=ezdxf.new('R2010');doc.units=units.M
        for k,c in [('Architecture',7),('Detail',8),('Galerie',35),('Enveloppe',9),('Cote',1),('Titre',5),('Axe',4),('Appui',3),('Sol',3),('Sous_face',9),('Camera',1),('27',5),('22',6),('28',30),('04',3)]:
            doc.layers.add(k,color=c)
        return doc,doc.modelspace()
    def valid(n):
        path=out/(n+'.dxf');doc.saveas(path)
        ver=ezdxf.readfile(path);assert ver.units==6 and not ver.audit().has_errors
        print(n,len(ver.modelspace()))
    def titre(x,y,s,h=.5):
        ms.add_text(s,height=h,dxfattribs={'layer':'Titre'}).set_placement((x,y))
    def ligne(a,k):
        ms.add_lwpolyline(a,dxfattribs={'layer':k})
    for k,title in sections.items():
        doc,ms=feuille()
        for layer,ob,poly in data['dessins'][k]:
            for q in poly:ligne([(-y,z) for y,z in q],layer)
        for z in [61.79,63.99,69.36,70.35,71.05,72.21,78.36,80.08]:
            ligne([(-18,z),(59,z)],'Cote');titre(59.5,z-.08,nb(z),.23)
        titre(-18,109,k+'   '+title+'    X HT = '+nb(data['axes'][k])+' m     Nord à gauche     Abscisse = -Y HT     Z maquette')
        valid('Coupe-'+k)
    doc,ms=feuille()
    for k,A in routes.items():ligne(A[:,1:3],k)
    for k,x in data['axes'].items():ligne([(x,-59),(x,18)],'Axe');titre(x,18.5,k)
    for a in apps:
        p=list(map(float,[a['X_HT'],a['Y_HT']]))
        ms.add_circle(p,.027,dxfattribs={'layer':'Appui'})
    titre(-42,22,'Trajets en plan • HT     Nord projet vers +Y     04 = sondage')
    valid('Trajets')
    for k,A in routes.items():
        doc,ms=feuille()
        for j,L in [(4,'Sol'),(5,'Sous_face'),(3,'Camera')]:
            if k=='04' and j==3:continue
            ligne(A[:,[0,j]],L)
        titre(0,94,'Profil '+k+'    Abscisse développée en plan    Z maquette')
        for t in vol:
            if t['Scene']!=k:continue
            x=A[int(t['Premier_point'])-1,0]
            ligne([(x,60),(x,90)],'Axe');titre(x,90.3,t['Hauteurs_signees'],.3)
        valid('Profil-'+k)
if __name__=='__main__':
    print('Écart maxi',max(abs(float(i['Delta_m'])) for i in apps))
    dxf()

