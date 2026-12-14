"""Construction originale des deux reliefs en coordonnées locales (millimètres).

Générer sculptures.npz avec NumPy, SciPy, scikit-image et VTK. Blender n'a besoin que des maillages
finaux, rangés en coordonnées locales et en mètres. Aucun cliché n'est lu.
"""
from math import cos,sin,atan2,pi,sqrt,ceil
from pathlib import Path
import numpy as np

RACINE=Path(__file__).resolve().parent
class Taille:
    def __init__(self,pas=1.5):
        self.pas=pas
        self.origin=np.array((-330,-18,-36),np.float32)
        self.axe=[np.arange(a,b,pas,dtype=np.float32) for a,b in zip(self.origin,(330,480,115))]
        self.volume=np.full([len(a) for a in self.axe[::-1]],-1.e3,np.float32)

    def bloc(self,mini,maxi):
        plage=[np.searchsorted(x,(a-6,b+6)) for x,a,b in zip(self.axe,mini,maxi)]
        x,y,z=[v[i:j] for v,(i,j) in zip(self.axe,plage)]
        return (self.volume[tuple(slice(i,j) for i,j in plage[::-1])],
                x[None,None,:], y[None,:,None], z[:,None,None])

    @staticmethod
    def fusion(c,d,k,ciseau):
        # Union adoucie avec un raccord tangent, ou pénétration du ciseau.
        if ciseau:
            np.negative(c,out=c)
        if k>0:
            h=np.maximum(k-np.abs(d-c),0.)
            np.maximum(c,d,out=c)
            c+=h*h*(.25/k)
        else:
            np.maximum(c,d,out=c)
        if ciseau:
            np.negative(c,out=c)

    def galet(self,u,v,w,a,b,h,angle=0,k=2,ciseau=False):
        cx,sx=cos(angle),sin(angle)
        dx,dy=abs(a*cx)+abs(b*sx),abs(b*cx)+abs(a*sx)
        c,x,y,z=self.bloc((u-dx,v-dy,w-h),(u+dx,v+dy,w+h))
        r=((x-u)*cx+(y-v)*sx)/a
        s=((y-v)*cx-(x-u)*sx)/b
        d=(1-np.sqrt(r*r+s*s+((z-w)/h)**2))*min(a,b,h)
        self.fusion(c,d,k,ciseau)

    def trait(self,*points,k=1.6,ep=1.,ciseau=False):
        # Chaque point contient le centre dans le plan, la saillie et le rayon.
        p=np.array(points,dtype=np.float32)
        tang=np.gradient(p,axis=0)
        for i in range(len(p)-1):
            a,b=p[i:i+2]
            m,n=tang[i:i+2]
            count=1 if len(p)==2 else max(2,ceil(np.linalg.norm(a[:3]-b[:3])/11))
            u=a
            for j in range(1,count+1):
                t=j/count
                v=(a*(1+2*t)+m*t)*(1-t)**2+(b*(3-2*t)-n*(1-t))*t**2
                r=max(u[3],v[3])
                delta=(r,r,r*ep)
                c,x,y,z=self.bloc(np.minimum(u[:3],v[:3])-delta,np.maximum(u[:3],v[:3])+delta)
                dx,dy,dz,dr=v-u
                dz/=ep
                x,y,z=x-u[0],y-u[1],(z-u[2])/ep
                f=np.clip((x*dx+y*dy+z*dz)/max(dx**2+dy**2+dz**2,.001),0,1)
                d=(u[3]+f*dr-np.sqrt((x-f*dx)**2+(y-f*dy)**2+(z-f*dz)**2))*min(ep,1)
                self.fusion(c,d,k,ciseau)
                u=v

    def feuille(self,x,y,z,r,angle,veines=True):
        # Feuille d'eau à cinq lobes, nervure centrale en léger creux.
        ca,sa=cos(angle),sin(angle)
        def point(u,v,d,w):
            return (x+(ca*u-sa*v)*r,y+(sa*u+ca*v)*r,z+r*d,r*w)
        self.galet(x,y,z,.58*r,.60*r,r*.19,angle,k=2)
        for j in range(-2,3):
            a=j*.735
            dx,dy=cos(a),sin(a)
            self.trait(point(-.43,0,0,.16),point(.31*dx,.41*dy,.04,.255),
                       point(.73*dx,.69*dy,.11,.225),point(.90*dx,.83*dy,.045,.086),
                       ep=.75,k=2)
            if veines:
                self.trait(point(-.36,0,.143,.047),point(.15*dx,.23*dy,.226,.056),
                           point(.62*dx,.60*dy,.249,.023),k=.75,ciseau=True)

    def raisin(self,x,y,z,r,angle=0):
        self.galet(x,y,z,r*.75,r,r*.58,angle)
        for n,nb in enumerate((3,4,3,2,1)):
            for i in range(nb):
                u=(i-(nb-1)*.5)*r*.47
                v=r*(-.78+.426*n)
                self.galet(x+u*cos(angle)-v*sin(angle),y+v*cos(angle)+u*sin(angle),
                           z+.52*r-.39*(abs(u)+abs(v))*.62,
                           .262*r,.272*r,.276*r,k=.9)

def dragon(a):
    g=a.galet;t=a.trait
    # Le corps se recourbe sous l'aile. Deux pattes s'agrippent à la console.
    g(-4,223,2,112,76,11,k=3)
    t((-69,193,17,31),(-33,180,17,29),(38,178,19,39),(103,168,19,34),
      (128,128,15,34),(117,82,20,30),(95,67,26,26),ep=.61,k=5)
    # Queue sinueuse nouée autour de l'extrémité de l'aile.
    t((-48,185,21,30),(-95,209,21,22),(-113,250,18,17),(-87,284,15,13),
      (-26,306,14,11),(1,330,11,9),(0,359,8,7),(-23,390,6,5),ep=.86,k=3)
    t((-13,380,9,7),(-36,400,9,13),(-48,411,6,5),ep=.68)
    t((-7,379,11,5),(-7,396,9,10),(-15,421,6,3),ep=.65)
    t((110,155,17,31),(85,199,18,35),(67,248,20,30),(31,270,21,16),ep=.68,k=4)
    t((-124,244,17,8),(-122,270,21,7),(-94,294,18,5),(-48,307,15,3),ep=.67)
    # Plastron, jabot et barbe.
    t((116,88,33,24),(121,131,35,25),(105,166,41,26),(67,190,44,20),
      (38,186,44,15),ep=.61,k=3)
    t((68,80,25,15),(81,95,23,15),(77,120,16,8),ep=.72)
    for j in range(4):
        t((104-2*j,87+12*j,44,1.2),(117-2*j,96+12*j,49,2.55),(137-2*j,96+12*j,42,1.8),
          k=3.3,ciseau=True)
    # Mufle en profil et œil cerclé.
    t((96,63,32,31),(68,59,37,26),(42,64,33,19),(14,58,33,11),
      (6,51,35,8),ep=.77,k=3)
    t((65,74,35,13),(40,79,30,11),(16,71,31,6),ep=.72,k=1.8)
    t((67,48,41,10),(85,30,27,12),(97,21,15,6),ep=.7)
    t((86,53,41,12),(116,40,31,10),(128,30,20,3),ep=.66)
    g(60,54,54,12.3,9,6,-.42)
    g(59,54,58,8,5.7,4,-.4,k=1,ciseau=True)
    g(58,54,57,4.7,4.8,4,k=.6)
    t((85,51,51,6),(68,41,51,6),(44,52,48,3),ep=.83,k=1.6)
    g(19,54,42,5,3.8,5,.3,ciseau=True)
    t((10,65,37,3),(32,70,44,4),(60,67,49,2.5),ciseau=True,k=1)
    # Aile à quatre pennes étagées, bord lisse et petite rangée d'écailles.
    t((83,151,45,25),(44,135,46,42),(-8,142,46,32),(-71,161,39,13),
      (-99,173,32,4),ep=.47,k=3)
    for j in range(4):
        t((38-3*j,125+10*j,59,8),(3-4*j,127+10*j,59,10),
          (-27-8*j,138+10*j,54,8),(-49-12*j,149+8*j,46,3),ep=.63,k=1.1)
    for i in range(3):
        for j in range(3):
            g(42+13*i-3*j,118+12*j+5*i,64.3-i*.77,10.2,7.6,5,.2,k=.9)
    for i in range(3):
        t((39-i*2,127+i*10,66,2.1),(11-i*3,127+i*10,63,2.3),
          (-24-i*8,139+i*9,60,2),(-52-i*9,149+i*8,51,1.4),ciseau=True,k=1.2)
    t((91,155,54,10),(39,170,61,9),(-10,165,58,7),(-69,169,47,5),
      (-91,171,36,3),ep=.61,k=1.8)
    # Deux ergots et trois serres par patte.
    for x,y,z in ((28,192,53),(-62,190,37)):
        t((x-9,y-12,z-6,13),(x+6,y,z,11),(x+12,y+36,z-3,8),(x+23,y+46,z-5,9))
        for j in range(3):
            t((x+21,y+44,z-5,6),(x+30+j*6,y+56-j*8,z-5,5),(x+30+j*6,y+62-j*8,z-7,2))
    # Rameau dont l'extrémité vient toucher la gueule.
    t((-102,269,14,6),(-148,208,13,8),(-135,125,10,11),
      (-84,62,13,8),(-39,39,17,9),(0,42,29,6),ep=1,k=2)
    t((-124,117,14,7),(-96,111,18,21),(-137,176,30,14),(-144,218,35,6),ep=.76,k=3)
    for i in range(3):
        t((-99+i*3,105,30,2.6),(-110+i*4,142,36,2.6),(-131+i*4,174,40,2.4),
          (-143,209,39,1.8),ciseau=True,k=2)
    for i in range(3):
        a.feuille(-113+i*10,105-i*15,20,18,-.94,False)
    a.feuille(-31,70,20,30,pi*.60)
    t((-34,40,19,7),(-32,57,23,5))
    # Deux palmettes inscrites dans des médaillons aux naissances.
    for j in (-1,1):
        x=j*221
        g(x,72,5,62,59,13)
        t(*[(x+58*cos(i*pi/12),72+54*sin(i*pi/12),10,5.5) for i in range(25)],k=1)
        a.feuille(x,75,24,46,-pi*.5+.23*j)
        t((x-13,97,21,7),(x,111,28,7),(x+13,98,22,7),ep=.8,k=1.7)
    t((-48,294,19,6),(-62,318,19,7),(-54,354,8,5))
    a.feuille(-61,332,17,31,pi*.64)
    a.feuille(42,280,39,28,.21)
    t((41,268,36,7),(44,286,20,9))

def vendangeur(a):
    g=a.galet;t=a.trait
    # Le pédoncule se termine en bouton, sous les deux pieds.
    t((0,448,-2,10),(0,412,0,13),(0,388,5,23),ep=.62)
    g(0,446,10,9,10,9)
    for j in (-1,1):
        t((0,393,21,16),(j*27,370,17,18),(j*64,333,15,11),
          (j*92,307,15,9),(j*111,262,16,11),(j*115,206,19,9),
          (j*128,159,16,11),(j*127,97,14,10),(j*100,17,10,8),k=2.3)
        t((j*114,208,18,9),(j*162,194,14,8),(j*190,149,14,7),
          (j*209,113,15,9),(j*254,79,12,9),(j*300,42,8,6))
        t((j*127,86,15,9),(j*153,51,13,9),(j*205,50,11,5),
          (j*221,77,11,6),(j*200,92,12,5))
        t((j*124,111,12,8),(j*104,83,12,8),(j*48,100,3,8))
        t((j*102,292,15,9),(j*70,316,12,11),(j*37,316,12,10),
          (j*23,296,16,6))
        t((j*126,155,18,7),(j*96,126,16,5),(j*80,138,19,7))
        t((j*111,222,17,6),(j*83,201,14,7),(j*44,186,15,6))
        # Retours des sarments au plan du tympan.
        for x,y,h,r in [(286,46,9,16),(211,55,10,21),(102,35,9,20),(111,246,9,21),
                        (134,84,9,19),(0,383,7,15),(151,163,7,18),(87,310,8,18)]:
            g(j*x,y,h,r,r*1.1,14)
        # Feuilles terminales et grappes dans les jours.
        for x,y,h,r,ang in [(278,45,18,39,-.31),(232,98,19,30,1.9),
                             (156,93,22,34,-.33),(83,34,20,28,-2.62),
                             (93,160,25,30,2.5),(188,52,19,19,.67)]:
            a.feuille(x*j,y,h,r,ang if j>0 else pi-ang)
        for x,y,h,r,ang in [(123,31,20,16,.18),(190,104,19,21,-.22),
                             (151,158,24,23,.27),(98,235,21,17,-.4)]:
            a.raisin(x*j,y,h,r,ang*j)
        a.feuille(j*30,354,21,36,-1.42 if j>0 else -1.72)
        a.feuille(j*86,283,24,26,-1.8 if j>0 else -1.3)
        a.feuille(j*217,55,19,23,.9)
        a.feuille(j*193,128,21,23,-1.71)
    a.feuille(-13,386,27,31,1.52)
    a.feuille(-39,370,27,22,2.4)
    a.raisin(-6,416,19,16,-.07)
    # Nimbe derrière la tête, point d'attache du front et du torse.
    g(10,50,6,45,43,13)
    t(*[(10+42*cos(i*pi/16),50+40*sin(i*pi/16),13,4.5) for i in range(33)],k=.65)
    t((-11,52,-1,23),(-23,96,2,30),(-17,171,3,29),(0,222,0,30),ep=.66)
    # Jambes et pieds en appui sur deux sarments.
    for x,j in ((-30,-1),(10,1)):
        t((x,220,26,16),(x+7*j,251,29,14),(x+14*j,279,32,12),
          (x+16*j,313,30,9),(x+17*j,324,30,10),ep=.96)
        t((x+16*j,323,31,10),(x+22*j,329,32,9),(x+34*j,334,33,7),
          (x+42*j,334,31,5),ep=1.18)
        for k in range(3):
            g(x+(34+k*3)*j,334-k*.7,41,2.6,4,3,j*.21,k=.6)
    # Tunique, ceinture et plis.
    t((-15,78,31,30),(-14,111,27,30),(-20,145,23,26),
      (-8,182,24,35),(-11,211,25,42),(-11,232,23,30),ep=.56,k=4)
    for j in range(6):
        u=(j-2.5)/2.5
        t((-20+23*u,150,37-u*u*8,7),(-24+33*u,188+j*2,46-u*u*11,10),
          (-7+42*u,238+j%2*7,45-u*u*16,11),ep=.75,k=2.3)
        g(-9+41*u,240+j%2*7,32-u*u*9,12,10,15,k=2)
    t((-4,154,36,5),(13,179,47,6),(25,214,45,5),(35,237,41,3))
    t((-11,151,37,6),(3,173,48,8),(20,215,48,5),ep=.76)
    t((-44,225,22,15),(-13,236,19,26),(28,229,21,16),ep=.96)
    for j in range(7):
        x=-54+14*j
        g(x,240-5*cos(j*2.4),38-(x+13)**2*.006,9,12,14,.26)
    t((-54,230,36,3.5),(-19,235,52,4),(5,231,49,3.5),(30,237,40,3.5))
    t((-41,72,42,4.5),(-22,84,53,4.3),(-6,87,49,4), (4,80,44,4))
    t((-37,136,28,8),(-21,141,40,8),(9,145,40,7),(30,162,27,6))
    t((-29,65,28,16),(-18,64,35,12),(-8,60,39,13),ep=.87)
    # Bras droit derrière le vêtement, deuxième main sous la grappe.
    t((2,90,23,16),(19,115,27,13),(49,135,31,11),(64,123,34,9),
      (76,114,41,9),(73,97,50,9))
    # Tête en trois-quarts, inclinée vers le fruit. Boucles et frange.
    g(0,47,43,24,28,24,-.24)
    g(6,56,54,17,19,15,.33)
    g(-2,36,40,27,24,25)
    g(-20,49,53,5,8,6)
    g(-20,49,59,2.7,4.2,3.5,ciseau=True,k=.55)
    for i in range(13):
        theta=(.99+1.1*i/12)*pi
        x=24*cos(theta)-1;y=38+18*sin(theta)
        g(x,y,46+6*sin(-theta),8,10,10,theta+.43,k=2)
        g(.86*x,.84*y+10,53+6*sin(-theta),7.2,8.5,8.2,theta-.7,k=1.5)
    for x,y in ((-28,41),(-27,50),(-32,44),(-28,57)):
        g(x,y,38,7,8,10,.3,k=1)
    # Front, nez modelé et paupières en creux.
    g(7,42,58,15,9,9,.19)
    for x,y,z,j in ((1,50,67,-1),(17,53,63,1)):
        g(x,y,z,6,3.5,4.3,.18,ciseau=True,k=1)
        t((x-5,y-4,z-1,1.65),(x,y-5,z,2.2),(x+4,y-3,z-.8,1.5),k=.85)
        t((x-4,y,z-1,1.55),(x,y+1,z-1,1.45),(x+3,y,z-2,1.2),k=.68)
    t((11,49,65,3.3),(11,56,69,3.2),(12,60,69,4))
    g(8,66,65,6,3.5,4,.14)
    g(9,66,69,6,1.45,3,.17,ciseau=True,k=.58)
    # Bras gauche, avant-bras relevé et bordure de manche.
    t((-29,85,38,19),(-29,104,43,16),(-19,123,46,15),(-10,124,48,15),
      (7,114,53,14),(25,109,54,12),(43,108,55,10),k=3)
    t((24,99,54,4),(29,106,65,4),(32,116,61,3),(33,119,52,3),k=1.5)
    # Grappe entre les mains. Son pédoncule rejoint la branche supérieure.
    t((82,89,33,6),(98,68,27,7),(103,31,13,4))
    a.raisin(64,92,49,24,.31)
    t((42,108,57,10),(52,111,58,11),(66,116,55,9))
    for i in range(4):
        t((47+i*2,102+i*4,62-i*.6,3.8),(58+i*3,106+i*5,65-i*1.2,3.35),
          (65+i*3,105+i*4,60-i*1.2,2.6),k=.75)
    t((46,103,58,5),(51,98,66,4.5),(56,99,69,3),k=1)
    # Hotte de vendange, anse et entrelacs.
    t((-63,174,24,23),(-53,174,32,26),(-36,174,32,23),ep=.77,k=2.5)
    for x,y in [(-61,149),(-38,148),(-48,142),(-25,152)]:
        a.raisin(x,y,42,12,.16)
    for i in range(3):
        t((-73+i,161+8*i,34,3.5),(-48,168+8*i,50,3.75),
          (-25,163+8*i,48,3.15),k=1.2)
    t((-26,124,33,5),(-62,145,42,7),(-81,163,39,6),(-74,186,37,4))

def maillage(motif,pas,objectif):
    from vtkmodules.vtkCommonDataModel import vtkPolyData, vtkCellArray
    from vtkmodules.vtkCommonCore import vtkPoints
    from skimage.measure import marching_cubes
    from vtkmodules.util.numpy_support import numpy_to_vtkIdTypeArray
    from vtkmodules.vtkFiltersCore import (vtkWindowedSincPolyDataFilter,
                                           vtkDecimatePro, vtkCleanPolyData)
    from vtkmodules.util.numpy_support import numpy_to_vtk, vtk_to_numpy
    a=Taille(pas)
    motif(a)
    # Supprimer les cavités microscopiques. Un léger rayon de taille
    # unifie les contacts des grains de raisin et de la chevelure.
    from scipy import ndimage
    a.volume[:]=ndimage.gaussian_filter(a.volume,sigma=1.02)
    v=a.volume
    v[ndimage.binary_fill_holes(v>0)&(v<0)]=1
    v[:]=ndimage.gaussian_filter(v,sigma=.76)

    # Éviter que les détails dépassent la corniche ou les archivoltes.
    pts,tri,_,_=marching_cubes(v,level=.017,method='lewiner',
                               gradient_direction='ascent',allow_degenerate=False)
    co=np.ascontiguousarray(pts[:,::-1]*pas + a.origin,dtype=np.float32)
    p=vtkPoints()
    p.SetData(numpy_to_vtk(co,deep=True))
    c=vtkCellArray()
    c.SetData(numpy_to_vtkIdTypeArray(np.arange(len(tri)+1,dtype='i8')*3,deep=True),
              numpy_to_vtkIdTypeArray(np.ascontiguousarray(tri,dtype='i8').ravel(),deep=True))
    surface=vtkPolyData()
    surface.SetPoints(p)
    surface.SetPolys(c)
    for i in range(3):
        assert not np.any(a.volume.take([0,-1],axis=i)>=0)
    del pts,tri,a,v
    propre=vtkCleanPolyData()
    propre.SetInputData(surface)
    propre.SetToleranceIsAbsolute(True)
    propre.SetAbsoluteTolerance(1.e-5)
    propre.ConvertPolysToLinesOff()
    propre.Update()
    lisse=vtkWindowedSincPolyDataFilter()
    lisse.SetInputData(propre.GetOutput())
    lisse.SetNumberOfIterations(7)
    lisse.SetPassBand(.35)
    lisse.FeatureEdgeSmoothingOff()
    lisse.NormalizeCoordinatesOn()
    lisse.Update()
    trame=vtkDecimatePro()
    trame.SetInputData(lisse.GetOutput())
    trame.SetTargetReduction(1-objectif/lisse.GetOutput().GetNumberOfPolys())
    trame.PreserveTopologyOn()
    trame.SplittingOff()
    trame.BoundaryVertexDeletionOff()
    trame.SetFeatureAngle(75)
    trame.Update()
    g=trame.GetOutput()
    pts=vtk_to_numpy(g.GetPoints().GetData()).copy()
    tri=vtk_to_numpy(g.GetPolys().GetConnectivityArray()).reshape(-1,3).astype('i4')
    # Éliminer les très petites bulles enfermées par les raccords d'arrondi.
    racines=np.arange(len(pts))
    p,q,r=tri.T
    while True:
        init=racines.copy()
        indices=np.min(racines[tri],axis=1)
        for k in (p,q,r):
            np.minimum.at(racines,k,indices)
        racines=racines[racines]
        if np.array_equal(racines,init): break
    nombre=np.bincount(racines)
    tri=tri[nombre[racines[tri[:,0]]]>90]
    _,occ,n=np.unique(np.sort(tri,axis=1),axis=0,return_inverse=True,return_counts=True)
    tri=tri[n[occ.ravel()]==1]
    rang,idx=np.unique(tri,return_inverse=True)
    xyz=pts[rang]
    t=idx.reshape(-1,3)
    # x le long de la galerie, y vers le haut de l'image inversée,
    # et z en saillie depuis le fond de l'écoinçon.
    x,y,z=xyz.T
    co=np.column_stack((x,-70-z,2795-y))*.001
    return co.astype('f4'),t.astype('i4')

def produire():
    archive={}
    for motif,pas,n in ((dragon,1.38,59000),(vendangeur,1.42,82200)):
        co,tri=maillage(motif,pas,n)
        print(motif.__name__,len(co),len(tri),co.min(axis=0),co.max(axis=0))
        archive[motif.__name__+'_xyz']=co
        archive[motif.__name__+'_tri']=tri
    np.savez_compressed(RACINE/'sculptures.npz',**archive)

if __name__=='__main__':
    produire()
