"""Comparer les lignes de foulée aux coupes historiques par différences de niveaux."""
from appuis import *
import hashlib
def save(n,field,values):
    with (d/(n+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(field.split(','));w.writerows(values)
r=json.loads((d/'Reperes.json').read_text())
sources=json.loads((d/'Controle-master.json').read_text())
obj=json.loads((d/'Objets.json').read_text())
rows=lit();inconnus=[i for i in rows if not all(i)]
assert len(rows)==80005 and not inconnus
vols=[];audit={};mar=[];seuils=[];axes={}
kinds={'27':['Retour haut','Retour bas','Descente aux Hôtes','Montée au bas-chœur','Vers Saint-Martin','Sortie de Saint-Martin','Vers le palier haut','Descente à la Roue','Vers Saint-Étienne','Accès à la galerie','Degré latéral','Pied du grand degré','Premier repos','Volée centrale','Promenoir','Vestibule bas','Vestibule haut','Vers les Chevaliers','Vis occidentale','Accès au cellier'],
       '22':['Trémie de l’Aquilon','Volée médiane','Volée basse','Galerie 7'],'04':['Entrée au cloître'],'28':[]}
diffs={(i,j):z for i,j,u,z in sources['sondes_22_corrigees']}
for k in kinds:
    sub=[i for i in rows if i[0]==k]
    A=np.array([r[2:9] for r in sub],dtype='d').reshape(-1,5,7)
    # abscisse, décalage, X, Y, Z optique (ou de départ), Z sol, Z sous-face
    if k=='22':
        for (i,j),u in diffs.items():
            a=A[i-1];a[a[:,1]==j,5]=u
    axes[k]=A
    Z=A[:,:,5];haut=A[:,:,6]-Z
    imin=np.argmin(haut);ip,jp=np.unravel_index(imin,haut.shape)
    q=A[:,0,0]
    march=np.diff(Z,axis=0)
    sel=np.where(np.abs(march[:,0])>.065)[0]+1
    if k=='22':sel=sel[sel>1391] # sept volées communes à la scène 27
    # La vis forme une seule volée, même si le premier intervalle prend 20 images.
    div=np.flatnonzero((np.diff(sel)>22)|(np.sign(march[sel[:-1]-1,0])!=np.sign(march[sel[1:]-1,0])))+1
    groupes=np.split(sel,div) if len(sel) else []
    assert len(groupes)==len(kinds[k]),(k,[i[0] for i in groupes])
    audit[k]=dict(n=len(Z),d=round(q[-1]-q[0],3),minimum=round(float(haut.min()),5),point=int(ip+1),decalage=A[ip,jp,1],
        dessous=obj[sub[imin][-1]],xy=A[ip,jp,2:4].tolist(),hauteurs=(abs(march)>.065).sum(0).tolist(),
        libre_Z=round(float((A[:,:,4]-Z).min()),4),pas_max=round(float(np.diff(q).max()),5),
        libres_axe=[round(float(haut[:,0].min()),4),round(float(haut[:,0].max()),4)])
    for name,xs in zip(kinds[k],groupes):
        i,j=xs[0],xs[-1]
        dz=lambda iz:round(float(np.median(Z[iz-2:iz+3,:3])),4)
        low,high=dz(i-6),dz(j+6)
        n=len(xs)*int(np.sign(high-low))
        # Les cinq lignes doivent donner le même compte sur chaque volée.
        coups=march[i-5:j+5]
        # Un nez biseauté peut provoquer deux sauts de même sens à deux images consécutives.
        def compte(delta):
            u=np.flatnonzero(abs(delta)>.065)
            if len(u)!=abs(n):print(name,u,delta[u])
            return len(u)-np.sum((np.diff(u)==1)&(delta[u[:-1]]*delta[u[1:]]>0))
        nombre=np.array([compte(delta) for delta in coups.T])
        assert np.all(nombre==abs(n)),(k,name,n,nombre)
        mags=[np.sign(march[x-1,0]) for x in xs]
        assert np.all(np.sign(n)==np.array(mags))
        vols.append([k,name,i+1,j+1,n,low,high,round(high-low,4),round(1000*(high-low)/n,1),round(q[j]-q[i],3),round(float(haut[i-4:j+5].min()),4)])
        for a,x in enumerate(xs):
            mar.append([k,name,a+1,x+1,q[x],*A[x,0,2:4],round(float(march[x-1,0]),5),sub[x*5][-2],sub[(x-1)*5][-2]])
    print(k,audit[k])
assert len(mar)==265 and len(vols)==25
for nom,data in r['raccords'].items():
    k='28' if nom=='PM-TC' else '22' if nom in ('PM-AQ','AQ-G7') else '27'
    F=axes[k][:,0]
    for i,pt in enumerate(data['seuils']):
        distances=np.linalg.norm(F[:,2:4]-pt[:2],axis=1)
        e=np.argmin(distances**2+(F[:,5]-pt[2])**2)
        seuils.append([nom,i+1,*np.round(pt,4),k,e+1,round(distances[e],4),round(F[e,5],4),round(F[e,5]-pt[2],4)])
save('Volées','Scene,Volée,Premier_point,Dernier_point,Hauteurs_signees,Depart_m,Arrivee_m,Variation_m,Moyenne_mm,Du_premier_au_dernier_nez_m,Hauteur_libre_min_m',vols)
save('Marches','Scene,Volée,Numero,Point,Distance_m,X_HT,Y_HT,Saut_central_brut_m,Objet_aval_trajet,Objet_amont_trajet',mar)
save('Seuils','Raccord,Rang,X_HT,Y_HT,Z_prevu,Scene,Point_proche,Ecart_XY_m,Sol_proche_m,Ecart_Z_m',seuils)
(d/'Resultats.json').write_text(json.dumps(audit,ensure_ascii=False,indent=1,default=float))
# État modélisé. Les cotes servent à comparer les niveaux finis et écartent l'usure et les joints.
cotes=dict(AQ=63.99,PM=70.35,CH=70.35,TC=70.35,SM=71.05,MV=72.21,AU=61.79,CL=61.79,CO=78.36,RF=78.36,HT=69.36,BC=71.80,GP=71.81)
# Uniquement des écarts pris sur UN même document à la fois.
comparaisons=[
('C31',1719,1441,43.1,'AQ','PM','Aquilon — promenoir'),
('C59',1249,1186,34.9,'CH','MV','Chevaliers — palier intérieur'),
('C58',1309,1227,34.5,'HT','BC','Hôtes — palier du bas-chœur'),
('T478',1330,1308,323/30,'CH','MV','Chevaliers — palier intermédiaire *'),
('T478',1330,1303,323/30,'CH','TC','Chevaliers — sol nord *'),
('T478',1330,1311,323/30,'CH','SM','Chevaliers — sol sud *'),
('T478',1311,1303,323/30,'SM','TC','Sol sud — sol nord *'),
('C58',1572,1309,34.5,'AU','HT','Aumônerie — Hôtes'),
('C58',1309,985,34.5,'HT','RF','Hôtes — réfectoire'),
('G134E',2734,2231,68.2,'AU','HT','Aumônerie — Hôtes'),
('G134E',2231,1611,68.2,'HT','RF','Hôtes — réfectoire'),
('C59',1553,1249,34.9,'CL','CH','Cellier — Chevaliers'),
('C59',1249,975,34.9,'CH','CO','Chevaliers — cloître'),
('G134O',2799,2208,68.2,'CL','CH','Cellier — Chevaliers'),
('G134O',2208,1641,68.2,'CH','CO','Chevaliers — cloître')]
N=[]
for name,u,v,p,a,b,desc in comparaisons:
    dZ=cotes[b]-cotes[a];y=(u-v)/p
    N.append([name,desc,a,b,u,v,round(p,6),*np.round([y,dZ,y-dZ,4/p],4)])
save('Niveaux','Coupe,Intervalle,De,Vers,Ligne_depart,Ligne_arrivee,Pixels_par_metre,Dessin_m,Modele_m,Dessin_moins_modele_m,Sensibilite_m',N)
print('Total',len(mar),len(seuils),len(N))
print('Cotes hors échantillon proche',sum(1 for i in seuils if i[7]>.15))

