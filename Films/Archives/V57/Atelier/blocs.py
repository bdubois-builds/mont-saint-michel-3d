"""Blocs fermés en mètres. Orienter aussi les parements nord et ouest vers le jour."""
import numpy as np, math,random
from repere import monde,D
from math import sin,cos,sqrt,pi
R=random.Random(511023)
def ton():
    return R.choices(['ter1','ter2','ter3','ter4','ter5','ter6','ter7','ter8'],[15,9,18,19,8,4,16,11])[0]
def rive():
    return R.choice(['rive1','rive2','rive3','rive4'])
def valeur(d,x,z):
    return d(x,z) if callable(d) else d
def decal(d,a):
    if not callable(d):return d+a
    return lambda x,z:d(x,z)+a
def coupe(a,b,pas,mini=.28):
    if b-a<.002:return []
    n=max(1,round((b-a)/pas+R.uniform(-.25,.25)))
    if b-a<mini*2:n=1
    t=[R.uniform(.63,1.4) for j in range(n)];q=(b-a)/sum(t)
    res=[];x=a
    for j,step in enumerate(t):
        u=x+q*step if j<n-1 else b
        res.append((x,u));x=u
    return res

class Lot:
    def __init__(self,face="ouest"):
        self.face=face
        self.v=[];self.f=[];self.m=[];self.nb=0
    def anneaux(self,sections,mat):
        i=len(self.v);n=len(sections[0]);self.nb+=1
        assert n>=3
        self.f.append(tuple(range(i+n-1,i-1,-1)));self.m.append(mat)
        for k,pts in enumerate(sections):
            assert len(pts)==n
            self.v.extend(pts)
            if k==0:continue
            for j in range(n):
                a,b=i+j,i+(j+1)%n
                self.f.append((a,b,b+n,a+n));self.m.append(mat)
            i+=n
        self.f.append(tuple(range(i,i+n)));self.m.append(mat)
    def panneau(self,q,bas,haut,mat,chan=.0,eclat=0):
        # Parcours anti-horaire du contour, une épaufrure différente par angle.
        aire=sum(a[0]*b[1]-b[0]*a[1]for a,b in zip(q,q[1:]+q[:1]))
        if aire<0:q=q[::-1]
        assert abs(aire)>1.e-9,q
        if eclat:
            contour=[]
            for i,(x,z) in enumerate(q):
                s=R.uniform(.36,1.8)*eclat
                for a,b in (q[i-1],q[(i+1)%len(q)]):
                    f=min(.125,R.uniform(.52,1.45)*s/math.hypot(a-x,b-z))
                    contour.append((x+(a-x)*f,z+(b-z)*f))
            q=contour
        def at(x,z,h,w=0):return (x,z,valeur(h,x,z)+w)
        boucles=[[at(x,z,bas)for x,z in q]]
        if chan:
            boucles.append([at(x,z,haut,-chan)for x,z in q])
            cx=sum(v[0]for v in q)/len(q);cz=sum(v[1]for v in q)/len(q)
            l=max(abs(x-cx) for x,z in q);h=max(abs(z-cz)for x,z in q)
            q=[(x+(cx-x)*min(.1,chan/l),z+(cz-z)*min(.1,chan/h))for x,z in q]
        boucles.append([at(x,z,haut)for x,z in q])
        self.anneaux(boucles,mat)
    def bloc(self,a,b,z,Z,y,Y,m,chan=0,usure=0):
        assert a<b and z<Z,(a,b,z,Z)
        self.panneau([(a,z),(b,z),(b,Z),(a,Z)],y,Y,m,chan,usure)
    def moellon(self,a,b,z,Z,bas,haut,m=None,joint=.006):
        if b-a<2*joint+.01 or Z-z<2*joint+.01:return
        q=R.uniform(-.004,.004)
        self.bloc(a+joint,b-joint,z+joint,Z-joint,bas,decal(haut,q),m or ton(),R.uniform(.003,.006),R.uniform(.003,.014))
    def rang(self,a,b,z,Z,bas,haut,pas=.54,m=ton,j=.006):
        for x,u in coupe(a,b,pas):self.moellon(x,u,z,Z,bas,haut,m(),j)
    def tube(self,a,b,r,m,segments=8):
        a=np.asarray(a);b=np.asarray(b);v=b-a
        v=v/np.linalg.norm(v)
        e=np.eye(3)[np.argmin(np.abs(v))]
        u=np.cross(v,e);u=u/np.linalg.norm(u);w=np.cross(v,u)
        vec=np.array([r*(u*cos(j*2*pi/segments)+w*sin(j*2*pi/segments)) for j in range(segments)])
        self.anneaux([a+vec,b+vec],m)
    def shader(self,col,nom,mats):
        import bpy
        assert len(self.f)==len(self.m) and self.nb
        v=np.asarray(self.v)
        x,z,d=v.T
        pts=v if self.face=="metre" else monde({'ouest':np.c_[-d,x,z],'nord':np.c_[x,d,z],'toit':v}[self.face])
        faces=self.f if self.face in ("metre","toit") else [f[::-1] for f in self.f]
        assert np.isfinite(pts).all()
        me=bpy.data.meshes.new(nom)
        me.from_pydata(pts.tolist(),[],faces)
        idx={m:j for j,m in enumerate(dict.fromkeys(self.m))}
        for k in idx:me.materials.append(mats[k])
        me.polygons.foreach_set('material_index',np.array([idx[m]for m in self.m],'i'))
        me.update()
        assert not me.validate(verbose=False),nom
        # UV métriques réutilisables pour les exports, le shader emploie le repère du Mont.
        p=np.empty(len(me.polygons)*3,'f');me.polygons.foreach_get('normal',p)
        a=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',a)
        b=np.empty(len(me.polygons),'i');me.polygons.foreach_get('loop_total',b)
        u=np.repeat(np.argmax(abs(p.reshape(-1,3)),axis=1),b)
        t=pts[a]
        uv=np.column_stack((t[np.arange(len(a)),(u+1)%3],t[np.arange(len(a)),(u+2)%3]))
        me.uv_layers.new(name='Pierre • mètre').data.foreach_set('uv',np.ascontiguousarray(uv,'f').ravel())
        o=bpy.data.objects.new(nom,me);col.objects.link(o)
        o['nombre_pieces']=self.nb
        return [nom,len(me.vertices),len(me.polygons),self.nb]


