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
    t=Taille(avant(28),'V • Neuf marches entre vestibule et Trente-Cierges',
             ['TC • Parois du passage et reprise arrondie','TC • Seuils du passage'])
    F=lambda x,y,z:(x,centre(x)+y,z)
    G=lambda x,y,z:F(x,y,z+rampe(x))
    palier(t,F,2.10,nez[0],.966,-.001)
    palier(t,F,nez[-1]+.17,6.558,.966,DZ-.002)
    for k,x in enumerate(nez):
        z=(k+1)*H
        v=.33 if k<N-1 else .174
        bloc(t,F,x+.009,x+v+.011,-.958,.958,z-.39,z-.044,taille,3)
        # Le dernier nez rejoint les dalles du repos haut.
        lits=[]
        for y in lin(-.957,.957,16):
            us=.0048*max(0,1-(y/.96)**2)**2
            lits.append([F(x+dx,y,z+dz) for dx,dz in [
                (-.005,-.187),(-.005,-.018-us),(.009,-us),(.055,-us*.75),
                (v-.003,-.001), (v-.003,-.093),(.012,-.093),(.012,-.187)]])
        t.pierre(lits,pave)
    parois(t,G,2.298,6.581,.93,-.38,2.023)
    voute(t,G,2.309,6.571,.94,1.924,'Parement',[2.79,6.104])
    return t.fin()
def sud():
    lot=['CR • Parements de la chambre et du retour','CR • Seuils, dallage et piédroits']
    t=Taille(avant(24),'V • Palier du déambulatoire • côté Saint-Martin',lot)
    F=lambda y,x,z:(5.662+x,y,z+.758)
    palier(t,F,5.298-DS-.002,5.3,.878,0)
    # Le mur de retour est plus long du côté occidental.
    for d,b in ((-1,5.22),(1,4.566)):
        a=4.533-DS
        bloc(t,F,a,b,d*.878,d*1.07,-.214,3.374,joint)
        for z,h in tranches(-.214,3.35,.222):
            for x,y in tranches(a,b,.48):
                bloc(t,F,x,y,d*(.864+tirage.uniform(-.005,.006)),d*.978,z,h,moellon)
    bloc(t,F,4.51-DS,4.565,-.96,.96,3.212,3.431,'Blocage et chaux usés')
    voute(t,F,4.528-DS,4.55,.874,2.337,'Blocage et chaux usés',[])
    a=t.fin()
    t=Taille(avant(24),'V • Retour ouest vers la Roue',lot)
    F=lambda y,x,z:(-10.91+x,y,z+1.225)
    u,v=-.34-DS,-.34
    palier(t,F,u-.002,v+.002,.935,0.)
    parois(t,F,u-.008,v+.008,.92,-.175,3.413)
    bloc(t,F,u-.015,v+.015,-.957,.957,3.314,3.49,'Blocage et chaux usés')
    voute(t,F,-1.17-DS,.45,.928,2.035,'Blocage et chaux usés',[(u+v)/2])
    return a,t.fin()

