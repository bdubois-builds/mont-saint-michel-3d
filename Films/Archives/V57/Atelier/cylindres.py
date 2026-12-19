"""Deux volumes cylindriques existants sous la frondaison du flanc sud."""
from taille import *
from degager import array,pts
# Centres et rayons dérivés des deux polygones à 16 côtés du modèle antérieur.
emprises=[(46.83268,-43.98602,2.12627,43.62),(49.24768,-48.07630,2.12678,44.03)]
def anciens(o):
    x,y,z=pts(o).T
    m=array(o.data.polygons,'material_index')
    return (x>44.61)&(x<51.464)&(y>-50.31)&(y<-41.78)&np.isin(m,[5,7])&(z<=50.2)
def cylindres(lots):
    assise=Lot();lit=Lot();toit=Lot()
    for x,y,r,z in emprises:
        def P(a,s):return x+s*cos(a),y+s*sin(a)
        def forme(anneaux,m):
            toit.anneaux([[(*P(a,s),t) for a in np.arange(96)*pi/48]for s,t in anneaux],m)
        forme([(r-.033,5.),(r-.033,z-.30)],'mortier')
        def pierre(o,A,B,r,R,z,Z,m):
            o.panneau([P(A,r),P(A,R),P(B,R),P(B,r)],z,Z,m,.004,.006)
        for i in range(29):
            t,h=np.linspace(36.52,z-.327,30)[i:i+2]
            for a,b in coupe(0,2*pi*r,.48):
                phi=(i*.42641)%pi
                pierre(assise,a/r+phi+.002,b/r+phi-.002,r-.099,r+R.uniform(-.004,.004),t+.005,h-.005,ton())
        # Très légère pente, centre au-dessus de la médiane du nuage de toit.
        forme([(r+.011,z-.359),(r+.068,z-.268),(r+.072,z-.134),(r+.046,z-.115),
               (r-.066,z-.094),(r-.331,z-.055),(r*.68,z+.003),(r*.33,z+.052),(.138,z+.074)],'ter7')
        for a,b in coupe(0,2*pi*r,.562):
            pierre(lit,a/r+.002,b/r-.002,r-.146,r+.073,z-.302,z-.147,rive())
        forme([(.243,z+.051),(.193,z+.076)],'ter6')
    for n,o in [('Fûts',assise),('Bandeaux',lit),('Calottes et blocage',toit)]:
        lots.ajouter('Jardin sud • '+n,o)
