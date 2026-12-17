"""Construire les supports de plantation à partir des triangles livrés."""
from matiere import *
import bisect
from mathutils import Vector
appuis=[]
def charge():
    # Les appuis sont communs au montage complet et au secteur.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str(src),link=False)as (a,b):
        b.objects=[n for n in a.objects if n in ['Versants et grève du Mont','Pavés et marches • réseau public','Murets, terrasses et garde-corps'] or n.startswith(('V29 • Parement •','V29 • Pelouse,','V29 • Terreau •'))and '.001' not in n]
    return cartes(b.objects)

def cartes(objets):
    arbres={}
    for o in objets:
        me=o.data
        v=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',v)
        M=np.array(o.matrix_world)
        v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
        f=np.empty(len(me.loop_triangles)*3,'i');me.loop_triangles.foreach_get('vertices',f);f=f.reshape(-1,3)
        if o.name.startswith('V29 • Pelouse,'):
            q=np.empty(len(f),'i')
            me.loop_triangles.foreach_get('material_index',q)
            i=next(i for i,m in enumerate(me.materials) if m.name.endswith('• Pelouse'))
            f=f[q==i]
        else:
            k=v[f];f=f[((k.max(1)>[50,12,17])&(k.min(1)<[109,73,52])).all(1)]
        sel,inv=np.unique(f.ravel(),return_inverse=True)
        arbres[o.name]=BVHTree.FromPolygons(v[sel].tolist(),inv.reshape(-1,3).tolist(),all_triangles=True)
    return arbres

class Mur:
    def __init__(self,p,i):
        self.v=[V(v) for v in p];self.i=i
        tang=[V((b.x-a.x,b.y-a.y,0)).normalized() for a,b in zip(self.v,self.v[1:])]
        self.normal=[];self.d=[0.]
        for j,v in enumerate(self.v):
            a,b=tang[max(0,j-1)],tang[min(j,len(tang)-1)]
            self.normal.append(Z.cross(a+b)/(1.+a.dot(b)))
            if j:self.d.append(self.d[-1]+(v-self.v[j-1]).xy.length)
        self.L=self.d[-1]
    def point(self,s,r=0,h=0):
        j=max(0,min(len(self.v)-2,bisect.bisect_right(self.d,s)-1))
        t=(s-self.d[j])/(self.d[j+1]-self.d[j])
        return self.v[j].lerp(self.v[j+1],t)+self.normal[j].lerp(self.normal[j+1],t)*r+Z*h
    def face(self,s,z,obligatoire=True):
        n=(self.point(s,-1)-self.point(s)).normalized()
        a=self.point(s,0,z)
        p,orient,i,d=self.arbre.ray_cast(a+n*.78,-n,1.3)
        if not p and obligatoire:raise ValueError((self.i,s,z))
        return p,n
    def sol(self,s,r):
        a=self.point(s,r)
        return terre(a.x,a.y)

noms=list(tab('Axes.json'))
murs=[Mur(v,i)for i,v in enumerate(tab('Axes.json').values())]
def init_sol():
    global tables,roc,chaussee,pelouse,bord
    tables=charge()
    roc=tables['Versants et grève du Mont'];chaussee=tables['Pavés et marches • réseau public'];bord=tables['Murets, terrasses et garde-corps']
    pelouse=next(v for k,v in tables.items() if k.startswith('V29 • Pelouse,'))
    for i,m in enumerate(murs):
        key='V29 • Parement • '+noms[i].split(' • ',2)[-1]
        m.arbre=tables.get(key)
    print('Données d’appui',len(tables))
def sondage(arbre,x,y):
    return arbre.ray_cast(V((x,y,70)),-Z,65)[0]
def terre(x,y):
    hits=[sondage(v,x,y) for k,v in tables.items()if k.startswith('V29 • Terreau')]
    hits.append(sondage(roc,x,y))
    return max([p for p in hits if p is not None],key=lambda p:p.z)
def pre(x,y):
    p=sondage(pelouse,x,y);assert p is not None
    return p
def ancrer(g,p,source,role,prof=.014,direction=Z):
    appuis.append([g.nom,source,role,*p,prof,*direction])
    return p-direction*prof
if __name__=='__main__':
    init_sol()
    for m in murs[:3]:
        print(m.i,m.L,'Exemple',m.face(1,-.45))
        for d in np.arange(.8,m.L,1.65):
            t=[]
            for r in ([3.4,3.77,4.15,4.65,5,5.5] if m.i==0 else [2.19,2.52,3,3.45,3.8,4.25]):
                p=m.sol(d,r);v=sondage(chaussee,p.x,p.y);q=sondage(bord,p.x,p.y)
                t.append(('%4.1f'%p.z)+('!' if q and q.z>p.z else '+' if v and v.z>=p.z else '-'))
            print(round(d,1),*t)
    print(pre(60,55))
