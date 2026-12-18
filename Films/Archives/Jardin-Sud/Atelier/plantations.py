"""Végétaux fixes en volume. Le feuillage et les fleurs sont des propositions de saison."""
from pierre import Lot, niveau, rive, chemin, bord, sin, cos, pi, sqrt, random, bpy

def tons(mats):
    for genre,couleurs in {
        'feuille':[(.016,.051,.011),(.026,.094,.013),(.061,.146,.026),(.108,.19,.034),(.120,.212,.060)],
        'fleur':[(.44,.475,.199),(.821,.81,.632),(.86,.805,.73)],
        'if':[(.012,.041,.010),(.024,.062,.012),(.045,.091,.016),(.069,.13,.035)],
        'brin':[(.043,.085,.014),(.056,.108,.012),(.105,.178,.021),(.138,.203,.023),(.224,.228,.061),(.301,.239,.088)],
        'rameau':[(.077,.044,.017)],
        'sable':[(.153,.118,.083),(.256,.19,.12),(.474,.408,.296),(.388,.341,.26)],
    }.items():
        for i,c in enumerate(couleurs):
            mat=bpy.data.materials.new('Sud • '+genre+' '+str(i+1))
            mat.diffuse_color=(*c,1)
            mat.use_nodes=True
            bs=mat.node_tree.nodes.get('Principled BSDF')
            bs.inputs['Base Color'].default_value=mat.diffuse_color
            bs.inputs['Roughness'].default_value=.78
            if genre in ('feuille','if','brin'):
                bs.inputs['IOR'].default_value=1.36
                nt=mat.node_tree
                trans=nt.nodes.new('ShaderNodeBsdfTranslucent')
                trans.location=(-64,-380);trans.inputs['Color'].default_value=(*c,1)
                mix=nt.nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=.18
                mix.location=(351,170);nt.nodes.get('Material Output').location=(615,170)
                nt.links.new(bs.outputs[0],mix.inputs[1]);nt.links.new(trans.outputs[0],mix.inputs[2])
                nt.links.new(mix.outputs[0],nt.nodes.get('Material Output').inputs[0])
            mats[genre,i]=mat

def tige(g,a,b,r):
    i=len(g.v)
    for s,(x,y,z) in enumerate((a,b)):
        for j in range(5):
            k=2*pi*j/5
            g.v.append((x+r*cos(k),y+r*sin(k),z))
        r*=.28
    for j in range(5):
        u=i+j;v=i+(j+1)%5
        g.face((u,v,v+5,u+5),('rameau',0))

def feuille(g,x,y,z,a,l,w,h,key):
    # Nervure en relief, revers visible, pointe retombante.
    dx,dy=cos(a),sin(a)
    i=len(g.v)
    u,v=x+.46*dx*l,y+.46*dy*l
    g.v.extend([(x,y,z),(u+w*dy,v-w*dx,z+h*.57+.19*w),
                (x+l*dx,y+l*dy,z+h),(u-w*dy,v+w*dx,z+h*.41+.35*w),
                (u,v,z+h*.55+.64*w)])
    for j in range(4):g.face((i+j,i+(j+1)%4,i+4),key)

def fleuron(g,x,y,z,rng):
    for j in range(21):
        a=j*2.39996
        r=.063*sqrt((j+.2)/21)
        x1,y1,z1=x+r*cos(a),y+r*sin(a),z+sqrt(.064**2-r*r)*.84+rng.uniform(-.008,.008)
        teinte=('fleur',rng.choice((0,1,1,2)))
        for k in range(4):
            t=k*pi/2+a
            dx,dy=.016*cos(t),.016*sin(t)
            g.quad([(x1,y1,z1),(x1+.55*dx+.46*dy,y1+.55*dy-.46*dx,z1+.006),
                (x1+dx,y1+dy,z1+.005),(x1+.55*dx-.46*dy,y1+.55*dy+.46*dx,z1+.006)],teinte)

def massif(g,u,v,rayon,h,rng,floraison=True):
    z=niveau(u,v)-.02
    for j in range(120):
        a=j*2.39996+rng.uniform(-.18,.18);b=rng.uniform(-.84,1.)
        r=rayon*sqrt(1-b*b)*rng.uniform(.74,1.01)
        x=u+r*cos(a);y=v+r*sin(a)*.79
        haut=z+h*(.61+.34*b)*rng.uniform(.89,1.09)
        tige(g,(u+rng.uniform(-.20,.20),v+rng.uniform(-.16,.16),z),(x,y,haut),.012)
        for k in range(42):
            az=a+k*2.39996;l=rng.uniform(.071,.16)
            d=rng.uniform(.02,.205)
            X=x+d*cos(az);Y=y+d*sin(az)
            H=haut+rng.uniform(-.206,.094)
            feuille(g,X,Y,H,az+rng.uniform(-.88,.88),l,l*.30,rng.uniform(-.092,.046),('feuille',rng.randrange(5)))
        if floraison and b>-.18 and rng.random()<.39:
            fleuron(g,x+.192*cos(a),y+.192*sin(a),haut+.139,rng)

def bosquet(g,rng):
    # Écran dense au retour oriental. La silhouette reste en retrait de l'allée.
    for j in range(9):
        massif(g,25.55+.095*sin(j*2.),-.71+j*.393,.70,2.3+.10*sin(j),rng,False)
    u=19.6;v=9.6;z=niveau(u,v)-.03
    tige(g,(u,v,z),(u+.19,v+.06,z+5.9),.191)
    for j in range(500):
        k=j/500;a=j*2.39996+rng.uniform(-.15,.15)
        r=1.89*(1-k)**.71*rng.uniform(.54,1.04)
        x=u+k*.19+r*cos(a);y=v+r*.82*sin(a)
        h=z+.6+5.31*k+rng.uniform(-.11,.11)
        tige(g,(u+k*.19,v,max(z,h-.59)),(x,y,h),.026)
        for i in range(30):
            t=a+2.4*i;d=rng.uniform(.015,.26)
            X=x+cos(t)*d;Y=y+sin(t)*d;H=h+rng.uniform(-.28,.109)
            feuille(g,X,Y,H,t,.146,.041,rng.uniform(.096,.30),('if',rng.randrange(4)))

def pre(g,rng):
    for i in range(21000):
        u=rng.uniform(-7.54,26.15)
        bas=chemin(u)+.102;haut=bord(u)-.38
        if u>24.5:bas=max(bas,.09)
        proche=i<5800
        v=bas+rng.random()**2*.32 if proche else rng.uniform(bas+.036,haut)
        n=rng.randint(3,6);m=rng.choice((0,1,1,2,2,2,3,4))
        for j in range(n):
            x=u+rng.uniform(-.026,.026);y=v+rng.uniform(-.016,.024)
            z=niveau(x,y)+.007
            h=rng.uniform(.025,.067) if proche else rng.uniform(.017,.043)
            a=rng.random()*2*pi;dx=cos(a);dy=sin(a)
            l=h*rng.uniform(.14,.98);w=rng.uniform(.0018,.0041)
            key=('brin',max(0,m+rng.choice((-1,0,0,1))))
            g.quad([(x+w*dy,y-w*dx,z),(x+l*dx,y+l*dy,z+h),(x-w*dy,y+w*dx,z)],key)

def gravier(g,rng):
    for j in range(4400):
        u=rng.uniform(-5.45,24.36)
        v0=rive(u)+.46;v1=chemin(u)
        if v1<v0:continue
        t=rng.random()
        v=v0+(v1-v0)*(t if j%2 else 1-t**2.8)
        z=niveau(u,v)-.002
        a=rng.random()*pi;r=rng.uniform(.004,.022)
        h=r*.46+.003;key=('sable',rng.randrange(4));k=len(g.v)
        g.v.append((u,v,z+h))
        for i in range(4):
            l=r*rng.uniform(.65,1.25)
            g.v.append((u+l*cos(a+i*pi/2),v+l*sin(a+i*pi/2),z))
        for i in range(4):g.face((k,k+1+i,k+1+(i+1)%4),key)

def plantations(col,mats):
    tons(mats)
    rng=random.Random(90854)
    emprises=[(10.1,.78,1.39),(17.48,.84,1.48),(23.66,.66,1.29)]
    for i,(u,r,h) in enumerate(emprises):
        g=Lot()
        massif(g,u,rive(u)+1.19,r,h,rng)
        massif(g,u+(.67 if i==0 else -.54),rive(u)+1.15,r*.55,h*(.51 if i==0 else .67),rng,i==1)
        g.v=[(x+.085*sin(6*y+z),y,z+.063*sin(4*x+5*y)*min(1,max(0,z-niveau(x,y)))) for x,y,z in g.v]
        g.poser(col,'Massif fleuri %d'%(i+1),mats)
    compte={}
    for fn,nom in ((bosquet,'Haie du retour et arbre fastigié'),(pre,'Brins de pelouse et lisières'),(gravier,'Gravillons de surface')):
        g=Lot();fn(g,rng)
        g.poser(col,nom,mats)
        compte[fn.__name__]=len(g.f)
    return dict(massifs=len(emprises),brins=compte['pre'],gravillons=compte['gravier']//4)
