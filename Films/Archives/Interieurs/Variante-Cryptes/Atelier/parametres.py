from commun import *
# Gout, pl. XXXV, axes à E = 5,85. Échelle de la coupe T478, 30 m pour 323 px.
DN=1.9818
DS=2.0914
DZ=.700+8*30/323
N=9
H=DZ/N
def lisse(t):
    t=np.clip(t,0,1)
    return t*t*(3.-2.*t)
def centre(x):
    return 1.27+(.591+DN-1.27)*lisse((x-2.42)/4.08)
def rampe(x):
    # Raccord C1 sur 28 cm de part et d'autre de la première et de la dernière marche.
    def pli(v):return np.where(v<-.28,0.,np.where(v<.28,(v+.28)**2/1.12,v))
    return (pli(x-2.96)-pli(x-5.93))*DZ/2.97
nez=np.linspace(3.125,5.765,N)
TC='TC • Repère de la colonne'
SM='SM • Repère du transept sud'
CR='CR • Repère de Saint-Martin'
def avant(j):return scene(0).objects[TC if j==28 else CR]

