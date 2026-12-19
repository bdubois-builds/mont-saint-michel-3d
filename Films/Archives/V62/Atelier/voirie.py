"""Deux lacunes du tablier de ronde et reprise de l'emmarchement près de Gabriel.
Cotes locales lues en coupe verticale sur la V61. X longitudinal, Y vers l'extérieur.
"""
import bpy
from mathutils import Vector
import numpy as np
from cours import Lot, Z, palette

class Site:
    def __init__(self,x,y,dx,dy):
        self.o=Vector((x,y,0))
        self.d=Vector((dx,dy,0)).normalized()
        self.e=self.d.cross(Z)
    def __call__(self,x,y,z):
        return self.o+self.e*x+self.d*y+Z*z

liberte=Site(103.7645,-95.69914,.79208,-.61042)
palier=Site(112.984,-84.924,.83123,-.55633)
gabriel=Site(-101.60703,-54.893032,-.91207,-.41003)

def fin(g):
    ob=g.former()
    if 'V60_origine' in ob:del ob['V60_origine']
    ob['V62_origine']='Coupe et rives du modèle V61, calepinage proposé'
    m=ob.data
    uv=m.uv_layers.new(name='UVMap')
    for f in m.polygons:
        u,v=((1,2),(0,2),(0,1))[max(range(3),key=lambda i:abs(f.normal[i]))]
        for i in f.loop_indices:
            co=m.vertices[m.loops[i].vertex_index].co
            uv.data[i].uv=(co[u],co[v])
    m.update()
    return len(m.polygons)

def rive(g,site,bornes,int_,ext,haut,nom):
    """Assise en sifflet et dalles clavées, joints en retrait non traversants."""
    g.nom='V62 • '+nom
    count=0
    def pierre(a,b,i,j,mat,h,bas,c):
        coins=[]
        for r,z in ((0,bas),(0,h-c),(c,h)):
            def p(x,k,l):
                y=int_(x)*(1-k)+ext(x)*k+l
                return site(x,y,haut(x,y)+z)
            coins.append([p(a+r,i,r),p(b-r,i,r),p(b-r,j,-r),p(a+r,j,-r)])
        g.section(coins,mat)
    for a,b in zip(bornes,bornes[1:]):
        # Lit continu engagé dans le blocage de la courtine.
        pierre(a,b,0,1,'Mortier',-.028,-.435,.001)
        n=max(1,round((ext((a+b)/2)-int_((a+b)/2))/.37))
        for k in range(n):
            largeur=min(ext(a)-int_(a),ext(b)-int_(b))
            coupe=.003/max(largeur,.1)
            pierre(a+.003,b-.003,k/n+coupe,(k+1)/n-coupe,g.choix(['Schiste1','Schiste2','Schiste3','Schiste4']),
                   g.u(-.002,.002),-.135,.006)
            count+=1
    return dict(dalles=count,faces=fin(g))

def escalier(a,g):
    # La passe V57 recouvrait une seule moitié du giron ancien. Conserver les marches.
    p=gabriel
    ob='V57 • Gabriel • Chemin de ronde'
    r=a.prisme(ob,[p(x,y,0)for x,y in ((-.539,-.787),(.127,-.787),(.127,.655),(-.539,.655))],14.37,14.92)
    assert r>0
    g.nom='V62 • Gabriel • Contremarche et retour du palier'
    # Fermer le chant vertical de la coupe et la joue du côté du muret.
    g.bloc(p(-.555,-.05,14.483),p.e,p.d,.044,1.44,.192,'Mortier')
    for j in range(5):
        y=-.774+.286*j
        g.bloc(p(-.501,y+.143,14.51),p.e,p.d,.106,.282,.173,g.choix(['Granit','Gneiss','Grès']),.006)
    g.bloc(p(-.207,.658,14.495),p.e,p.d,.667,.052,.22,'Gneiss',.006)
    return dict(faces_reprises=r,faces=fin(g))

def construire(a):
    mats=palette()
    for x in mats.values():x.name=x.name.replace('V60 • Cours','V62 • Rive')
    nuances=[m for m in bpy.data.materials if m.name.startswith('V25   ·   Schiste')]
    for i,n in enumerate(('Granit','Gneiss','Grès','Granit')):
        mats['Schiste'+str(1+i)]=nuances[i%len(nuances)] if nuances else mats[n]
    def lot(n):return Lot(a.coll,mats,'',6200+n)
    # Après le coude, la courtine reste plus basse que la rive de près
    # de 35 cm. Épouser le profil relevé sur le palier, au-delà du vide.
    x0=[2.47,2.78,3.12,3.46,3.81,4.25,4.75,5.25,5.75,6.]
    def lit(x):
        return .239-.030*x if x<2.47 else np.interp(x,x0,[.113,.015,-.083,-.135,-.175,-.203,-.217,-.235,-.285,-.335])
    def talon(x):
        return 1.588-.476*x if x<2.47 else np.interp(x,x0,[.518,.427,.339,.251,.197,.143,.089,.037,-.049,-.093])
    r1=rive(lot(1),liberte,[-1.56,-1.211,-.838,-.422,-.008,.313,.705,1.03,1.36,1.745,2.105]+x0,
            lit,talon,lambda x,y:15.063-.009*x-.003*y,
            'Liberté • Rive du chemin au raccord de la tour')
    r2=rive(lot(2),palier,[-.873,-.522,-.19,.126,.44,.694],
            lambda x:.144+.065*x,lambda x:1.189+.162*x,lambda x,y:16.053-.016*x-.007*y-.075*max(0,x-.44),
            'Chemin de ronde • Nez du palier oriental')
    # Arase engagée sous les marches du tournant, côté intérieur du rempart.
    g=lot(4)
    g.nom='V62 • Chemin de ronde • Retour sous le jambage'
    for i in range(5):
        g.bloc(palier(-.144,-1.649,15.858-i*.21),palier.e,palier.d,.324,.414,.206,
               g.choix(['Granit','Gneiss','Grès']),.007)
    appui=fin(g)
    r3=escalier(a,lot(3))
    g=lot(5)
    g.nom='V62 • Gabriel • Trois pierres de rive contre la tour'
    # Girons initiaux conservés. La joue du côté droit s'ouvre en éventail,
    # à l'endroit où les marches changent de direction contre le fût.
    sections=[
      ((-106.159,-46.115),(-105.902,-46.004)),
      ((-106.355,-45.925),(-106.086,-45.737)),
      ((-106.438,-45.778),(-106.219,-45.584)),
      ((-106.550,-45.593),(-106.365,-45.396)),
    ]
    for i,z in enumerate((15.414,15.577,15.739)):
        a0,b=sections[i];c,d=sections[i+1]
        g.section([[Vector((*p,z+h))for p in (a0,b,d,c)]for h in (-.43,0)],
                  ('Granit','Grès','Gneiss')[i])
    joue=fin(g)
    # Le bord haut et la volée en contrebas ont deux altitudes distinctes.
    # Assise étroite et main courante entre le parapet et la rampe V24.
    g=lot(6)
    g.nom='V62 • Liberté • Plinthe et main courante du palier haut'
    p=Vector((100.197,-98.143,15.012));q=Vector((97.905,-99.665,14.98))
    u=(q-p).normalized();v=Z.cross(u).normalized()
    for i in range(8):
        t=(i+.5)/8;c=p.lerp(q,t)
        g.bloc(c-Z*.104,u,v,.353,.148,.411,'Mortier')
        g.bloc(c+Z*.113,u,v,.342,.176,.109,g.choix(('Grès','Granit','Gneiss')),.008)
    for t in (.027,.325,.644,.965):
        c=p.lerp(q,t)
        g.tige(c+Z*.15,c+Z*.691,.021,'Fer',n=12)
        for h in (.17,.625):g.tige(c+Z*h,c+Z*(h+.033),.037,'Fer',n=12)
    for h,r in ((.679,.028),(.421,.012)):
        g.tige(p-u*.035+Z*h,q+Z*h,r,'Fer',n=12)
    main_courante=fin(g)
    return dict(points=[list(liberte(0,.745,15.06)),list(palier(0,.4,16.05)),list(gabriel(-.2,0,14.43))],
                decroche=r1,palier=r2,retour=appui,joue=joue,main_courante=main_courante,escalier=r3)

