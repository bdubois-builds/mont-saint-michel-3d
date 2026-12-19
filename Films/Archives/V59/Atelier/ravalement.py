"""Rives, lin, ferronnerie et petits jardins de fenêtres. Implantations en mètres dans la V58."""
from commun import *
import random,math,collections
from math import tau,pi
V=Vector
Z=V((0,0,1))
def revetements():
    def creer(n,c,grain,rug=.69,metal=0.0):
        m=bpy.data.materials.new('V59 • '+n);m.use_nodes=True;m.diffuse_color=(*c,1)
        nt=m.node_tree
        bs=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED')
        bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rug
        def noeud(k,x,y):
            q=nt.nodes.new('ShaderNode'+k);q.location=(x,y);return q
        a=noeud('NewGeometry',-1120,50)
        b=noeud('TexNoise',-875,50);b.inputs['Scale'].default_value=grain;b.inputs['Detail'].default_value=4.2
        nt.links.new(a.outputs['Position'],b.inputs['Vector'])
        ramp=noeud('ValToRGB',-610,120).color_ramp
        for k,u in enumerate([.47,1.39]):
            e=ramp.elements[k];e.position=(.20,.80)[k];e.color=(*[v*u for v in c],1)
        p=next(k for k in nt.nodes if k.type=='VALTORGB')
        nt.links.new(b.outputs[0],p.inputs[0]);nt.links.new(p.outputs[0],bs.inputs['Base Color'])
        bump=noeud('Bump',-345,-165);bump.inputs['Strength'].default_value=.35;bump.inputs['Distance'].default_value=.00125
        nt.links.new(b.outputs[0],bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])
        if 'Lin' in n:bs.inputs['Sheen Weight'].default_value=.32
        return m
    return [creer(*x)for x in [
      ('Zinc plié',(.134,.143,.149),12,.5,.52),('Battue de cuivre',(.08,.09,.075),11,.56,.56),('Garde-corps forgé',(.024,.022,.019),42,.53,.51),
      ('Lin blanc',(.72,.665,.554),117),('Lin nacré',(.51,.495,.445),143),('Argile',(.32,.094,.044),29),('Buis',(.035,.095,.021),62),('Lierre',(.079,.175,.034),52),('Tendre',(.16,.265,.051),65),
      ('Géranium',(.49,.014,.018),85),('Blanc',(.88,.79,.68),70),('Rose',(.65,.12,.143),71),('Terreau',(.066,.038,.014),94),('Fenêtre close',(.026,.037,.047),5,.245,.3),('Chêne grisé',(.161,.10,.066),28),('Grès feuilleté',(.328,.262,.19),36),('Mortier sable',(.224,.202,.164),49),('Cerne',(.065,.026,.016),21)]]
class Menuisier:
    def __init__(self):
        self.pts=[];self.faces=[];self.inds=[]
    def repere(self,l,u):
        self.o=V(l);self.x=V(u).normalized();self.n=self.x.cross(Z)
    def poly(self,pts,k):
        j=len(self.pts)
        self.pts.extend([tuple(self.o+self.x*x+self.n*d+Z*z) for x,d,z in pts])
        self.faces.append(list(range(j,len(self.pts))));self.inds.append(k)
    def bande(self,x0,x1,section,k):
        j=len(self.pts);d=len(section)
        for x in [x0,x1]:
            for a,z in section:self.pts.append(tuple(self.o+self.x*x+self.n*a+Z*z))
        L=list(range(j,j+d));R=[e+d for e in L]
        # Trièdre (x, normale, z) indirect, contour de coupe antihoraire.
        self.faces.extend([L,R[::-1]]+[[L[i-1],R[i-1],R[i],L[i]]for i in range(d)])
        self.inds.extend([k]*(2+d))
    def boite(self,x,y,a,b,z,t,k):
        assert x<y and a<b and z<t
        self.bande(x,y,[(a,z),(b,z),(b,t),(a,t)],k)
    def couronne(self,x,d,z,r,h,k):
        for i in range(8):
            A=i*pi/4;B=A+pi/4
            self.poly([(x+r*cos(A),d+r*sin(A),z),(x+r*cos(A),d+r*sin(A),z+h),(x+r*cos(B),d+r*sin(B),z+h),(x+r*cos(B),d+r*sin(B),z)],k)
    def finaliser(self,c,nom,materiaux):
        mesh=bpy.data.meshes.new(nom)
        mesh.from_pydata(self.pts,[],self.faces)
        for m in materiaux:mesh.materials.append(m)
        mesh.polygons.foreach_set('material_index',self.inds)
        mesh.update()
        assert not mesh.validate(),nom
        o=bpy.data.objects.new(nom,mesh);c.objects.link(o)
        return len(mesh.polygons)
def garde(g,h,b):
    k=2;y=b+.062
    for j in (.09,h):
        g.boite(-.50*g.w,.50*g.w,y-.014,y+.014,j-.012,j+.012,k)
    for x in [-.47*g.w,.47*g.w]:
        g.boite(x-.012,x+.012,.014,y+.012,h-.021,h+.021,k)
        g.boite(x-.012,x+.012,.014,y+.012,.071,.106,k)
    for x in np.linspace(-.47*g.w,.47*g.w,round(g.w/.122)+1):
        g.couronne(x,y,.094,.008,h-.1,k)
        g.boite(x-.012,x+.012,y-.012,y+.012,h-.066,h-.048,k)
def balcon(g,b,rng):
    w=g.w*rng.uniform(.285,.385);d=b+.124
    for x in (-w*.77,w*.77):
        g.boite(x-.013,x+.013,.026,d+.128,-.042,-.023,2)
        g.boite(x-.013,x+.013,d+.11,d+.13,-.039,.057,2)
    g.bande(-w,w,[(d-.079,-.023),(d+.079,-.023),(d+.11,.14),(d-.11,.14)],5)
    g.boite(-w-.012,w+.012,d-.114,d+.114,.11,.159,5)
    g.boite(-w+.012,w-.012,d-.105,d+.105,.158,.163,12)
    fleur=rng.choice([9,9,10,11])
    for x in np.linspace(-w+.047,w-.047,round(w*9)):
        for i in range(28):
            a=rng.random()*tau;L=rng.uniform(.064,.18);k=rng.randrange(6,9)
            z=.146+rng.uniform(.01,.107);t=rng.uniform(-.084,.114)
            y=d+t
            dx,dy=L*cos(a),L*sin(a)
            P=(x+dx*.43,y+dy*.43,z+.032)
            B=(x+dx,y+dy,z+rng.uniform(-.072,.071))
            u,v=.26*dy,-.26*dx
            g.poly([(x,y,.156),(P[0]+u,P[1]+v,P[2]-.014),B,P],k)
            g.poly([P,B,(P[0]-u,P[1]-v,P[2]-.014),(x,y,.156)],k)
        for j in range(3):
            X=x+rng.uniform(-.074,.074);Y=d+rng.uniform(-.104,.11);z=rng.uniform(.295,.385)
            g.couronne(X,Y,.16,.002,z-.16,6)
            for a in np.arange(7)*2.4:
                u=X+.029*cos(a);v=Y+.029*sin(a);h=z+rng.random()*.03
                g.poly([(X,Y,z)]+[(u+.021*cos(A),v+.021*sin(A),h+.012*sin(2*A))for A in np.arange(5)*tau/5],fleur)
def vitrage(g,w,h,rng):
    k=rng.choice([3,4,4]);long=rng.uniform(.41,.63)*h
    for side in [-1,1]:
        def p(t,j):
            x=side*w*(.486-t*.227)
            return (x,.0038+.0085*(.5+.5*cos(t*6*pi)),.032+long*j*(1-.12*t+.023*sin(t*6*pi)))
        for i in range(24):
            a=i/24;b=(i+1)/24
            g.poly([p(a,0),p(a,1),p(b,1),p(b,0)],k)
def fenetre(g,w,h):
    l=w*.5
    g.boite(-l-.131,l+.131,.002,.054,-.045,h+.098,16)
    g.boite(-l,l,.053,.062,-.01,h,13)
    for x in [-l-.118,l+.019]:
        for j in range(5):
            g.boite(x,x+.106,.028,.116,j*h/5+.004,(j+1)*h/5-.004,15)
    g.boite(-l-.15,l+.15,.016,.135,h,h+.135,15)
    g.boite(-l-.133,l+.133,.002,.186,-.098,.01,15)
    for x in (-l,0,l):g.boite(x-.021,x+.021,.05,.092,0,h,14)
    for y in np.linspace(.021,h-.02,5):g.boite(-l,l,.065,.086,y-.016,y+.016,14)
    for x in (-l-.009,l+.009):g.boite(x-.02,x+.02,.085,.105,0,h,17)
def construire(s,coll):
    rentrees=lire(D/'sondages.json')
    mats=revetements()
    compte=collections.Counter();fiches={};lots={};prot=[3,7,10,31,80,81,88,89,90,91]
    for ob in s.objects:
        if not ob.hide_render and ob.name[:3].isdigit() and ob.name[3:6]=='   ' and any(k.name=='Maisons'for k in ob.users_collection):
            fiches[ob.name]=collections.Counter()
    for nom,num,parent,l,u,w,h,typ,(haut,bas,sol) in rentrees:
        assert s.objects[nom].parent.name==parent and parent in fiches
        rec=fiches[parent];rec['mesures']+=1
        if typ=='Com':rec['vitrines_reservees']+=1;continue
        if not haut[0].startswith('Vitrage et détails') or bas[0]!=nom or not (.50<bas[1]<.67 and .25<w<1.65 and .56<h<2.4):
            rec['habillages_preserves']+=1;continue
        par=int(parent[:3]);rng=random.Random(59000000+par*33000+num)
        g=lots.setdefault(par,Menuisier());g.repere(l,u);g.w=w
        b=.68-bas[1]+.017
        # Rejet d’eau rabattu à l’extérieur de la traverse existante.
        g.bande(-w*.487,w*.487,[(.024,.018),(b+.008,.009),(b+.008,-.012),(b+.015,-.012),(b+.015,.015),(.024,.028)],0 if par%4 else 1)
        rec['rejets']+=1
        if par in prot or w<.51 or h<.81 or sol[1]<1.08:continue
        r=rng.random()
        if r<.31:
            vitrage(g,w,h,rng);rec['voilages']+=1
        if sol[1]>2.45 and h>1.29 and r>.81:
            garde(g,min(.425,h*.27),b);rec['barres']+=1
        elif sol[1]<5.9 and .565<r<.725:
            balcon(g,b,rng);rec['jardinieres']+=1
    # Deux petits volumes de cour sans vitrage. Baies restituées sur les seules faces dégagées.
    # Les rayons de contrôle sont conservés dans appuis.json.
    etude=lire(D/'appuis.json')
    for k,ref,face,f,z,w,h in [(69,'58',8,.32,18.07,.686,.975),(69,'58',8,.717,18.07,.686,.975),(69,'58',21,.758,19.11,.62,.949),(71,'60',14,.502,19.16,.745,1.23)]:
        parent=next(n for n in fiches if n.startswith('%03d '%k))
        ob=s.objects[parent]
        a,b,c,d=[ob.matrix_world@ob.data.vertices[i].co for i in ob.data.polygons[face].vertices]
        assert etude[ref][str(face)][1][1][1]>.4 and z+h+.141<d.lerp(c,f).z
        p=a.lerp(b,f);p.z=z
        g=lots.setdefault(k,Menuisier());g.repere(p,b-a);fenetre(g,w,h)
        fiches[parent]['petits_chassis']+=1
    for k,g in lots.items():compte['faces']+=g.finaliser(coll,'V59 • %03d • Menuiseries et ferrures'%k,mats)
    for val in fiches.values():compte.update(val)
    assert len(fiches)==76
    print('Façades',compte,flush=True)
    return dict(total=compte,maisons=fiches,observation='Les appuis, tentures et pots sont une évocation localisée. Les quatre petits châssis de cour sur 069 et 071 sont hypothétiques. Les ouvertures au droit de retours et boiseries complexes sont préservées.')

