"""Calepinage du seuil et du délaissé de courtine, sur le talus réel de la scène."""
from taille import *
from courtine import A,U,V
def seuil(lots):
    h=np.load(D/'Mesures/talus.npz')['cotes']
    def z(x,y):
        a,b=(x+105)*10,(y+75)*10;i,j=int(a),int(b)
        p,q=a-i,b-j
        v=h[j:j+2,i:i+2]
        assert v.shape==(2,2) and v.min()>0,(x,y,v)
        return float((1-q)*((1-p)*v[0,0]+p*v[0,1])+q*((1-p)*v[1,0]+p*v[1,1]))
    s=Lot();t=Lot()
    def pave(q):
        l=[(x,y,z(x,y)+.043)for x,y in q]
        a=np.mean(q,axis=0)
        e=R.uniform(.014,.031)
        k=[(x+.021*(a[0]-x),y+.021*(a[1]-y),Z+e)for x,y,Z in l]
        s.anneaux([[(x,y,Z-.195)for x,y,Z in l],l],'mortier')
        t.anneaux([[(x,y,Z-.027)for x,y,Z in l],k],R.choice(['ter4','ter8','ter3','ter6','rive1','rive3','rive2','ter1']))
    # Empierrement latéral. Bornes imposées par la rive des pavés existants.
    for j in range(14):
        def pos(x,y):
            l=2.38+(max(2.52,min(4.606,.125*x+3.162))-2.38)*y
            return A+U*x-V*l
        for a,b in coupe(6.374,min(14.96,15.36-j*.048),.395):
            pave([pos(a,j/14),pos(b,j/14),pos(b,(j+1)/14),pos(a,(j+1)/14)])
    for j in range(9):
        def pos(x,f):
            u=-90.838-.019*(x+71.95)
            v=max(u+.147,-89.79-.948*(x+70.36))
            return (u+(min(v,-88.016)-u)*f,x)
        for a,b in coupe(-72.799,-69.526,.371):
            pave([pos(a,j/9),pos(a,(j+1)/9),pos(b,(j+1)/9),pos(b,j/9)])
    lots.ajouter('Fanils • Assise des raccords de sol',s)
    lots.ajouter('Fanils • Pavés de cour et de courtine',t)

