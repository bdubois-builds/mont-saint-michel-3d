"""Géométrie métrique dans les repères tangente, hauteur et saillie de chaque face."""
import numpy as np, math, random
from repere import monde,D
from math import sin,cos,sqrt,pi,hypot
R=random.Random(520721)
PAS=pi/4
C=cos(PAS/2);S=sin(PAS/2);K=S/C
AXE=(.132,-.067)
AZ=math.radians(.51)
def site(x,y,z):
    # Raccord progressif au dernier bandeau du clocher, sans déplacer une pierre.
    k=max(0.,min(1.,(z-114.99)/1.62))
    c=cos(AZ*k);s=sin(AZ*k)
    return (x*c-y*s+k*AXE[0],x*s+y*c+k*AXE[1],z)
def valeur(d,x,z):return d(x,z) if callable(d) else d
def decal(d,a):return a+d if not callable(d)else lambda x,z:d(x,z)+a
class Lot:
    def __init__(self):
        self.v=[];self.f=[];self.m=[];self.nb=0
        self.face(0)
    def face(self,a):
        self.c=cos(a);self.s=sin(a)
        return self
    def placer(self,x,z,d):
        return site(self.c*d-self.s*x,self.s*d+self.c*x,z)
    def anneaux(self,sections,mat):
        i=len(self.v);n=len(sections[0]);self.nb+=1
        assert n>=3 and len(sections)>1
        self.f.append(tuple(range(i+n-1,i-1,-1)));self.m.append(mat)
        for k,pts in enumerate(sections):
            assert len(pts)==n
            self.v.extend(self.placer(*q)for q in pts)
            if k==0:continue
            for j in range(n):
                a,b=i+j,i+(j+1)%n
                self.f.append((a,b,b+n,a+n));self.m.append(mat)
            i+=n
        self.f.append(tuple(range(i,i+n)));self.m.append(mat)
    def lame(self,q,d,m):
        # extrusion d'un polygone 3D dans une direction donnée
        q=np.asarray(q,float)
        if np.dot(np.cross(q,np.roll(q,-1,0)).sum(0),d)<0:q=q[::-1]
        self.anneaux([q,q+d],m)
    def panneau(self,q,bas,haut,mat,chan=0):
        aire=sum(a[0]*b[1]-b[0]*a[1]for a,b in zip(q,q[1:]+q[:1]))
        if aire<0:q=q[::-1]
        assert abs(aire)>1.e-11,q
        def section(q,pro,d=0):return [(x,z,valeur(pro,x,z)+d)for x,z in q]
        anneaux=[section(q,bas)]
        if chan:
            anneaux.append(section(q,haut,-chan))
            cx=sum(v[0]for v in q)/len(q);cz=sum(v[1]for v in q)/len(q)
            l=max(abs(x-cx) for x,z in q);h=max(abs(z-cz)for x,z in q)
            q=[(x+(cx-x)*min(.3,chan/l),z+(cz-z)*min(.3,chan/h))for x,z in q]
        self.anneaux(anneaux+[section(q,haut)],mat)
    def bloc(self,a,b,z,Z,y,Y,m,chan=0):
        assert a<b and z<Z,(a,b,z,Z)
        self.panneau([(a,z),(b,z),(b,Z),(a,Z)],y,Y,m,chan)
    def tour(self,x,d,profil,m,n=12,phase=0):
        # z croissant. Dans le plan horizontal, saillie positive puis tangente.
        self.anneaux([[(x+r*sin(i*2*pi/n+phase),z,d+r*cos(i*2*pi/n+phase))for i in range(n)]for z,r in profil],m)
    def cone(self,q,m,n=8):self.tour(0,0,q,m,n)
    def boule(self,p,r,m,n=8,h=5):
        x,z,d=p
        a,b,c=(r,r,r)if isinstance(r,(int,float))else r
        tours=[]
        for j in range(h+1):
            t=1.491*(2*j/h-1)
            tours.append([(x+a*cos(t)*sin(i*2*pi/n),z+b*sin(t),d+c*cos(t)*cos(i*2*pi/n))for i in range(n)])
        self.anneaux(tours,m)
    def courbe(self,points,r,m,n=8):
        p=np.asarray(points,dtype=float);prof=np.broadcast_to(r,(len(p),))
        vv=np.gradient(p,axis=0);vv/=np.linalg.norm(vv,axis=1)[:,None]
        u=np.eye(3)[np.argmin(np.abs(vv[0]))]
        tours=[];ang=np.arange(n)*(2*pi/n)
        for pt,v,a in zip(p,vv,prof):
            u=u-u.dot(v)*v;u/=np.linalg.norm(u);w=np.cross(v,u)
            tours.append(pt+a*(np.cos(ang)[:,None]*u+np.sin(ang)[:,None]*w))
        self.anneaux(tours,m)
    def tube(self,a,b,r,m,n=8):
        self.courbe([a,b],r,m,n)
    def shader(self,col,nom,mats):
        import bpy
        assert len(self.f)==len(self.m) and self.nb
        v=np.asarray(self.v)
        pts=monde(v)
        assert np.isfinite(pts).all()
        me=bpy.data.meshes.new(nom)
        me.from_pydata(pts.tolist(),[],self.f)
        idx={m:j for j,m in enumerate(dict.fromkeys(self.m))}
        for k in idx:me.materials.append(mats[k])
        me.polygons.foreach_set('material_index',np.array([idx[m]for m in self.m],'i'))
        me.update()
        assert not me.validate(verbose=False),nom
        if 'ardoise' not in nom.lower() and 'Pureau' not in nom:
            me.polygons.foreach_set('use_smooth',np.full(len(me.polygons),True,dtype=bool))
            me.set_sharp_from_angle(angle=.813)
        # UV métriques réutilisables pour les exports, le shader emploie le repère du Mont.
        p=np.empty(len(me.polygons)*3,'f');me.polygons.foreach_get('normal',p)
        a=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',a)
        b=np.empty(len(me.polygons),'i');me.polygons.foreach_get('loop_total',b)
        u=np.repeat(np.argmax(abs(p.reshape(-1,3)),axis=1),b)
        t=pts[a]
        uv=np.column_stack((t[np.arange(len(a)),(u+1)%3],t[np.arange(len(a)),(u+2)%3]))
        me.uv_layers.new(name='Projection • mètre').data.foreach_set('uv',np.ascontiguousarray(uv,'f').ravel())
        o=bpy.data.objects.new(nom,me);col.objects.link(o)
        o['nombre_pieces']=self.nb
        return [nom,len(me.vertices),len(me.polygons),self.nb]


