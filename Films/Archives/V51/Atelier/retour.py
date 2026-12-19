"""Retour de l'élévation vers la baie de l'orgue et fin du pignon ouest."""
from infirmeries import *
def bras(mur):
    # Adapter les pierres de la baie à la verrière existante, dont les pièces de plomb
    # et le réseau intérieur sont déjà en place. Ici x du panneau augmente vers le sud.
    centre=17.061
    origine=-18.
    prof=.787/.735
    jour(mur,mur,Lot(),origine,origine+(13.34-centre)/prof,origine+(20.144-centre)/prof)
    def proj(t):
        x,z,d=t
        s=(d-vitre(x))/(profondeur(x)-vitre(x))
        # Dans ce repère le nu de l'ancien bras est à -5,72.
        return -(5.338+.467*s),87.448+(z-91.47)*(.784 if z<94.871 else 1.07)-(0 if z<94.871 else .286*3.401),centre+(x-origine)*prof
    mur.v=[proj(w)for w in mur.v]
    k=len(mur.v)
    for l,h,n in ((83.117,87.317,16),(91.563,92.595,4)):
        mur.bloc(13.58,20.135,l,h,5.336,5.786,'mortier')
        for i in range(n):
            z=l+(h-l)*i/n
            mur.rang(13.58,20.135,z,z+(h-l)/n,5.771,5.801,.526)
    # Petits ressauts de la base, contre le massif de l'escalier.
    mur.rang(13.52,20.283,83.524,83.752,5.685,6.078,.82,rive)
    mur.rang(13.52,20.283,83.736,83.866,5.685,5.993,.735)
    for x,h in ((14.48,91.95),(19.937,93.832)):
        mur.bloc(x-.384,x+.384,83.12,h,5.671,6.439,'mortier')
        n=round((h-83.10)/.327)
        for j in range(n):
            z=83.102+j*(h-83.10)/n
            mur.moellon(x-.399,x+.399,z,z+(h-83.10)/n,5.656,6.47,ton(),.004)
        mur.bloc(x-.435,x+.435,h-.069,h+.127,5.734,6.506,'rive1',.008)
    mur.v[k:]=[(-d,z,x)for x,z,d in mur.v[k:]]
    # Contrefort à gauche des baies jumelles. Porter le glacis préexistant
    # jusqu'au nu inférieur sans mordre sur la porte de l'escalier.
    def saillie(x,z):
        return min(22.018,20.538+max(0.,z-78.237)*.795)
    for j in range(23):
        z=78.291+j*.335
        mur.moellon(-4.578,-3.373,z,z+.335,20.269,saillie,ton(),.004)
    mur.bloc(-4.618,-3.338,85.802,85.964,20.24,22.069,'rive3',.008)
    for i in range(7):
        z=84.078+i*.278
        mur.rang(-5.211,-4.552,z,z+.278,20.447,21.11,.408)
    # Petit solin au droit du passage encaissé. Revenir franchement sur le mur gris.
    mur.bloc(-5.937,-5.265,81.9,83.596,15.695,19.871,'mortier')
    for i in range(7):
        for a,b in coupe(15.693,19.897,.522):
            z=81.872+i*.24
            mur.bloc(-5.95,-5.778,z,z+.23,a,b-.008,ton(),.004)
    mur.bloc(-7.884,-6.356,84.972,85.074,19.642,20.532,'rive1',.011,.006)
    # Assises de liaison au revers du massif d’angle de la façade sud.
    mur.bloc(-6.195,-4.437,84.907,92.375,19.484,20.589,'mortier')
    for j in range(23):
        z=84.917+j*.323
        mur.rang(-5.821,-4.411,z,z+.323,20.476,20.675,.652,ton,.005)
    mur.bloc(-6.583,-5.745,84.304,91.964,19.933,20.41,'ter4')
    for j in range(23):
        z=84.317+j*.331
        mur.moellon(-6.616,-5.774,z,z+.331,19.796,20.525,ton(),.0046)
    mur.bloc(-6.628,-5.561,91.908,92.143,19.749,20.582,'rive2',.012)
def pignon(p):
    # Demi-pignon sur jardin qui recouvre le retour du profil ardoisé.
    a=15.309+biais(X0)
    sections=[(d+biais(X0),z)for d,z in COUPE]
    for (d,z),(D,Z) in zip(sections,sections[1:]):
        p.panneau([(d,85.182),(D,85.182),(D,Z-.03),(d,z-.03)],41.515,41.75,'mortier')
        p.panneau([(d,z-.205),(D,Z-.205),(D,Z+.052),(d,z+.052)],41.605,41.84,rive(),.007)
    for i in range(22):
        z=85.152+i*.207
        b=np.interp(z+.121,[h for d,h in sections[::-1]],[d for d,h in sections[::-1]])
        if b-a>.067:p.rang(a,b,z,z+.207,41.647,41.781,.406,ton,.005)
    p.v=[(-d,z,x)for x,z,d in p.v]

