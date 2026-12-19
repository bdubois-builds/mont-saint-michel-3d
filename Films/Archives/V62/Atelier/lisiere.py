"""Venelle du Tripot. Comblement entre les deux rives décalées du jardin sud."""
import numpy as np
from cours import Lot, V, Z, palette, feuille, rayon

O=V((51.477,-34.858,0))
D=V((.9,1.01,0)).normalized()
N=Z.cross(D)
def p(x,y,z):return O+D*x+N*y+Z*z

def bande(a):
    mats=palette()
    for k in mats.values():k.name=k.name.replace('V60 • Cours','V62 • Tripot')
    g=Lot(a.coll,mats,'',6218)
    g.nom='V62 • Jardin sud • Retour du soutènement et bordure plantée'
    # La rive aval est 20 à 75 cm plus basse. Fermer la joue, en prenant
    # le raccord sous les deux chaperons. Leurs assises restent lisibles.
    for i in range(11):
        g.bloc(p(.115,.338,39.847-i*.218),D,N,.225,.485,.219,g.choix(('Grès','Granit','Gneiss')))
    g.bloc(p(.115,.338,40.005),D,N,.255,.472,.101,'Grès')
    def haut(x):
        return float(np.interp(x,[0,1.33,2.66,3.99,5.32],[40.107,40.474,40.541,40.385,40.997]))-.167
    xx=[.206,1.33,2.66,3.99,4.62,5.06]
    for a0,b in zip(xx,xx[1:]):
        verts=[p(x,y,haut(x))for x,y in ((a0,.128),(b,.128),(b,.562),(a0,.562))]
        g.section([[v-Z*1.8 for v in verts],verts],'Terreau')
    for i in range(175):
        x=g.u(.235,4.99);y=g.u(.176,.467)
        o=p(x,y,haut(x)-.013)
        r=g.u(.067,.173)
        for j in range(9):
            n=rayon(j*2.4+g.u(-.35,.35))
            t=n*g.u(.33,.85)+Z*g.u(.46,1.25)
            feuille(g,o,t*r,g.choix(('Buis','Laurier','Lierre','Sauge')),g.u(.17,.31))
    o=g.former()
    return len(o.data.polygons)

TERRE='Versants et grève du Mont'

def construire(a):
    # Les aplats gris sont des cellules du relief V61. Le pavage de l'escalier
    # se trouve au-dessus dans son propre objet et demeure inchangé.
    o=a.local(TERRE)
    m=o.data
    def indice(debut):
        return next(i for i,k in enumerate(m.materials) if k and k.name.startswith(debut))
    sol=indice('Pavage • sol stabilisé')
    herbe=indice('Versants • herbes, mousse et affleurements')
    n=0
    for f in m.polygons:
        if f.material_index!=sol:continue
        c=o.matrix_world@f.center
        t=c-O
        if -2.95<t.dot(D)<.2 and -.34<t.dot(N)<.61 and 38<c.z<39.2:
            f.material_index=herbe
            n+=1
    assert 7<=n<=12,n
    m.update()
    return dict(sol=n,faces=bande(a),points=[[51.24,-35.10,38.79],[52.16,-33.55,40.47]])
