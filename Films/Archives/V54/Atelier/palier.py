"""Surface à joints debout visible au pied du retour et lierre du creux du mur."""
from taille import *
from baies import nu
def couverture(bac,agrafes):
    # Pièce basse, de teinte bleutée dans le modèle de 2022. La nature du métal reste hypothétique.
    # La section n'est connue que par sa partie visible et les arêtes du mur voisin.
    def point(s,g,z):
        return sud(-s,g,z)
    def profondeur(x):return -.43-.128*x
    def pente(x,g):return 63.678-.041*x+.058*g
    def bande(lot,a,b,h,H,mat):
        A=profondeur(a);B=profondeur(b)
        # axe de toiture en coordonnées (u,v), sans modifier le sens des faces
        lot.panneau([(-a,A),(-b,B),(-b,2.73),(-a,2.73)],lambda t,v:pente(-t,v)+h,lambda t,v:pente(-t,v)+H,mat,.003)
    bac.vise('plan',sud);agrafes.vise('plan',sud)
    for a,b,m in [(-.02,1.97,4),(1.97,4.931,6),(4.931,7.313,5)]:
        bande(bac,a,b,-.395,-.024,'solin')
        for i in range(m):
            x=a+(b-a)*i/m;y=a+(b-a)*(i+1)/m
            bande(bac,x+.003,y-.003,-.042,0.,R.choice(['zinc','bac','bac']))
            bande(agrafes,x-.014,x+.014,-.034,.043 if i==0 else .024,'solin')
        agrafes.tube((-a,profondeur(a),pente(a,profondeur(a))),(-b,profondeur(b),pente(b,profondeur(b))),.034,'zinc')
    bande(agrafes,7.285,7.348,-.138,.039,'solin')

def feuillage(rameaux,feuilles):
    # Remonter depuis le sol, garder les fentes lisibles.
    rameaux.vise('ouest');feuilles.vise('ouest')
    def feuille(x,z,d,a,taille):
        p=np.array((x,z,d));u=np.array((cos(a),sin(a),R.uniform(-.05,.26)))
        v=np.array((-sin(a),cos(a),R.uniform(-.43,.54)))
        # Feuilles lobées, légère épaisseur pour les deux faces.
        q=[p+taille*(u*i+v*j)for i,j in
            [(0,0),(-.08,-.49),(.36,-.29),(.56,-.46),(.64,-.204),(1.01,0),(.63,.245),(.54,.43),(.33,.32),(-.08,.46)]]
        feuilles.anneaux([q,[e+[0,0,.0038]for e in q]],R.choices(['feu1','feu2','feu3','feu4'],[6,8,4,2])[0])
    for x0,h0,H in [(-4.15,57.,7.),(-4.27,56.8,11.7),(-4.74,56.,7.1),(-5.16,55.25,6.98),(-5.65,55.,6.5),
                    (-6.49,55.,6.8),(-7.6,54.8,7.6),(-8.1,54.8,10.7),(-8.34,54.7,11.28),(-8.65,54.72,8.96),(-8.94,54.5,7.)]:
        x=x0;h=h0;t=R.random()*4.7
        p=np.array([x,h,nu(h)+.052])
        for j in range(int(H/.182)):
            h+=.182;x=x0+.109*sin(t+j*.41)+.087*sin(t+j*.13)
            q=np.array([x,h,nu(h)+.051+.023*sin(t+j*.64)])
            rameaux.tube(p,q,.0155-.008*(h-h0)/H,'chene',6);p=q
            for e in range(R.randint(2,4)):
                a=R.uniform(-.78,.64)+(pi if e%2 else 0)
                b=p+np.array([cos(a),sin(a),R.uniform(.08,.29)])*R.uniform(.043,.232)
                rameaux.tube(q,b,.0051,'feu2',5)
                for m in [-1,0,1]:feuille(*b,a+m*.88,R.uniform(.081,.16))

