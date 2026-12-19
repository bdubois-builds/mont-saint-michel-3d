"""Restitution du saillant bas et de la courtine haute traversante.
Les cotes NGF proviennent des deux bandes 21/22. Garde-corps et joints d'après vues 070 et 071."""
import numpy as np, math, bpy
from shapely import Polygon,box,constrained_delaunay_triangles,get_parts,LineString
from emprise import ligne,points,S,N
from tour_boucle import Maille,M_MUR,M_TAILLE,M_COURONNE,M_FER,M_PT,M_PAVE,M_MOELLON
def sol(x,y):return 12.604-.011*(x-135.3)+.0006*(y+34)**2
def hauteur(y):return 13.77-.0043*(y+34)
def crete(y):return float(np.interp(y,[S,-41,-35,-28,N],[17.914,17.81,17.85,17.89,18.212]))
# Nu du parapet estimé sur la limite extérieure des échos de tête.
courbe=np.array([(ligne(-40.73)+.08,-40.73),(134.62,-40.84),(137.50,-41.05),(139.28,-41.27),(140.38,-41.29),
    (141.27,-41.10),(142.16,-40.52),(143.10,-39.44),(143.75,-38.22),(144.20,-36.91),(144.45,-35.61),
    (144.53,-34.16),(144.51,-32.80),(144.32,-31.63),(143.90,-30.31),(143.26,-29.28),(142.40,-28.54),
    (141.11,-27.96),(139.39,-27.54),(137.21,-27.23),(ligne(-26.99)+.05,-26.99)])
def miter(A):
    U=np.diff(A,axis=0);U/=np.linalg.norm(U,axis=1)[:,None]
    V=U[:,[1,0]]*[1,-1];H=V[1:]+V[:-1];H/=np.sum(H*V[:-1],axis=1)[:,None]
    return np.vstack([V[0],H,V[-1]])
def extrusion(m,A,bas,haut,mat):
    def rang(z):
        return [(x,y,z(x,y)if callable(z)else z)for x,y in A]
    m.prisme(rang(bas),rang(haut),mat)
def cadre(A):
    U=miter(A);D=np.r_[0,np.cumsum(np.linalg.norm(np.diff(A,axis=0),axis=1))]
    def p(t,r=0):
        k=max(0,min(len(D)-2,np.searchsorted(D,t)-1));u=(t-D[k])/(D[k+1]-D[k])
        return (1-u)*(A[k]+U[k]*r)+u*(A[k+1]+U[k+1]*r)
    def bande(m,a,b,ri,re,z0,z1,mat):
        L=[a,*[s for s in D if a+.0001<s<b-.0001],b]
        for x,y in zip(L,L[1:]):extrusion(m,[p(x,re),p(y,re),p(y,ri),p(x,ri)],z0,z1,mat)
    return D,p,bande
def valeurs(a,b,pas,jeu=0):
    v=np.linspace(a,b,max(1,round((b-a)/pas))+1)
    return [(x+jeu*.5,y-jeu*.5)for x,y in zip(v,v[1:])]
def appliquer(s,col):
    base=Maille('V41 • Tour Basse • glacis et plateforme')
    f=Maille('V41 • Tour Basse • pierres du fût')
    parapet=Maille('V41 • Tour Basse • parapet et bandeau')
    grille=Maille('V41 • Tour Basse • grilles de protection')
    haut=Maille('V41 • Tour Basse • courtine haute')
    cour=Maille('V41 • Tour Basse • dallage de la terrasse')
    # Les deux extrémités de la courtine traversante sont celles des maçonneries préservées.
    D,p,bande=cadre(np.array(points))
    bande(haut,0,D[-1],-.322,.322,3.8,lambda x,y:crete(y)-.105,M_MUR)
    bande(haut,0,D[-1],-.335,.355,lambda x,y:crete(y)-.135,lambda x,y:crete(y)-.013,M_MOELLON)
    for a,b in valeurs(0,D[-1],.73,.008):
        bande(haut,a,b,-.365,.374,lambda x,y:crete(y)-.105,lambda x,y:crete(y),M_TAILLE)
    # Moellons du parapet à joints croisés.
    rng=np.random.default_rng(614)
    for k in range(5):
        h=.112+k*.217
        for a,b in valeurs(0,D[-1],.43+.03*(k%2),.011):
            for x1,x2 in [(-.338,-.309),(.311,.342)]:
                bande(haut,a,b,x1,x2,lambda x,y:crete(y)-h-.207,lambda x,y:crete(y)-h,M_PT if rng.random()<.32 else M_TAILLE)
    D,p,bande=cadre(courbe)
    # Talus du pied, puis fût avec un léger fruit. Le fond est enterré.
    A=courbe+miter(courbe)*.48;B=courbe-miter(courbe)*.105
    A[[0,-1]]=B[[0,-1]]=courbe[[0,-1]]
    for j in range(len(A)-1):
        for P,Q,za,zb in [(A,A,2.95,6.45),(A,B,6.45,12.28)]:
            base.face([(*P[j],za),(*P[j+1],za),(*Q[j+1],zb),(*Q[j],zb)],M_MUR)
    outline=Polygon([*B,(ligne(-29.45),-29.45),(ligne(-39.45),-39.45)])
    assert outline.is_valid
    for tri in constrained_delaunay_triangles(outline).geoms:
        xy=list(tri.exterior.coords)[:-1]
        base.face([(x,y,2.95)for x,y in xy],M_MUR,vers=(0,0,-1))
        base.face([(x,y,sol(x,y)-.012)for x,y in xy],M_PAVE,vers=(0,0,1))
    # Les pierres de parement suivent les génératrices du fruit sans s'écarter du support.
    for j in range(len(A)-1):
        L=np.linalg.norm(B[j+1]-B[j])
        for h,(z0,z1)in enumerate(valeurs(6.45,12.21,.245,.01)):
            for a,b in valeurs(0,1,(.47 if h%2 else .57)/L,.011/L):
                normal=miter(courbe)[j];dep=rng.uniform(.012,.036)
                def assise(z):
                    Q=A[j:j+2]+(B[j:j+2]-A[j:j+2])*((z-6.45)/5.83)
                    return [(*((1-u)*Q[0]+u*Q[1]+d*normal),z)for u,d in [(a,dep),(b,dep),(b,-.01),(a,-.01)]]
                f.prisme(assise(z0),assise(z1),M_MUR if rng.random()<.72 else M_TAILLE)
    bande(parapet,0,D[-1],-1.08,.015,12.18,12.415,M_MUR)
    for a,b in valeurs(0,D[-1],.69,.006):bande(parapet,a,b,-.99,.145,12.265,12.475,M_COURONNE)
    bande(parapet,0,D[-1],-.89,.015,12.41,12.815,M_MUR)
    # Six intervalles visibles entre les merlons, positionnés par la raréfaction des échos à 13,78 m.
    axe=LineString(courbe)
    from shapely import Point
    entre=[axe.project(Point(*xy)) for xy in [(135.8,-40.81),(140.67,-41.2),(143.91,-37.65),(144.51,-33.16),(142.68,-28.8),(137.83,-27.28)]]
    debut=0
    for j,t in enumerate(entre+[D[-1]+.44]):
        a=t-.44;b=t+.44
        bande(parapet,debut,a,-.89,0,12.812,lambda x,y:hauteur(y)-.09,M_MUR)
        bande(parapet,debut,a,-.92,.025,lambda x,y:hauteur(y)-.10,lambda x,y:hauteur(y)-.012,M_TAILLE)
        for u,v in valeurs(debut,a,.59,.008):
            bande(parapet,u,v,-.94,.04,lambda x,y:hauteur(y)-.09,lambda x,y:hauteur(y),M_COURONNE)
        if j==len(entre):break
        bande(parapet,a,b,-.925,.025,12.81,12.885,M_TAILLE)
        for x in np.linspace(a+.09,b-.09,6):
            bande(grille,x-.011,x+.011,-.57,-.544,12.875,13.665,M_FER)
        for z in [12.93,13.61]:bande(grille,a-.025,b+.025,-.58,-.54,z,z+.034,M_FER)
        debut=b
    # Pavés arrêtés sous le parement, fond de joint continu, joints de 7 mm.
    for j,y in enumerate(np.arange(-41.5,-26.5,.36)):
        for x in np.arange(132.0-.28*(j%2),145,.56):
            q=outline.intersection(box(x+.0035,y+.0035,x+.5565,y+.3565))
            for piece in get_parts(q):
                if piece.geom_type=='Polygon' and piece.area>.0002:
                    extrusion(cour,list(piece.exterior.coords)[:-1],lambda a,b:sol(a,b)-.052,sol,M_PAVE if rng.random()<.8 else M_TAILLE)
    for m in [base,f,parapet,grille,haut,cour]:
        o=m.objet(col);o['source']='Relevé IGN et vues 070/071 • Tour Basse'
        if m in [parapet,haut,cour]:
            b=o.modifiers.new('Adouci de taille','BEVEL');b.width=.0035;b.segments=2
    return dict(emprise=round(outline.area,3),creneaux=entre,longueur_haute=float(np.linalg.norm(np.diff(points,axis=0),axis=1).sum()),faces=sum(len(m.f)for m in [base,f,parapet,grille,haut,cour]))
