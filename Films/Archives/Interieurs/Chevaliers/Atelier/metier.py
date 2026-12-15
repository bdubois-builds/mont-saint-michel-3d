"""Construction en mètres dans le repère de la façade de la Merveille."""
from math import hypot,pi,sin,cos
import bpy, bmesh
from mathutils import Vector as V
from random import Random
alea=Random(1225)
K=hypot(1,.104)
AX=[v*K for v in (.54,-4.06,-7.9,-11.72,-15.56,-19.39,-23.21,-27.02)]
X=[-.38]+AX[1:]
Y=[-2.08,-5.67,-11.36,-17.06]
def sud(x):
    return -19.42+(x+7.94)*.116
def sommet(i,j):
    return V((X[i],Y[j] if j<4 else sud(X[i]),0))
def bloc():
    return 'bloc'+str(alea.choice([0,1,2,2,3,3,4,5,5]))
class Taille:
    def __init__(self):
        self.v=[];self.f=[];self.m=[];self.l=[]
    def face(self,idx,m,l=False):
        self.f.append(tuple(idx));self.m.append(m);self.l.append(l)
    def volume(self,lits,m,l=False,types=None):
        a=len(self.v);n=len(lits[0])
        self.face(range(a+n-1,a-1,-1),m)
        for j,lit in enumerate(lits):
            assert len(lit)==n
            self.v.extend(lit)
            if j:
                for k in range(n):
                    p=a+k;q=a+(k+1)%n
                    self.face((p,q,q+n,p+n),types[j-1] if types else m,l)
                a+=n
        self.face(range(a,a+n),m)
    def pose(self,x,r,y,s,z,h,m):
        if min(r-x,s-y,h-z)<.0001:return
        self.volume([[(x,y,t),(r,y,t),(r,s,t),(x,s,t)] for t in (z,h)],m)
    def profil(self,pt,sections,m,n=20):
        self.volume([[tuple(V(pt)+V((r*cos(k*2*pi/n),r*sin(k*2*pi/n),z))) for k in range(n)]
                     for z,r in sections],m,True)
    def axe(self,a,b,r,m,n=10):
        w=(V(b)-V(a)).normalized()
        u=w.orthogonal().normalized()*r;v=w.cross(u)
        self.volume([[V(p)+cos(k*2*pi/n)*u+sin(k*2*pi/n)*v for k in range(n)] for p in (a,b)],m,True)
    def fin(self,coll,mats,nom,arrondi=0,normales=True):
        me=bpy.data.meshes.new(nom)
        me.from_pydata(self.v,[],self.f)
        pal=list(dict.fromkeys(self.m))
        for s in pal:me.materials.append(mats[s])
        me.polygons.foreach_set('material_index',[pal.index(m) for m in self.m])
        me.polygons.foreach_set('use_smooth',self.l)
        if normales:
            b=bmesh.new();b.from_mesh(me)
            bmesh.ops.recalc_face_normals(b,faces=list(b.faces))
            b.to_mesh(me);b.free()
        if me.validate():raise ValueError(nom)
        me.update()
        o=bpy.data.objects.new(nom,me);coll.objects.link(o)
        if arrondi:
            mod=o.modifiers.new("Arêtes adoucies",'BEVEL')
            mod.width=arrondi;mod.segments=2;mod.angle_limit=.48
            mod.harden_normals=True
            mod.use_clamp_overlap=False
        return o
