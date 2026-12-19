"""Insérer les grilles de cotes et le nuage de points dans le lecteur local."""
from secteur import *
from base64 import b64encode
data=np.load(D/'plans.npz')
def chaine(a):
    return b64encode(np.array(a,dtype='<u2').tobytes()).decode('ascii')
def relief(nom):
    Z=np.nan_to_num(data[nom],nan=0.)
    return chaine(np.rint(Z*100))
x,y,z,c,num,b=laser()
k=(x>=41)&(x<56)&(y>=12)&(y<32)&(num==1)
P=np.rint(np.column_stack([x[k]*100,y[k]*100,z[k]*100,b[k]]))
s=(D/'Atelier/lecteur.html').read_text()
for nom,T in [('GRILLE_42',relief('avant')),('GRILLE_43',relief('apres')),('POINTS_IGN',chaine(P))]:
    assert s.count(nom)==1
    s=s.replace(nom,T)
(D/'Coupes.html').write_text(s)
