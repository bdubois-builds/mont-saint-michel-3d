"""Repère de la terrasse, légèrement oblique par rapport à la nef."""
from blocs import *
from repere import local
def repere(v):
    x,y,z=np.asarray(v).T
    u=-x-63.75;q=y+9
    return np.stack([(u+.04*q)/1.0016+63.75,(q-.04*u)/1.0016-9,z],axis=-1)
def nef(u,v,z):
    return -u+.04*(v+9),v+.04*(u-63.75),z
def sud(u,v,z):
    a,b=.945,.327
    return 62.305+a*u-b*v,-14.515+b*u+a*v,z
def nez(s,t,z):
    return sud(t,-s,z)
def axe(u,v,z):return u,v,z

class Ouvrage(Lot):
    """Ranger les faces dans le même sens pour les deux retours et les glacis."""
    def __init__(self):
        super().__init__('toit')
        self.vise('plan')
    def vise(self,sens,rep=axe):
        self.sens=sens;self.rep=rep
        return self
    def position(self,x,y,d):
        a,b,c={'plan':(x,y,d),'ouest':(d,x,y),'nord':(x,d,y),'sud':(x,-d,y),'est':(-d,x,y)}[self.sens]
        return nef(*self.rep(a,b,c))
    def anneaux(self,sections,mat):
        inv=self.sens in ('ouest','sud','plan')
        super().anneaux([[self.position(*p) for p in (ring[::-1] if inv else ring)]for ring in sections],mat)
def mat_parement(z):
    if z<58.2 or (z<64.5 and R.random()<.40):
        return R.choice(['ter6','bas','ter8','bas','ter7','ter3'])
    return ton()
def rythme(a,b,pas):
    n=max(1,round((b-a)/pas))
    largeurs=[R.uniform(.84,1.18) for i in range(n)]
    z=a
    for i,l in enumerate(largeurs):
        Z=z+l*(b-a)/sum(largeurs) if i<n-1 else b
        yield z,Z
        z=Z

def massif(coeur,mur,dalles,rangs,fond,rep=axe,pas=.305,gris=False):
    """Profil tabulé par altitude. Les parements suivent les mêmes cassures que le noyau.
    À chaque niveau, la première cote est la face et les deux autres les joues.
    """
    for (a,d,l,r),(b,D,L,H) in zip(rangs,rangs[1:]):
        assert a<b and min(d,D)>fond+.15
        def ligne(z):
            q=(z-a)/(b-a)
            return d+q*(D-d),l+q*(L-l),r+q*(H-r)
        def blocage(z):
            u,v,w=ligne(z)
            return [(fond,v+.025,z),(u-.025,v+.025,z),(u-.025,w-.025,z),(fond,w-.025,z)]
        coeur.vise('plan',rep).anneaux([blocage(a),blocage(b)],'mortier')
        pente=(d-D)/(b-a)
        talus=pente>.215
        corniche=b-a<.203
        parement=dalles if talus or corniche else mur
        for z,Z in rythme(a,b,.355 if talus else pas):
            j=min(.0063,(Z-z)*.097)
            if z==a and not corniche:j=.0045
            for face in ('ouest','sud','nord'):
                parement.vise(face,rep)
                signe=-1 if face=='sud' else 1
                idx={'ouest':0,'sud':1,'nord':2}[face]
                def fin(x,h):return signe*ligne(h)[idx]
                def intervalle(h):
                    u,v,w=ligne(h)
                    # La pierre d'angle de la façade coiffe le bout de la pierre de joue.
                    return (v,w) if idx==0 else (fond,u-.082)
                m,n=intervalle((z+Z)/2)
                for x,y in coupe(m,n,.70 if talus or corniche else .56,.24):
                    def c(h):
                        A,B=intervalle(h)
                        return A+(x-m)*(B-A)/(n-m)+.0054,A+(y-m)*(B-A)/(n-m)-.0054
                    x1,x2=c(z+j);x3,x4=c(Z-j)
                    if min(x2-x1,x4-x3)<.013:continue
                    points=[(x1,z+j),(x2,z+j),(x4,Z-j),(x3,Z-j)]
                    teinte=rive() if talus or corniche else (R.choice(['ter6','ter3','ter4','ter7']) if gris else mat_parement(z))
                    parement.panneau(points,decal(fin,-.09),decal(fin,R.uniform(-.005,.006)),teinte,.005,R.uniform(.006,.016))

def appuis(gros,parement,dalles,crete,etroit,angle,couvert):
    # Le redan à 62,6 m et la tablette à 71,0 m font le tour du mur.
    massif(gros,parement,dalles,[
        (45.38,70.48,-14.12,-8.66),(55.84,69.13,-13.82,-9.087),
        (62.424,69.108,-13.782,-9.116),(62.436,69.193,-13.858,-9.038),
        (62.614,69.193,-13.858,-9.038),(62.716,69.04,-13.71,-9.117),
        (64.34,68.781,-13.552,-9.211),(66.16,68.697,-13.502,-9.245),
        (67.42,68.46,-13.47,-9.316),(69.32,67.563,-13.411,-9.383),
        (70.866,67.455,-13.376,-9.409),(70.883,67.647,-13.443,-9.337),
        (71.059,67.647,-13.443,-9.337),(71.172,67.421,-13.341,-9.434),
        (73.44,66.215,-13.292,-9.538),(73.57,66.102,-13.331,-9.543),
        (74.5,65.63,-13.04,-9.645),(76.75,64.48,-12.889,-9.715),
        (77.58,64.121,-12.61,-9.76),(78.95,64.111,-12.043,-9.843)],61.98,pas=.336)
    # Nervure saillante au-dessus du premier rampant.
    massif(gros,crete,dalles,[
        (74.286,65.73,-11.17,-9.606),(77.397,65.595,-11.167,-9.61),
        (77.504,65.65,-11.21,-9.567),(79.176,64.65,-11.1,-9.663),
        (80.36,63.835,-11.035,-9.709),(80.484,63.73,-11.013,-9.748)],63.39,pas=.325)
    # Bec de la travée des fenêtres, plus fin, avec deux pentes de rejet d'eau.
    massif(gros,etroit,dalles,[
        (54.9,67.42,-4.249,-1.84),(63.865,65.637,-3.898,-2.219),
        (71.066,65.642,-3.874,-2.249),(71.21,65.738,-3.917,-2.19),
        (73.134,65.245,-3.85,-2.248),(76.358,65.25,-3.827,-2.263),
        (76.526,65.32,-3.881,-2.214),(79.362,63.786,-3.763,-2.334),
        (79.49,63.388,-3.726,-2.36)],63.015,pas=.331)
    # L'axe du second renfort tourne de 19,1 degrés au sud du premier.
    massif(gros,angle,couvert,[
        (54.,.628,-.078,2.58),(63.35,.327,-.04,2.545),(66.167,.354,-.025,2.53),
        (66.253,.428,-.07,2.583),(67.426,0,.0,2.458),
        (72.47,0.,.0,2.458),(72.61,.089,-.051,2.532),
        (72.626,.074,1.14,2.45),(74.34,-.686,1.14,2.45),
        (76.795,-.686,1.14,2.45),(76.917,-.62,1.091,2.492),
        (80.08,-3.04,1.163,2.356),(80.196,-3.108,1.183,2.324)],-3.418,nez,.354,True)

    massif(gros,angle,couvert,[(72.607,.077,0.,1.14),(76.36,-1.896,0.,1.14),
            (76.452,-2.03,.02,1.14)],-3.23,nez,.376,True)
