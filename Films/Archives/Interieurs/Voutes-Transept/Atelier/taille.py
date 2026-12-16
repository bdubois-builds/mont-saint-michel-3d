"""Maçonneries ajoutées. Une maille par ensemble, un élément fermé par pierre."""
from parametres import *
import bmesh,random
from math import sin,cos,pi
tirage=random.Random(393478)
def lin(a,b,n):return [a+(b-a)*i/n for i in range(n+1)]
class Taille:
    def __init__(self,rep,nom,lot):
        self.v=[];self.f=[];self.col=[];self.mm=[];self.nom=nom;self.rep=rep
        self.mat=[]
        for n in lot:
            for m in scene(0).objects[n].data.materials:
                if m not in self.mat:self.mat.append(m)
    def pierre(self,lits,mat):
        i=next(i for i,m in enumerate(self.mat) if m.name.endswith(' • '+mat))
        k=len(lits[0]);a=len(self.v);u=tirage.uniform(.82,1.13);b=tirage.uniform(.959,1.039)
        self.v.extend(t for lit in lits for t in lit)
        self.col.extend([(u*b,u,u/b,1.)]*(len(lits)*k))
        f=[list(range(a,a+k))[::-1],list(range(len(self.v)-k,len(self.v)))]
        for m in range(len(lits)-1):
            l=a+k*m
            for j in range(k):
                s=l+(j+1)%k
                f.append((l+j,s,s+k,l+j+k))
        self.f.extend(f);self.mm.extend([i]*len(f))
    def fin(self):
        me=bpy.data.meshes.new(self.nom)
        me.from_pydata(self.v,[],self.f)
        for m in self.mat:me.materials.append(m)
        me.polygons.foreach_set('material_index',np.array(self.mm,'i'))
        me.color_attributes.new(name='assise',type='FLOAT_COLOR',domain='POINT').data.foreach_set('color',np.array(self.col,'f').ravel())
        bm=bmesh.new();bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(me);bm.free();me.update()
        o=bpy.data.objects.new(self.nom,me);o.parent=self.rep
        mod=o.modifiers.new('Usure des arêtes','BEVEL')
        mod.width=.0026;mod.segments=2;mod.angle_limit=.42;mod.use_clamp_overlap=False
        o['Statut']='Restitution de travail • tracé et appareil hypothétiques'
        return o
joint='Mortier clair';moellon='Petit appareil à la chaux';taille='Granit taillé'
lit='Joints du sol';pave='Dalles de granit';arc='Granit des claveaux'
def tranches(a,b,p,d=.006):
    n=max(1,round((b-a)/p))
    t=[a]+[a+(b-a)*(i+tirage.uniform(-.26,.26))/n for i in range(1,n)]+[b]
    return [(x+d/2,y-d/2) for x,y in zip(t,t[1:])]
def bloc(t,F,a,b,r,s,z,h,m,n=1):
    t.pierre([[F(u,v,w) for v,w in [(r,z),(s,z),(s,h),(r,h)]] for u in lin(a,b,n)],m)
def palier(t,F,a,b,l,z):
    bloc(t,F,a,b,-l,l,z-.20,z-.012,lit,6)
    for x,y in tranches(a,b,.475,.003):
        for r,s in tranches(-l,l,.62,.004):
            bloc(t,F,x,y,r,s,z-.081,z+tirage.uniform(-.002,0),pave,2)
def parois(t,F,a,b,l,z,h):
    for d in [-1,1]:
        bloc(t,F,a,b,d*(l+.014),d*(l+.24),z,h,joint,22)
        for p,q in tranches(z,h,.225,.008):
            for x,y in tranches(a,b,.45):
                bloc(t,F,x,y,d*(l+tirage.uniform(-.004,.003)),d*(l+.104),p,q,moellon,3)
def voute(t,F,a,b,l,z,parement,anneaux):
    def voussoir(x,y,r,R,i,j,m,n):
        t.pierre([[F(u,v*cos(k),z+v*sin(k)) for v,k in [(r,i),(R,i),(R,j),(r,j)]] for u in lin(x,y,n)],m)
    for k in range(17):
        i=k*pi/17;j=(k+1)*pi/17
        voussoir(a,b,l+.015,l+.24,i,j,joint,22)
        for x,y in tranches(a,b,.412):
            voussoir(x,y,l,l+.121,i+.003,j-.003,parement,3)
        for u in anneaux:
            voussoir(u-.114,u+.114,l-.083,l+.136,i+.0018,j-.0018,arc,3)
    for u in anneaux:
        for d in [-1,1]:
            bloc(t,F,u-.143,u+.143,d*(l-.112),d*(l+.089),z-.074,z+.016,arc,2)
            for p,q in tranches(-.106,z-.073,.34,.003):
                bloc(t,F,u-.114,u+.114,d*(l-.083),d*(l+.111),p,q,taille,3)
def degre():
    t=Taille(avant(28),'VT • Dix-sept marches vers les Trente-Cierges',[ESC])
    F=lambda x,y,z:(x,centre(x)+y,z)
    G=lambda x,y,z:F(x,y,z+rampe(x))
    palier(t,F,2.10,nez[0],.966,-.001)
    palier(t,F,nez[-1]+.17,6.558,.966,DZ-.002)
    for k,x in enumerate(nez):
        z=(k+1)*H
        v=pas if k<N-1 else .174
        bloc(t,F,x+.009,x+v+.011,-.958,.958,z-.39,z-.044,taille,3)
        # Le dernier nez rejoint les dalles du repos haut.
        lits=[]
        for y in lin(-.957,.957,16):
            us=.0048*max(0,1-(y/.96)**2)**2
            lits.append([F(x+dx,y,z+dz) for dx,dz in [
                (-.005,-.202),(-.005,-.018-us),(.009,-us),(.055,-us*.75),
                (v-.003,-.001), (v-.003,-.093),(.012,-.093),(.012,-.202)]])
        t.pierre(lits,pave)
    parois(t,G,2.298,6.581,.93,-.38,2.023)
    voute(t,G,2.309,6.571,.94,1.924,'Parement',[2.79,6.104])
    return t.fin()

def passage(S):
    t=Taille(S,'VT • Seuils de Saint-Martin',['V • SM • Retours et impostes','V • CR • SM • Joints • corps des murs'])
    # Niveaux dans le repère mobile du sanctuaire.
    gran='Granit blond et gris'; pav='Pavés polis par le passage';cle='Claveaux de granit taillé'
    F=lambda x,y,z:(x,y,z)
    def dalle(a,b,l,r,z):
        bloc(t,F,a,b,l,r,z-.266,z-.014,gran)
        for u,v in tranches(a,b,.46,.003):
            for j,k in tranches(l,r,.583,.004):bloc(t,F,u,v,j,k,z-.116,z+tirage.uniform(-.0018,0),pav)
    def marche(a,b,l,r,z,h):
        bloc(t,F,a+.002,b-.002,l,r,z-.315,z-.036,gran)
        for m,n in tranches(l,r,.74,.003):
            t.pierre([[(u,v,z+k) for u,k in [(a+.001,-.078),(b+.006,-h-.014),(b+.006,-.021),(b-.004,-.005),(a+.001,-.001)]] for v in [m,n]],cle)
    # Cinq marches de 29 cm entre le coude et le seuil du chœur bas.
    base=.756-HAUSSE
    dalle(3.86,6.537,2.125,5.299,base)
    for i in range(5):
        a=3.738+i*.29
        marche(a,a+.29,2.423,3.707,i*base/5,-base/5)
    # Prolonger l'appareil sous les anciens piédroits du retour.
    for x,X,y,Y in [(3.65,6.59,2.206,2.418),(3.65,4.79,3.711,3.915),
                     (6.419,6.59,2.187,5.22),(4.682,4.807,3.701,5.299)]:
        for z,q in tranches(base-.139,.717,.235,.005):
            for u,v in tranches(x,X,.484,.004):bloc(t,F,u,v,y,Y,z,q,gran)
    # Deux degrés dans le sens de la sortie. La chambre puis la Roue restent en place.
    b=1.225-HAUSSE
    dalle(-6.656,-4.674,-3.353,-1.113,0)
    dalle(-7.093,-6.656,-3.36,-1.11,0)
    dalle(-7.502,-7.093,-3.36,-1.11,b/2)
    dalle(-8.065,-7.502,-3.36,-1.11,b)
    return t.fin()
