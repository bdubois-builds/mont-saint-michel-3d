"""Construction en mètres des parements des Fanils. X longe la façade vers l’entrée, Y rentre dans le logis."""
import bpy, math, random
from math import pi,sin,cos,sqrt
from mathutils import Vector
from collections import defaultdict
R=1/sqrt(2)
def monde(p):
    x,y,z=p;return ((y-124+x)*R,(y-124-x)*R,z)
def local(p):return ((p[0]-p[1])*R,124+(p[0]+p[1])*R,p[2])
def mer(u,z,d):return u,3.204+.0033*u+d,z
def retour(u,z,d):return 19.45+.045*min(u-3.,7.)-.045*max(0,u-10.)-d,u,z
def gauche(u,z,d):return 5.962+d,-u,z
def plat(u,z,d):return u,-z,-d
def panneau(p,u0,u1,z0,z1,m,d=0):
    return [(u0,z0),(u1,z0),(u1,z1),(u0,z1)]
class Ouvrage:
    def __init__(self,coll,mats):
        self.r=random.Random(3847)
        self.coll=coll;self.mats=mats
        self.lots=defaultdict(lambda:[[],[],[],[]])
        self.groupe('Parement')
        self.recensement={'baies':[],'claveaux':0,'ardoises':0,'moellons':0}
    def groupe(self,k):
        self.k=k
        self.pts,self.faces,self.slots,self.tons=self.lots[k]
    def face(self,pts,m,a=1):
        ids=[self.pt(p) for p in pts]
        self.f(ids,m,a)
    def pt(self,p):
        self.pts.append(monde(p))
        return len(self.pts)-1
    def f(self,ids,m,a=1):
        self.faces.append(ids);self.slots.append(m);self.tons.append(a)
    def plan(self,P,poly,m,d=0,a=1):
        self.face([P(x,z,d) for x,z in poly],m,a)
    def plaque(self,P,x,X,z,Z,m,d=0,a=1):
        if min(X-x,Z-z)<.0001:return
        self.plan(P,[(x,z),(X,z),(X,Z),(x,Z)],m,d,a)
    def prisme(self,P,pol,m,d,D,a=1,b=0):
        back=[self.pt(P(x,z,D)) for x,z in pol]
        self.f(back[::-1],m,a)
        rings=[back]
        if b>.0001:rings.append([self.pt(P(x,z,d+b)) for x,z in pol])
        Q=[]
        for j,(x,z) in enumerate(pol):
            if b>.0001:
                for u,v in [pol[j-1],pol[(j+1)%len(pol)]]:
                    du,dv=u-x,v-z
                    s=min(.26,b/max(.00001,math.hypot(du,dv)))
                    x+=du*s;z+=dv*s
            Q.append(self.pt(P(x,z,d)))
        self.f(Q,m,a)
        rings.append(Q)
        for r,q in zip(rings,rings[1:]):
            for i in range(len(pol)):self.f([r[i-1],r[i],q[i],q[i-1]],m,a)
    def bloc(self,P,x,X,z,Z,m,d,D,a=1,b=0):
        if min(X-x,Z-z,D-d)<.0001:return
        self.prisme(P,[(x,z),(X,z),(X,Z),(x,Z)],m,d,D,a,min(b,(D-d)*.42))
    def tube(self,A,B,r,m='zinc',n=12):
        A,B=Vector(A),Vector(B)
        e=(B-A).normalized();u=e.orthogonal().normalized();v=e.cross(u)
        vs=[(u*cos(2*pi*i/n)+v*sin(2*pi*i/n))*r for i in range(n)]
        s=[self.pt(A+w)for w in vs];t=[self.pt(B+w)for w in vs]
        for i in range(n):self.f([s[i-1],s[i],t[i],t[i-1]],m)
        self.f(s[::-1],m);self.f(t,m)
    def taille(self):
        return self.r.choices(['pierre','gres','clair','froid'],[.49,.11,.21,.19])[0]
    def pierre(self,P,x,X,z,Z,d,D,m=None,b=.012):
        self.bloc(P,x+.003,X-.003,z+.003,Z-.003,m or self.taille(),d+self.r.uniform(-.004,.004),D,self.r.uniform(.68,1.16),b)
    def pan(self,P,x,X,z,Z,trous,m,d=0):
        # Découper par lits horizontaux. Aucune surface opaque devant les fenêtres.
        levels=sorted({z,Z}|{b for a in trous for b in a[2:] if z<b<Z})
        for h,H in zip(levels,levels[1:]):
            l=x
            for q,Q,w,W in sorted(trous):
                if not w<(h+H)/2<W or q>=X or Q<=x:continue
                self.plaque(P,l,min(q,X),h,H,m,d)
                l=max(Q,l)
            self.plaque(P,l,X,h,H,m,d)
    def moellons(self,P,x,X,z,Z,pas=.237,grosseur=.48,prof=.04,choix=None):
        # Lits de granite irréguliers. Le joint reste en retrait.
        n=max(1,round((Z-z)/pas));h=(Z-z)/n
        g=self.r
        for i in range(n):
            bas=z+i*h;haut=bas+h
            u=x
            while u<X-.02:
                w=g.uniform(.62,1.5)*grosseur*(.7 if u==x and i%2 else 1.)
                U=min(u+w,X)
                if X-U<.165:U=X
                if U-u<.07:break
                v=.006;dw=g.uniform(.004,.011);a=g.uniform(-.028,.028)
                poly=[(u+dw,bas+v),(U-dw,bas+v+g.uniform(-.009,.009)),(U-dw-a,haut-v-g.uniform(-.008,.008)),(u+dw+a,haut-v)]
                m=choix or g.choices(['pierre','gres','clair','froid'],[.36,.16,.15,.33])[0]
                self.prisme(P,poly,m,-prof*g.uniform(.46,1.18),.024,g.uniform(.48,1.075),g.uniform(.009,.032))
                self.recensement['moellons']+=1
                u=U
    def bande(self,P,x,X,z,h=.13,d=-.071,m=None):
        a=x
        while a<X-.02:
            b=min(a+self.r.uniform(.65,1.35),X)
            if X-b<.19:b=X
            self.pierre(P,a,b,z,z+h,d,.036,m,.007);a=b
    def chaine(self,P,x,sens,z,Z):
        n=round((Z-z)/.395)
        for i in range(n):
            x2=x+sens*(.47 if i%2 else .65)
            self.pierre(P,min(x,x2),max(x,x2),z+(Z-z)*i/n,z+(Z-z)*(i+1)/n,-.047,.04)
    def tuyau(self,P,u,bas,haut):
        A=P(u,bas,-.144);B=P(u,haut-.29,-.144)
        self.tube(A,B,.061)
        self.tube(B,P(u,haut-.065,-.304),.061)
        self.tube(P(u,haut-.07,-.304),P(u,haut+.018,-.304),.087)
        for j in range(int((haut-bas)/2.45)+1):
            h=bas+.11+j*2.38
            self.tube(P(u,h,-.144),P(u,h+.058,-.144),.074,'fer')
            self.bloc(P,u-.098,u+.098,h-.022,h+.059,'fer',-.125,.012)
        self.tube(P(u,bas+.04,-.144),P(u,bas-.06,-.217),.068)
    def baie(self,P,b,nom,large=False):
        x,X,z,Z=b;w=X-x;h=Z-z;c=(X+x)/2
        petit=w<.78
        self.recensement['baies'].append([nom,round(c,3),round(w,3),round(z,3),round(Z,3)])
        # Le tableau est en pierre. L’huisserie porte son vitrage à 28 cm du nu.
        n=3 if petit else 7
        e=.163 if petit else .225
        for sens,o in [(-1,x),(1,X)]:
            for j in range(n):
                W=e*(1 if j%2==0 else self.r.uniform(1.48,1.86))
                self.pierre(P,min(o,o+sens*W),max(o,o+sens*W),z+j*h/n,z+(j+1)*h/n,-.021,.347,b=.008)
        self.pierre(P,x-e-.073,X+e+.073,Z,Z+(.19 if petit else .28),-.047,.35,'clair',.009)
        self.pierre(P,x-e-.018,X+e+.018,z-.13,z,-.096,.38,'clair',.009)
        self.bloc(P,x-e-.02,X+e+.02,z-.041,z+.009,'pierre',-.115,.305,.82,.005)
        self.bloc(P,x-.03,X+.03,z-.02,Z+.02,'fond',.674,.721)
        self.bloc(P,x+.019,X-.019,z+.019,Z-.019,'voile',.569,.579,self.r.uniform(.72,1))
        f=.274+self.r.uniform(-.014,.016)
        # Revers sombre autour du châssis, visible dans les vues de trois quarts.
        for l in [x,X]:self.bloc(P,l-.018,l+.018,z,Z,'bois',.241,.70)
        for l in [z,Z]:self.bloc(P,x-.013,X+.013,l-.017,l+.017,'bois',.242,.70)
        nx,nz=(2,2)if petit else(4,8)
        for j in range(nx+1):
            t=x+(X-x)*j/nx
            ep=.044 if j in (0,nx) else(.027 if j==2 else .011)
            start=max(t-ep,x-.005);end=min(t+ep,X+.005)
            self.bloc(P,start,end,z,Z,'blanc',f-(.04 if ep>.025 else .027),f+.026)
        for j in range(nz+1):
            t=z+j*h/nz
            ep=.044 if j in (0,nz) else (.021 if j==4 else .011)
            self.bloc(P,x,X,max(z-.004,t-ep),min(Z+.004,t+ep),'blanc',f-.024,f+.025)
        for j in range(nx):
            for k in range(nz):
                y=f+self.r.uniform(.0005,.004)
                self.bloc(P,x+w*j/nx+.004,x+w*(j+1)/nx-.004,z+h*k/nz+.004,z+h*(k+1)/nz-.004,'verre',y,y+.004)
        if not petit and z<13.5:
            for i in range(5):
                u=c+(i-2)*.168
                self.tube(P(u,z,.121),P(u,Z,.121),.0125,'fer',8)
            for j in [.28,.7]:
                self.tube(P(x,z+j*h,.127),P(X,z+j*h,.127),.014,'fer',7)
    def rendre(self):
        bilan={}
        for k,(pts,faces,mats,tons) in self.lots.items():
            if len(faces)==0:continue
            me=bpy.data.meshes.new('Les Fanils • '+k)
            me.from_pydata(pts,[],faces);me.update()
            if me.validate(verbose=False):raise AssertionError(k)
            slots=list(dict.fromkeys(mats))
            for t in slots:me.materials.append(self.mats[t])
            me.polygons.foreach_set('material_index',[slots.index(n) for n in mats])
            nu=me.color_attributes.new(name='Nuance',type='FLOAT_COLOR',domain='CORNER')
            vals=[]
            for a,f in zip(tons,faces):vals.extend([a,a,a,1]*len(f))
            nu.data.foreach_set('color',vals)
            o=bpy.data.objects.new(me.name,me);self.coll.objects.link(o)
            o['origine']='Fanils • restitution extérieure V38'
            bilan[k]=[len(pts),len(faces)]
        return bilan

