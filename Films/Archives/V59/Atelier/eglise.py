"""Saint-Pierre. Étude V59 autonome, d’après les ateliers du projet V23.
L’axe Y positif rejoint le chœur. Z = 0 correspond au niveau de la nef.
Sources de géométrie locales adaptées : metiers.py, porche.py, paroisse.py.
Les verres sont dessinés en géométrie. Aucune image ou police à importer.
"""
from collections import defaultdict
import random as _random
from math import pi, cos, sin, sqrt, atan2
import math
import bpy
from mathutils import Vector as V


def construire(s, coll):
    random=_random.Random(923)
    U=random.uniform
    choix=random.choice
    mats={};buf=defaultdict(lambda:[[],[],[]]);group='Pierres'
    def section(g):
     nonlocal group
     group=g
    def mat(n,col,r=.66,metal=0,scale=0,bump=.002,bois=False,emit=0):
     m=mats[n]=bpy.data.materials.new('St-Pierre • '+n);m.use_nodes=True;t=m.node_tree;bs=t.nodes['Principled BSDF']
     m.diffuse_color=(*col,1);bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=r
     if emit:bs.inputs['Emission Color'].default_value=(*col,1);bs.inputs['Emission Strength'].default_value=emit
     if scale:
        def add(typ,x,y):
            z=t.nodes.new('ShaderNode'+typ);z.location=x,y;return z
        wire=t.links.new
        coord=add('NewGeometry',-1340,0).outputs['Position']
        if bois:
            mul=add('VectorMath',-1120,0);mul.operation='MULTIPLY';mul.inputs[1].default_value=(1,13,6);wire(coord,mul.inputs[0]);coord=mul.outputs[0]
        a=add('TexNoise',-900,120);a.inputs['Scale'].default_value=scale;a.inputs['Roughness'].default_value=.7;a.inputs['Detail'].default_value=6.;wire(coord,a.inputs[0])
        c=add('ValToRGB',-670,110);wire(a.outputs[0],c.inputs[0]);ramp=c.color_ramp
        for e,x,k in zip(ramp.elements,[.28,.71],[.62,1.33]):e.position=x;e.color=(*[v*k for v in col],1)
        f=add('TexNoise',-870,-310);f.inputs['Detail'].default_value=3;f.inputs['Scale'].default_value=76 if not bois else 9;wire(coord,f.inputs[0])
        mult=add('MixRGB',-400,150);mult.blend_type='MULTIPLY';mult.inputs[0].default_value=.34;wire(c.outputs[0],mult.inputs[1]);wire(f.outputs[0],mult.inputs[2]);wire(mult.outputs[0],bs.inputs[0])
        h=add('Bump',-420,-200);wire(f.outputs[0],h.inputs['Height']);h.inputs['Distance'].default_value=bump;h.inputs['Strength'].default_value=.48;wire(h.outputs[0],bs.inputs['Normal'])
     return m
    def verre(n,c,gain):
     m=mat(n,c,.28);t=m.node_tree;bs=t.nodes['Principled BSDF'];bs.inputs['Transmission Weight'].default_value=.8;bs.inputs['IOR'].default_value=1.47
     tr=t.nodes.new('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(*c,1);tr.location=(-200,590)
     f=t.nodes.new('ShaderNodeMixShader');f.location=(300,550);f.inputs[0].default_value=.67
     t.links.new(bs.outputs[0],f.inputs[1]);t.links.new(tr.outputs[0],f.inputs[2]);t.links.new(f.outputs[0],t.nodes['Material Output'].inputs[0])
     bs.inputs['Emission Color'].default_value=(*c,1);bs.inputs['Emission Strength'].default_value=gain
    for name,base in [('Granite',(.276,.246,.222)),('Dalle',(.22,.207,.185)),('Tuffeau',(.55,.452,.32)),('Lambris',(.447,.381,.31))]:
     for j,x in enumerate([.64,.81,.93,1.03,1.14,1.3]):
        mat(name+str(j),(base[0]*x,base[1]*(x*.91+.09),base[2]*(x*.72+.28)),.49 if name=='Dalle' else .69,scale=(1.84 if name=='Lambris' else 3.3),bois=name=='Lambris')
    for name,c,r,me,sc in [('Chaux',(.57,.514,.452),.83,0,1.27),('Mortier',(.148,.134,.107),.84,0,4),('Bois',(.103,.043,.017),.4,0,1.52),('Acajou',(.153,.048,.021),.27,0,1.25),('Noyer',(.052,.023,.013),.4,0,2),('Bronze',(.32,.168,.067),.3,.71,0),('Or',(.71,.413,.102),.27,.75,0),('Fer',(.037,.036,.033),.5,.46,0),('Ivoire',(.73,.624,.447),.54,.04,0),('Rouge',(.32,.027,.013),.57,.01,1),('Schiste',(.084,.078,.068),.68,0,4)]:
     mat(name,c,r,me,sc,bois=name in ('Bois','Acajou','Noyer'))
    mat('Flamme',(1.,.495,.142),.42,emit=14)
    mat('Cristal',(.72,.726,.69),.11,.55,emit=.026)
    def stone(n='Granite'):return n+str(choix([0,1,2,2,3,3,4,5]))
    def poly(P,F,m,bevel=0):
        vs,fs,ms=buf[(group,bevel)]
        j=len(vs);vs.extend(tuple(p) for p in P);fs.extend(tuple(j+i for i in f) for f in F);ms.extend([m]*len(F))
    def quad(P,m):poly(P,[tuple(range(len(P)))],m)
    def prism(P,d,m,bevel=0):
        n=len(P);P=[V(v) for v in P];d=V(d)
        if (P[1]-P[0]).cross(P[2]-P[0]).dot(d)<0:P.reverse()
        poly(P+[v+d for v in P],[list(range(n))[::-1],list(range(n,2*n))]+[[i,(i+1)%n,(i+1)%n+n,i+n] for i in range(n)],m,bevel)
    def box(x,y,z,w,l,h,m,b=0,ang=0):
        if min(w,l,h)<=1.e-6:return
        a=V((cos(ang),sin(ang),0))*w*.5;e=V((-sin(ang),cos(ang),0))*l*.5;p=V((x,y,z))
        prism([p-a-e,p+a-e,p+a+e,p-a+e],(0,0,h),m,b)
    plombs=set()
    def rod(a,b,r,m,k=12,r2=None):
        if m=='Plomb':
            # Chaque plomb commun à deux pièces de verre n’est modélisé qu’une fois.
            cle=tuple(sorted(tuple(round(val,5)for val in v)for v in (a,b)))
            if cle in plombs:return
            plombs.add(cle)
        a,b=V(a),V(b);d=(b-a).normalized();u=d.orthogonal().normalized();v=d.cross(u);r2=r2 if r2 is not None else r
        c=[u*cos(i*2*pi/k)+v*sin(i*2*pi/k) for i in range(k)]
        poly([a+w*r for w in c]+[b+w*r2 for w in c],[list(range(k))[::-1],list(range(k,2*k))]+[[i,(i+1)%k,(i+1)%k+k,i+k] for i in range(k)],m)
    def lathe(x,y,z,Q,m,k=24):
        p=[(x+b*cos(2*pi*i/k),y+b*sin(2*pi*i/k),z+a) for a,b in Q for i in range(k)]
        fs=[[j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i] for j in range(len(Q)-1) for i in range(k)]
        poly(p,fs+[list(range(k))[::-1],list(range(len(p)-k,len(p)))],m)
    def bead(p,r,m='Or',k=9):
        lathe(*p,[(-r,.001),(-r*.68,r*.78),(0,r),(.68*r,.78*r),(r,.001)],m,k)
    def beam(p,q,d,m='Bois',side=10):
        for a,b in zip(p,q):rod(a,b,d,m,side)
    def tran(x,y,angle):
        return lambda a,b,h:(x+a*cos(angle)-b*sin(angle),y+a*sin(angle)+b*cos(angle),h)
    def arch(t,r,h,w,deep,m='Granite',cnt=23,rise=0,y=0):
        rise=rise or r
        for i in range(cnt):
            a=pi*i/cnt+.0025;b=pi*(i+1)/cnt-.0025
            p=[t((r+d)*cos(q),y-deep/2,h+(rise+d)*sin(q))for q,d in [(a,0),(a,w),(b,w),(b,0)]]
            prism(p,V(t(0,deep,0))-V(t(0,0,0)),stone(m) if m in ('Granite','Tuffeau') else m,.004 if w>.09 else 0)
    def wall(x,y,an,W,H,r,z,depth=.45,m='Chaux',base=0,rise=0):
        t=tran(x,y,an);rise=rise or r
        for v in [-1,1]:
            xp,yp,_=t(v*(W/2+r)/2,0,0);box(xp,yp,base,W/2-r,depth,H-base,m,0,an)
        for i in range(32):
            a=pi*i/32;b=pi*(i+1)/32
            P=[t(r*cos(u),-depth/2,h) for u,h in [(a,z+rise*sin(a)),(b,z+rise*sin(b)),(b,H),(a,H)]]
            prism(P,V(t(0,depth,0))-V(t(0,0,0)),m)
        return t
    def dalle(x0,x1,y0,y1,base=0,sy=.65,w=.92):
        box((x0+x1)/2,(y0+y1)/2,base-.17,x1-x0,y1-y0,.13,'Mortier')
        y=y0
        while y<y1-1e-5:
            h=min(sy*U(.82,1.2),y1-y);x=x0
            while x<x1-1e-5:
                a=min(w*U(.6,1.46),x1-x)
                if x1-x-a<.19:a=x1-x
                box(x+a/2,y+h/2,base-.067,a-.008,h-.008,.067+U(-.002,.002),stone('Dalle'),.005);x+=a
            y+=h
    def window(x,y,an,width,height,r,base,h,rich=False,depth=.47):
        t=wall(x,y,an,width,height,r,h,depth);N=7
        box(x,y,0,r*2,depth,base,'Chaux',0,an)
        box(x,y,base-.115,r*2+.28,depth+.17,.115,stone(),.012,an)
        arch(t,r,h,.155,depth+.065,'Granite',13)
        for v in (-1,1):
            for j in range(N):
                p=t(v*(r+.061),0,base+(h-base)*j/N)
                box(*p,.172,depth+.06,(h-base)/N-.004,stone(),.004,an)
    
        vitrer(t,r,h,base)
    def light(p,q,power,color=(1,.8,.58),size=1,typ='AREA',name='Rebond'):
        a=bpy.data.lights.new('St-Pierre • '+name,typ);a.energy=power;a.color=color
        if typ=='AREA':a.shape='DISK';a.size=size
        if typ=='SUN':a.angle=size
        if typ=='POINT':a.shadow_soft_size=size
        ob=bpy.data.objects.new(a.name,a);coll.objects.link(ob);ob.location=p;ob.visible_camera=False;ob.visible_glossy=False;ob.visible_transmission=False
        ob.rotation_euler=(V(q)-V(p)).to_track_quat('-Z','Y').to_euler();return ob
    c=-2.11
    def batir():
        random.seed(187)
        for i,base in enumerate([(.139,.031,.025),(.122,.028,.022),(.148,.042,.034),(.114,.024,.021)]):
            ma=mat('Carmin'+str(i),base,.54,scale=3.4,bois=True)
            # Veinage des lames verticales, en mètres.
            for no in ma.node_tree.nodes:
                if no.type=='VECT_MATH':no.inputs[1].default_value=(4.,13.,.55)
        mat('Acier bruni',(.034,.026,.025),.37,.60,8)
        mat('Grès gris',(.318,.282,.242),.73,scale=3.84,bump=.004)
        mat('Joint du seuil',(.091,.082,.062),.8,scale=13.)
        section('10  /  Porche • dalles du seuil')
        box(-5.164,c,-.188,2.793,2.576,.151,'Joint du seuil')
        for i in range(6):
            xa=-6.548+i*.462
            n=3+i%2
            for j in range(n):
                box(xa+.231,c+(j-(n-1)/2)*2.365/n,-.107,.457,2.365/n-.006,.1055+U(-.001,.001),stone('Dalle'),.004)
        box(-6.566,c,-.092,.106,1.543,.077,'Grès gris',.007)
        section('11  /  Tableaux • ébrasement et arc surbaissé')
        R=.76;H=2.3316;L=.4484
        def passage(x0,x1,r,b,h,top):
            for i in range(32):
                a=i*pi/32;d=(i+1)*pi/32
                P=[(x0,c+r*cos(q),z)for q,z in [(a,h+b*sin(a)),(d,h+b*sin(d)),(d,top),(a,top)]]
                prism(P,(x1-x0,0,0),'Grès gris' if x0< -6.5 else 'Chaux')
        passage(-6.54,-6.30,R,L,H,2.786)
        passage(-6.31,-5.48,.856,.54,H+.02,3.23)
        passage(-5.49,-4.31,1.024,.60,H+.038,3.274)
        for x0,x1,rad,n in [(-6.54,-6.30,.76,7),(-6.30,-5.48,.856,7),(-5.48,-4.32,1.023,7)]:
            for k in [-1,1]:
                for i in range(n):
                    num=2 if x1-x0>.9 or (x1-x0>.6 and i%2) else 1
                    span=(x1-x0)/num
                    for j in range(num):
                        box(x0+span*(j+.5),c+k*(rad+.121),i*.335-.005,span-.002,.244,.333,stone(),.004)
                box((x1+x0)/2,c+k*1.342,-.11,x1-x0,2*(1.342-rad-.092),3.39,'Mortier')
                # La sous-face couvre les ressauts entre les deux arcs.
                box((x1+x0)/2,c+k*(rad+.241),2.315,x1-x0,.484,.96,'Chaux')
        for x0,x1,r,h,b in [(-6.332,-6.057,.806,H,.486),(-5.598,-5.364,.839,H,.525),(-4.407,-4.247,.975,2.332,.612)]:
            arch(tran((x0+x1)/2,c,pi/2),r,h,.148,x1-x0,'Granite',15,rise=b)
        # Mur de la nef, sans remplissage à l’aplomb du passage.
        for a,b in [(-14.83,c-1.158),(c+1.158,.09)]:
            box(-4.05,(a+b)/2,-.18,.54,b-a,7.63,'Chaux')
        t=wall(-4.05,c,pi/2,2.316,7.45,.991,2.304,.54,'Chaux',0,.593)
        arch(t,.975,2.304,.265,.679,'Granite',17,rise=.59)
        for k in [-1,1]:
            for i in range(8):
                width=.224+.062*(i%2)
                box(-4.05,c+k*(.973+width/2),.288*i,width,.684,.285,stone(),.006,pi/2)
            box(-4.05,c+k*1.113,2.22,.355,.769,.095,'Grès gris',.008,pi/2)
            box(-4.05,c+k*1.105,0,.336,.772,.233,'Grès gris',.009,pi/2)
        # Deux vantaux repliés sur les tableaux, six lames par vantail. Les pentures sont en volume.
        for k in [-1,1]:
            section('12  /  Vantail '+('gauche' if k==1 else 'droit')+' • chêne carmin et ferrures')
            x=-6.359;yc=c+k*.688
            def p(u,v,z):return V((x+u,yc+k*v,z))
            def ht(u):return H-.04+L*sqrt(max(0,1-((.744-u)/.754)**2))
            for i in range(6):
                a=i*.122+.001;b=a+.12
                prism([p(u,-.026,z)for u,z in [(a,.022),(b,.022),(b,ht(b)),(a,ht(a))]],(0,.054*k,0),'Carmin'+str(choix([0,1,1,2,3])),.0033)
            for z in [.487,1.423,2.104]:
                box(x+.367,yc+k*.032,z-.056,.726,.048,.116,'Noyer',.006)
                rod(p(.008,.04,z-.109),p(.008,.04,z+.096),.033,'Acier bruni',12)
                bead(p(.008,.04,z+.096),.035,'Acier bruni')
                box(x+.321,yc-k*.033,z-.021,.624,.017,.042,'Acier bruni',.003)
                for sign in [-1,1]:
                    for u0,r in [(.205,.106),(.516,.054)]:
                        points=[]
                        for j in range(22):
                            t=j*1.57*pi/21;rr=r*(1-.44*j/21)
                            points.append(p(u0-rr*sin(t),-.043,z+sign*(r-rr*cos(t))))
                        beam(points,points[1:],.0125,'Acier bruni',7);bead(points[-1],.021,'Acier bruni')
                for u in [.058,.157,.311,.467,.596]:bead(p(u,-.045,z),.011,'Bronze')
            bead(p(.602,-.044,1.072),.036,'Bronze')
            pts=[p(.602+.059*cos(t*pi/10),-.069,1.016+.066*sin(t*pi/10))for t in range(21)]
            beam(pts,pts[1:],.009,'Bronze')
        # Petits listels et appareillage du parement intérieur, pied du mur marqué par l’humidité.
        section('13  /  Plinthes de la nef et bandeaux de pierre')
        for a,b in [(-14.62,c-1.24),(c+1.24,-.36)]:
            for z,h,ep in [(.003,.186,.056),(.187,.044,.063),(.231,.022,.036)]:
                box(-3.778,(a+b)/2,z,ep,b-a,h,'Grès gris',.004)
        # L'éclairement varie en franchissant la porte. Aucune carte lumineuse devant l’objectif.
        light((-6.62,c,1.99),(-4.3,c,.91),52,(.72,.825,1),1.2,name='Ciel diffus du parvis')
        light((-4.35,c,2.67),(-6.45,c,.68),13,(1,.675,.431),.83,name='Retour du porche')
        light((-3.13,c,3.99),(-1.61,c,.08),55,(1,.826,.663),1.75,name='Diffuse • dallage')


    # Tissus, ferronnerie, verres et bois de la nef.
    for j,k in enumerate((.63,.78,.90,1.02,1.13,1.22)):
        mat('Plafond'+str(j),(.195*k,.073*k,.028*k),.4,scale=2.,bois=True)
    mat('Passement',(.58,.414,.163),.54,.29,2.3)
    mat('Damas',(.861,.79,.654),.78,scale=33,bump=.00033)
    mat('Brun',(.058,.02,.014),.43,scale=4,bois=True)
    mat('Soie',(.49,.112,.022),.6,scale=13)
    mat('Feuille',(.042,.103,.036),.52,scale=8)
    mat('Saule',(.084,.174,.049),.49,scale=8)
    mat('Vermeil',(.672,.429,.164),.27,.744,scale=9,bump=.0004)
    mat('Étain',(.387,.369,.338),.29,.83)
    mat('Veilleuse',(.84,.13,.024),.28,emit=1.5)
    mat('Plomb',(.022,.022,.025),.46,.34)
    for n,c0 in [('Bleu roi',(.016,.044,.574)),('Lapis',(.052,.244,.862)),('Lagon',(.023,.448,.459)),('Grenat',(.516,.007,.016)),('Incarnat',(.816,.037,.026)),('Miel',(.957,.491,.04)),('Ambre',(.92,.714,.246)),('Jade',(.022,.229,.138)),('Ombre',(.094,.034,.012)),('Sable',(.687,.353,.174)),('Bulle',(.91,.935,.91)),('Brume',(.572,.793,.863)),('Aube',(.959,.892,.763))]:
        verre(n,c0,1.94 if n not in ('Bulle','Brume','Aube')else 2.79)
        m=mats[n]
        for nd in m.node_tree.nodes:
            if nd.type=='MIX_SHADER':nd.inputs[0].default_value=.59
            if nd.type=='BSDF_PRINCIPLED':nd.inputs['Roughness'].default_value=.204

    def vitrer(t,r,h,base):
        j=getattr(vitrer,'n',0)
        vitrer.n=j+1
        state=_random.Random(83+j)
        ton,pli,galon=[('Bleu roi','Lapis','Grenat'),('Grenat','Incarnat','Bleu roi'),('Jade','Lagon','Ambre'),('Bleu roi','Lapis','Miel')][j%4]
        R=r*.868
        top=h+R-base
        def p(x,z,d=0):
            return V(t(x,d,z))
        def piece(pts,m,ep=.004):
            quad(pts,m)
            for v,w in zip(pts,pts[1:]+pts[:1]):
                if (v-w).length>.0003:rod(v,w,ep,'Plomb',5)
        # Filet périphérique en pièces de verre, plombs et barlotières.
        couleurs=('Bleu roi','Bulle','Miel','Grenat','Ambre','Lapis')
        for k in [-1,1]:
            for i in range(21):
                z0=base+(h-base)*i/21
                z1=base+(h-base)*(i+1)/21
                piece([p(k*l,z)for l,z in ((R,z0),(r,z0),(r,z1),(R,z1))],couleurs[(i+j)%6])
        for i in range(32):
            piece([p(l*cos(a*pi/32),h+l*sin(a*pi/32))for l,a in ((R,i),(r,i),(r,i+1),(R,i+1))],couleurs[(i+j)%6])
        # Drapé et dais. Le contour extérieur croît avec le rayon de la verrière.
        def profil(x,q,d=0):
            return p(x*R,base+q*top,d)

        # Réseau de losanges et médaillons floraux sur les baies de la chapelle.
        if j not in (6,7,8):
            sgn=-1 if j==4 else 1
            froid=j in (1,4,5)
            palette=(['Brume','Bulle','Brume','Aube','Lagon'] if froid else ['Miel','Bulle','Ambre','Aube','Brume'])
            autre=['Grenat','Bleu roi','Lapis','Jade','Bleu roi','Jade'][j]
            nx,nz=8,18
            for i in range(nx):
                for k in range(nz):
                    def vitr(u,v):
                        return profil(-1+(i+u)*2/nx,(k+v)/nz*.724)
                    if (i+k)%2==1:
                        piece([vitr(0,0),vitr(1,0),vitr(1,1),vitr(0,1)],state.choice(palette[:4]),.003)
                    else:
                        piece([vitr(0,0),vitr(1,0),vitr(1,1),vitr(0,1)],state.choice(palette),.003)
                        piece([vitr(1,.5)+p(0,0,sgn*.005)-p(0,0),vitr(.5,0)+p(0,0,sgn*.005)-p(0,0),vitr(0,.5)+p(0,0,sgn*.005)-p(0,0),vitr(.5,1)+p(0,0,sgn*.005)-p(0,0)],autre if k%3==0 else 'Ambre',.003)
            # Les rosaces interrompent le dessin par une seconde épaisseur de repoussé.
            for j0,(z0,w)in enumerate([(.158,.443),(.387,.873),(.606,.426)]):
                z=base+z0*top
                n=12 if j0==1 else 8
                rayon=w*R
                def rp(q,u):
                    return p(rayon*u*math.cos(q*2*pi/n),z+rayon*u*math.sin(q*2*pi/n),sgn*.014)
                for l in range(n):
                    piece([rp(l,.79),rp(l,1),rp(l+1,1),rp(l+1,.79)],'Miel'if l%2 else autre,.004)
                    piece([rp(l,.79),rp(l+.5,.545),rp(l+1,.79)],'Jade' if froid else 'Grenat',.003)
                    piece([rp(l-.5,.545),rp(l,.79),rp(l+.5,.545),rp(l+.5,.227),rp(l-.5,.227)],('Lapis'if l%2==0 else 'Bleu roi')if froid else ('Grenat'if l%2 else 'Lapis'),.003)
                    piece([rp(l-.5,.227),rp(l+.5,.227),rp(0,0)],'Ambre' if l%2 else 'Bulle',.0035)
            for i in range(16):
                a,b=i*pi/16,(i+1)*pi/16
                for k in range(4):
                    def rp2(q,n):
                        return p(R*cos(q),base+.724*top+(h+R*sin(q)-base-.724*top)*n/4)
                    piece([rp2(a,k),rp2(b,k),rp2(b,k+1),rp2(a,k+1)],state.choice([autre,'Lapis','Brume','Miel','Bulle','Bulle']),.003)
            for i in range(4):
                z=base+(h-base)*(i+1)/4
                rod(p(-r,z,sgn*.029),p(r,z,sgn*.029),.012,'Fer',8)
            return

        def figure():
            levels=[(0,0),(.046,0),(.139,0),(.176,.63),(.234,.56),(.388,.43),(.493,.393),(.569,.508),(.628,.442),(.68,.136),(.724,0)]
            for a,((z0,b),(z1,e))in enumerate(zip(levels,levels[1:])):
                def rang(z,w):
                    return [-1,-.82,-.66,-w,-.58*w,-.26*w,.154*w,.277*w,.66*w,w,.66,.82,1]
                lo=rang(z0,b);hi=rang(z1,e)
                for i,(x,y,X,Y)in enumerate(zip(lo,lo[1:],hi,hi[1:])):
                    if x==y and X==Y:continue
                    pts=[profil(x,z0),profil(y,z0),profil(Y,z1),profil(X,z1)]
                    if x==y:pts.pop(0)
                    if X==Y:pts.pop()
                    if i in (0,11):m=state.choice(['Aube','Miel','Brume','Bulle'])
                    elif i in (1,10):m=state.choice(['Brume','Aube','Lapis','Bulle'])
                    elif i in (2,9):m=state.choice(['Bulle','Brume','Aube','Aube'])
                    elif a==3:m='Ambre'
                    elif a==9:m='Sable'
                    else:m=[ton,pli,ton,galon,pli,ton][i-3]
                    piece(pts,m,.0038)
        figure()
        z0=base+.724*top
        # Un pavage courbe dont le dernier rang suit le cintre.
        for i in range(32):
            a=i*pi/32
            b=(i+1)*pi/32
            zmaxa=h+R*sin(a);zmaxb=h+R*sin(b)
            for n in range(3):
                piece([p(R*cos(q),z0+(k/3)*(H-z0))for q,k,H in ((a,n,zmaxa),(b,n,zmaxb),(b,n+1,zmaxb),(a,n+1,zmaxa))],state.choice(['Bulle','Aube','Brume','Ambre','Bulle']),.0024)
        # Médaillon d’or et visage stylisé. Le relief des ornements est côté nef.
        side=-1 if j in (4,6,7,8)else 1
        def med(x,q,u,d,m,n=18):
            pts=[p(x*R+R*u*cos(2*pi*l/n),base+q*top+R*u*sin(2*pi*l/n),side*d)for l in range(n)]
            piece(pts,m,.0037)
        med(0,.734,.383,.009,'Miel')
        med(0,.734,.307,.014,'Ambre')
        med(0,.738,.201,.019,'Ombre')
        med(.014,.728,.146,.024,'Sable')
        med(.011,.087,.128,.012,ton)
        for k in (-1,1):
            a,b,c1=[profil(k*x,z,side*.012)for x,z in ((0,.944),(.667,.829),(.667,.803))]
            piece([a,b,c1,profil(0,.914,side*.012)],galon)
            for n in (1,2,3):
                med(k*.747,.112+n*.17,.067,.011,'Miel'if n%2 else galon,7)

        # Les trois verrières du chœur évoquent les manteaux et les attributs de P383.
        def applique(a,m,d=.031):
            piece([profil(x,z,side*d)for x,z in a],m,.0031)
        sens=1 if j==8 else -1
        applique([(-.445,.584),(-.145,.621),(.263,.517),(.086,.501),(-.393,.549)],pli)
        applique([(-.305,.58),(-.119,.568),(.012,.602),(.134,.598),(.126,.554),(-.011,.532),(-.247,.549)],'Sable',.034)
        applique([(-.174,.654),(.09,.686),(.233,.657),(.246,.634),(.106,.621),(-.187,.636)],'Ambre',.036)
        for k in (-1,1):
            applique([(.034*k,.583),(.13*k,.524),(.398*k,.242),(.342*k,.264)],'Lapis' if j!=6 else 'Jade',.035)
            applique([(.188*k,.49),(.132*k,.41),(.292*k,.249),(.301*k,.303)],'Bleu roi',.034)
        rod(profil(.491*sens,.19,side*.048),profil(.491*sens,.69,side*.048),.0083,'Bronze',6)
        med(.49*sens,.693,.066,.05,'Miel',9)
        med(.49*sens,.569,.08,.05,'Sable',9)
        for k in (-1,1):
            for n in range(5):
                z=.225+n*.095
                applique([(.73*k,z+.012),(.911*k,z),(.814*k,z+.037),(.72*k,z+.046)],'Miel',.035)
        for n in range(11):
            a=.083+.288*n
            zc=base+.734*top
            rod(p(.214*R*cos(a),zc+.214*R*sin(a),side*.041),p(.351*R*cos(a),zc+.351*R*sin(a),side*.041),.0028,'Plomb',5)
        for i in range(4):
            z=base+(h-base)*(i+1)/4
            rod(p(-r,z,side*.029),p(r,z,side*.029),.012,'Fer',8)

    section('01  /  Dalles, sanctuaire et marches')
    dalle(-3.78,6.69,-14.68,.18,0,.612,.84);dalle(-3.34,6.69,.18,6.67,.16,.654,.865)
    box(0,.1,0,6.76,.375,.168,'Granite4',.012)
    box(0,4.19,.16,5.81,3.42,.16,'Dalle4',.014)
    box(0,4.38,.32,5.42,3.22,.153,'Dalle2',.014)
    for z,y,l in [(.302,2.47,5.83),(.459,2.76,5.52)]:
        box(0,y,z,l,.098,.041,'Acajou',.009)
    section('02  /  Nef enduite et arc triomphal')
    for y in (-14.94,):box(0,y,-.3,8.42,.56,11.62,'Chaux')

    t=wall(0,0,0,7.85,11.5,2.42,3.34,.68)
    arch(t,2.402,3.34,.34,.806,'Granite',31)
    arch(t,2.772,3.34,.128,.748,'Granite',33)
    for sign in (-1,1):
        x=sign*2.602
        for i in range(12):box(x,0,.279*i,.412,.792,.276,stone(),.004)
        for i,(z,w) in enumerate([(0,.615),(.168,.522),(3.11,.53),(3.22,.62)]):box(x,0,z,w,.864,.135,'Granite3',.007)
        for y in (-13.02,-9.67,-6.38,-3.11):
            xp=sign*3.58
            box(xp,y,6.402,.37,.38,.63,'Granite3',.018)
            box(xp,y,6.97,.524,.499,.177,'Acajou',.013)
    for j in range(4):
        y=-1.92-j*3.66
        t=wall(3.722,y,pi/2,3.66,7.14,1.434,2.87,.512)
        arch(t,1.432,2.87,.323,.645,'Granite',21)
        for k in [-1,1]:
            for i in range(10):box(3.722,y+1.58*k,.287*i,.612,.313,.282,stone(),.005)
        window(6.932,y,pi/2,3.66,5.78,.512,1.44,3.376,True,.532)

    box(5.25,-14.8,0,4.6,.56,6.47,'Chaux')
    # Chapelle du côté sud, en retour des arcades.
    window(5.03,5.16,0,4.27,5.7,.494,2.01,4.144,True,.52)
    window(6.93,2.42,pi/2,5.,5.58,.7,1.24,3.42,True,.5)
    box(5.04,2.46,5.43,4.16,5.56,.18,'Chaux')
    t=wall(5.116,0,0,3.964,5.88,1.224,2.65,.65);arch(t,1.224,2.65,.258,.786,'Granite',23)
    section('03  /  Berceaux lambrissés et entraits')
    def berceau(w,h,r,y1,y2,nb,nt):
        # Lambris de l'intrados et liernes. Les entraits ont une vraie épaisseur.
        for a in range(nb):
            u=a*(y2-y1)/nb+y1;v=u+(y2-y1)/nb
            for i in range(nt):
                q0=i*pi/nt;q1=(i+1)*pi/nt
                def P(q,y,k=0):return ((w+k)*cos(q),y,h+(r+k)*sin(q))
                quad([P(q0,u),P(q1,u),P(q1,v),P(q0,v)],stone('Lambris'))
                rod(P(q0,u,-.012),P(q1,u,-.012),.064,'Lambris0',8)
                if i%6==0:rod(P(q0,u),P(q0,v),.029,'Lambris2',7)
        for sig in (-1,1):
            for z,b in [(h-.12,.18),(h-.25,.094),(h-.317,.047)]:
                box((w-.049)*sig,(y1+y2)*.5,z,b+.18,y2-y1,b,'Acajou',.009)

    berceau(3.19,5.525,2.589,.01,4.115,4,44)
    for y in (1.066,):
        h=6.89 if y<0 else 5.32
        box(0,y,h,7.8 if y<0 else 6.43,.193,.214,'Lambris1',.008)
        box(0,y,h-.056,7.8 if y<0 else 6.43,.226,.06,'Acajou',.007)
        rod((0,y,h),(0,y,h+(3.56 if y<0 else 2.835)),.115,'Lambris1',8)
        lathe(0,y,h-.15,[(0,.134),(.12,.192),(.34,.192),(.371,.123)],'Acajou',8)
    section('04  /  Chevet à pans et vitreries')
    # Le contour du chœur se resserre vers les trois pans. Les vitreries sont des évocations.
    path=[(-3.194,0),(-3.194,4.061),(-1.827,6.013),(1.827,6.013),(3.194,4.061),(3.194,0)]
    for i,((x1,y1),(x2,y2)) in enumerate(zip(path,path[1:])):
        x,y=(x1+x2)/2,(y1+y2)/2
        an=atan2(y2-y1,x2-x1);length=math.hypot(x2-x1,y2-y1)
        if i==2:box(x,y,.03,length+.36,.435,6.194,'Chaux',0,an)
        elif i in [1,3]:
            window(x,y,an,length,5.58,.56,1.487,4.04,True,.401)
            q=V((x*.829,y-.374,3.294));light(q,(0,1.63,1.43),72,(.665,.768,1),.834,name='Jour des pans coupés')
        elif i==0:
            window(x,y,an,length,5.585,.447,1.36,3.822,True,.45)
        else:
            t=wall(x,y,an,length,5.582,1.49,2.663,.412);arch(t,1.49,2.663,.255,.53,'Granite',21)
        if i in [1,2,3]:
            for j in range(7):
                def t(k,t):return ((x1+(x2-x1)*t)*cos(k*pi/14),4.061+((y1+(y2-y1)*t)-4.061)*cos(k*pi/14),5.52+2.602*sin(k*pi/14))
                for k in range(7):
                    quad([t(k,j/7),t(k+1,j/7),t(k+1,(j+1)/7),t(k,(j+1)/7)],stone('Lambris'))
                    if j in [0,3,6]:rod(t(k,j/7),t(k+1,j/7),.038,'Lambris1',8)
            box(x,y,5.283,length,.32,.195,'Acajou',.01,an)
    section('05  /  Retable de pierre et de bois doré')
    for y,z,w,h,d,m in [(5.61,.458,3.515,5.83,.39,'Tuffeau3'),(5.334,.47,3.65,.216,.607,'Tuffeau1'),(5.293,.684,3.472,.87,.55,'Ivoire'),(5.34,1.55,3.672,.177,.76,'Tuffeau4'),(5.29,1.727,3.33,.79,.462,'Tuffeau3'),(5.226,2.493,3.6,.113,.612,'Or'),(5.232,2.601,3.66,.188,.683,'Tuffeau5'),(5.44,2.735,2.271,2.687,.201,'Noyer')]:
        box(0,y,z,w,d,h,m,.018)
    for j in [-1,0,1]:
        x=j*1.036
        for w,h,y,m in [(.952,.701,4.99,'Or'),(.891,.622,4.966,'Ivoire')]:box(x,y,1.141-h/2,w,.043,h,m,.008)
    for k in (-1,1):
     x=k*1.395
     lathe(x,5.113,2.72,[(0,.212),(.08,.215),(.13,.187),(.213,.16),(2.313,.144),(2.39,.205),(2.52,.232),(2.62,.253)],'Ivoire')
     for z,r in [(2.868,.202),(3.02,.17),(5.048,.168),(5.208,.22),(5.319,.269)]:
        lathe(x,5.113,z,[(-.03,r),(.002,r+.021),(.041,r)],'Or')
     for j in range(13):
        a=j*2*pi/13
        rod((x+.158*cos(a),5.113+.158*sin(a),2.974),(x+.194*cos(a),5.113+.194*sin(a),3.684),.016,'Or',6,.028)
        bead((x+.209*cos(a),5.113+.209*sin(a),5.197),.046,'Or')
     for j in range(5):
        x2=(1.049+.028*j)*k
        box(x2,5.231-.016*j,2.764,.045,.062,2.586,'Or' if j!=3 else 'Acajou',.009)
    for z in (2.782,5.312):box(0,5.169,z,2.316,.139,.097,'Or',.009)
    for z,w,d,h,m in [(5.332,3.63,.763,.14,'Tuffeau4'),(5.467,3.66,.822,.082,'Or'),(5.55,3.63,.761,.21,'Ivoire'),(5.76,3.829,.818,.079,'Or'),(5.84,3.939,.856,.137,'Tuffeau3')]:
        box(0,5.244,z,w,d,h,m,.018)
    t=tran(0,5.185,0)
    for r,w,m in [(1.701,.151,'Tuffeau3'),(1.633,.064,'Or'),(1.541,.086,'Ivoire')]:arch(t,r,5.948,w,.56,m,38,r*.612)
    for j in range(39):
        a=(.023+j/39*.96)*pi;bead((1.57*cos(a),4.883,5.949+.96*sin(a)),.053,'Or',8)
    for i in range(22):box(-1.64+.156*i,4.841,5.526,.069,.124,.113,'Or',.005)
    for j in range(15):bead((.416*cos(2*pi*j/15),4.869,6.287+.312*sin(2*pi*j/15)),.073,'Or')
    section('06  /  Autel, cierges et croix')
    def croix(x,y,z,h):
        rod((x,y,z),(x,y,z+h),.024,'Or');rod((x-h*.26,y,z+h*.696),(x+h*.26,y,z+h*.696),.022,'Or')
        lathe(x,y,z,[(0,.133),(.08,.105),(.107,.052),(.168,.031)],'Or')
    croix(0,4.988,2.53,.796)
    for x in [-1.415,-.98,-.598,.598,.98,1.415]:
        z=1.727
        lathe(x,4.988,z,[(0,.093),(.044,.118),(.137,.062),(.38,.046),(.405,.083),(.465,.076),(.53,.042),(.682,.075),(.704,.103)],'Or',14)
        rod((x,4.988,z+.704),(x,4.988,z+1.23),.029,'Ivoire')
        rod((x,4.988,z+1.23),(x,4.988,z+1.311),.014,'Flamme',8,.001)
    for z,w,h,m in [(.47,1.845,.111,'Bois'),(.579,1.715,.771,'Acajou'),(1.35,1.967,.139,'Bois'),(1.487,2.097,.072,'Ivoire')]:box(0,2.986,z,w,.874,h,m,.017)
    for x in [-.733,.733]:
        lathe(x,2.529,.577,[(0,.072),(.13,.075),(.244,.054),(.623,.054),(.756,.073)],'Or',10)
    for x in [-.471,.471]:box(x,2.484,1.152,.263,.036,.413,'Ivoire',.009)
    for j in range(22):bead((.292*cos(j*2*pi/22),2.545,.966+.292*sin(j*2*pi/22)),.026,'Or')
    croix(0,2.551,.724,.512)
    section('07  /  Lustres et pendeloques')
    def lustre(x,y,z,h,mul=1):
        rod((x,y,z+.24),(x,y,h),.016,'Fer',8)
        lathe(x,y,z-.3,[(0,.025),(.064,.126),(.21,.172),(.34,.431),(.41,.461),(.432,.377),(.72,.085),(.84,.12),(.904,.043)],'Bronze',28)
        for j in range(15):
            a=pi*2*j/15
            def p(r,h):return (x+cos(a)*r,y+sin(a)*r,z+h)
            for k in range(9):
                u=k/8
                if k:
                    t=(k-1)/8
                    rod(p(.099+.359*(1-t)**1.8,.11+.732*t),p(.099+.359*(1-u)**1.8,.11+.732*u),.004,'Vermeil',5)
                bead(p(.099+.359*(1-u)**1.8,.11+.732*u),.028,'Cristal',6)
            for k in range(6):
                u=k/6
                if k:
                    t=(k-1)/6
                    rod(p(.455*sqrt(1-t),.046-.363*t),p(.455*sqrt(1-u),.046-.363*u),.004,'Vermeil',5)
                bead(p(.455*sqrt(1-u),.046-.363*u),.031,'Cristal',6)
            if j%2==0:
                rod(p(.371,.055),p(.592,.183),.012,'Or',7)
                rod(p(.592,.183),p(.592,.325),.027,'Ivoire',9)
                rod(p(.592,.325),p(.592,.426),.023,'Flamme',7,.005)
            else:
                rod(p(.40,.02),p(.40,-.169),.008,'Or',6)
                rod(p(.40,-.169),p(.40,-.322),.032,'Cristal',7,.001)
        light((x,y,z-.44),(0,0,0),26*mul,(1,.606,.264),.256,'POINT','Reflet des cierges')
    for a in (-1,1):
        lustre(1.743*a,2.184,4.085,7.815,1.64)
        lustre(2.08*a,-3.88,4.11,7.09,2.2)
        lustre(2.08*a,-9.94,4.06,7.09,2.1)
    section('08  /  Chaises et bancs du vaisseau')
    for u in [-1,1]:
        for y in [-2.26-.896*j for j in range(13)]:
            if u<0 and y>-3.65:continue
            x=u*1.895
            box(x,y,.453,2.474,.369,.074,'Acajou',.012)
            box(x,y-.173,.824,2.485,.083,.162,'Bois',.009)
            box(x,y-.173,1.,2.516,.091,.055,'Acajou',.01)
            for k in (-1,1):
                box(x+1.162*k,y,0,.105,.392,.496,'Bois',.009)
                box(x+1.162*k,y-.166,.47,.094,.097,.556,'Bois',.009)
            box(x,y+.227,.075,2.398,.094,.091,'Noyer',.01)
            for j in range(9):box(x+(j-4)*.224,y-.17,.52,.061,.052,.355,'Bois',.009)
        for i in range(5):
            y=.626+i*.527;x=2.462*u
            box(x,y,.564,.43,.462,.06,'Acajou',.007)
            for k in [-1,1]:
                for l in [-1,1]:
                    rod((x+k*.19,y+l*.196,.18),(x+k*.19,y+l*.196,.605 if u*k<0 else 1.269),.023,'Bois',8)
            for j in range(3):box(x+.199*u,y,1.16-.123*j,.04,.385,.068,'Bois',.005)
    section('09  /  Clôture du chœur et lutrin')
    for sign in [-1,1]:
        for h in [.27,1.004]:box(1.726*sign,.656,h,1.65,.13,.11,'Bois',.006)
        for j in range(9):
            x=(.981+j*.188)*sign
            lathe(x,.653,.178,[(0,.055),(.28,.055),(.33,.032),(.42,.065),(.565,.039),(.72,.024),(.86,.063)],'Acajou',8)
        for j in range(8):
            x=(1.075+j*.188)*sign
            for sig in [-1,1]:rod((x+sig*.094,.644,.75),(x,.644,.946),.018,'Or',6)
    lathe(-1.48,1.419,.16,[(0,.307),(.077,.314),(.163,.124),(.896,.071),(1.05,.102),(1.121,.25)],'Acajou')
    box(-1.48,1.419,1.285,.567,.458,.046,'Or',.009)
    for i in [-1,1]:box(-1.48+.114*i,1.394,1.332,.211,.33,.043,'Ivoire',.013)
    light((-.1,2.38,4.39),(0,5.43,2.64),117,(1,.789,.538),2.743,name='Rebond du berceau')
    light((-1.28,-3.77,5.6),(.5,-.37,.36),124,(1,.774,.545),3.2,name='Réverbération de la nef')
    light((4.263,1.187,4.72),(4.978,4.3,1),82,(1,.687,.323),1.841,name='Chapelle latérale')

    light((-2.84,2.03,3.4),(.216,3.37,2.316),76,(.632,.756,1.),1.46,name='Bleu du vitrail')
    light((6.3,-5.46,3.2),(0,-6.16,1.99),90,(.798,.875,1),1.32,name='Reflet du bas-côté')

    batir()
    # P362, P372, P380. Plafond plat à caissons et retour cintré du bas-côté.
    section('13  /  Caissons de chêne et filets de la nef')
    box(0,-7.32,7.064,7.89,14.82,.151,'Brun')
    for j in range(10):
        for i in range(5):
            x=(i-2)*1.454;y=-.921-1.435*j
            box(x,y,7.021,1.437,1.42,.051,stone('Plafond'),.006)
            for k in (-1,1):
                for d,w,z,m in [(.697,.057,6.981,'Noyer'),(.631,.019,7.005,'Passement')]:
                    box(x+k*d,y,z,w,d*2+.01,7.029-z,m,.003)
                    box(x,y+k*(d-.011),z,d*2-.009,w,7.029-z,m,.003)
    for j in range(4):
        yc=-1.92-j*3.66
        for n in range(18):
            def cote(a,z=0):
                return (5.28+1.862*cos(a*pi/18),4.818+1.086*sin(a*pi/18)+z)
            x,z=cote(n);xx,zz=cote(n+1)
            quad([(x,yc-1.83,z),(xx,yc-1.83,zz),(xx,yc+1.83,zz),(x,yc+1.83,z)],stone('Plafond'))
            for v in (-1.83,-.912,0,.912):
                rod((x,yc+v,z),(xx,yc+v,zz),.036,'Noyer',7)
        light((6.311,yc,3.241),(3.51,yc-.42,1.63),69,(.727,.809,1.),1.07,name='Reflet des verrières')
    box(3.922,-7.36,4.76,.128,14.65,1.34,'Chaux')
    for sig in (-1,1):
        box(sig*3.649,-7.35,6.842,.277,14.62,.186,'Brun',.012)
        box(sig*3.635,-7.35,6.881,.303,14.62,.025,'Passement',.006)
    # Chevet plus clair, couvre-joints en éventail et croix sur fond ivoire de P374.
    section('14  /  Couronnement sculpté et tabernacle')
    for i in range(21):
        a=i*pi/21;b=(i+1)*pi/21
        quad([(0,5.17,5.89),(1.68*cos(a),5.17,5.91+.98*sin(a)),(1.68*cos(b),5.17,5.91+.98*sin(b))],'Tuffeau4')
    for i in range(48):
        a=i*pi/24
        rod((.24*cos(a),4.813,6.284+.206*sin(a)),(.423*cos(a),4.812,6.284+.327*sin(a)),.017,'Or',7,.005)
    box(0,5.297,2.832,2.089,.109,2.464,'Chaux',.011)
    box(0,5.166,3.075,.091,.098,1.994,'Brun',.009)
    box(0,5.162,4.467,1.247,.106,.093,'Brun',.01)
    for x,z in [(-.563,4.502),(.563,4.502),(0,5.035),(0,3.119)]:
        bead((x,5.102,z),.031,'Or',8)
    for k in (-1,1):
        for j in range(15):
            a=2*pi*j/15
            rod((k*1.395+.165*cos(a),5.113+.165*sin(a),3.703),(k*1.395+.151*cos(a),5.113+.151*sin(a),5.014),.016,'Tuffeau5',8)
    box(0,4.994,1.72,.744,.496,.764,'Tuffeau3',.018)
    for i in range(4):
        box(0,4.943,1.718+.046*i,.859-.043*i,.617-.06*i,.046,'Or'if i%2 else 'Ivoire',.012)
    box(0,4.743,1.911,.402,.048,.493,'Vermeil',.008)
    arch(tran(0,4.709,0),.184,2.242,.049,.091,'Or',15)
    for k in (-1,1):
        lathe(k*.276,4.726,1.86,[(0,.069),(.068,.056),(.1,.039),(.456,.039),(.494,.068),(.542,.071)],'Or',12)
    croix(0,4.671,1.931,.364)
    # Nappe blanche et guipure ajourée.
    box(0,2.986,1.554,2.12,.924,.022,'Damas',.006)
    box(0,2.535,1.419,2.094,.024,.152,'Damas',.005)
    for i in range(42):
        x=-1.024+i*.05
        for j in range(8):
            def dent(n):
                return(x+.025*cos(n*pi/8),2.518,1.42-.027*sin(n*pi/8))
            rod(dent(j),dent(j+1),.004,'Damas',5)
        bead((x,2.52,1.388),.006,'Passement',6)
    for k in [-1,1]:
        box(k*1.051,2.986,1.167,.019,.921,.407,'Damas',.006)

    section('15  /  Bouquets de roses et de lys')
    def bouquet(x,y,z,a):
        lathe(x,y,z,[(0,.124),(.031,.142),(.16,.126),(.32,.076),(.341,.096)],'Bronze',17)
        for i in range(23):
            angle=i*2.39996
            u=V((cos(angle),sin(angle),0))
            v=V((-sin(angle),cos(angle),0))
            r=(.069+.232*sqrt(i/23))*a
            h=(.738-.179*i/23+U(-.073,.075))*a
            org=V((x,y,z+.291))
            apex=org+r*u+V((0,0,h))
            rod(org,apex,.0042,'Feuille',5)
            for f in (-1,1):
                pivot=org.lerp(apex,U(.37,.83))
                tip=pivot+u*.072+v*.136*f+V((0,0,.12))
                centre=pivot.lerp(tip,.51)
                quad([pivot,centre+u*.049,tip,centre-u*.049],choix(['Saule','Feuille']))
            couleur=choix(['Ivoire','Damas','Soie','Rouge','Rouge','Damas'])
            for n in range(7):
                ang=n*2*pi/7
                vect=.05*(u*cos(ang)+v*sin(ang))
                tip=apex+vect+V((0,0,.031))
                d=.38*vect.cross(V((0,0,1)))
                quad([apex,tip-d,tip+V((0,0,.019)),tip+d],couleur)
            bead(apex,.017,'Passement',6)
    for k in (-1,1):
        bouquet(1.609*k,4.971,1.727,.79)
        bouquet(1.596*k,3.093,.475,.906)
    section('16  /  Chapelle et veilleuses')
    box(5.03,4.683,.16,1.8,.524,.867,'Granite2',.012)
    box(5.03,4.547,1.013,1.91,.736,.142,'Tuffeau2',.017)
    box(5.03,4.694,1.149,1.66,.423,.228,'Chaux',.012)
    croix(5.03,4.562,1.377,.968)
    for k in (-1,1):
        for i in range(3):
            x=5.03+k*(.318+.211*i)
            lathe(x,4.534,1.37,[(0,.063),(.023,.066),(.045,.023),(.109,.023),(.135,.066)],'Bronze',9)
            rod((x,4.534,1.51),(x,4.534,1.59),.038,'Veilleuse',9)
            bead((x,4.534,1.603),.017,'Flamme',7)
        box(5.03+k*.962,2.026,.16,.119,.915,.724,'Noyer',.019)
        box(5.03+k*.962,2.026,.879,.416,1.113,.092,'Noyer',.011)
        for j in range(3):
            for i in range(9):
                x=5.03+k*.962+(j-1)*.108;y=1.581+i*.111
                rod((x,y,.97),(x,y,1.021),.043,'Bronze',9)
                if (i+j)%4==0:
                    rod((x,y,1.019),(x,y,1.048),.013,'Flamme',7,.001)
        light((5.03+k*.962,2.026,1.145),(5,3,0),3.3,(1,.38,.094),.199,'POINT','Veilleuses')
    light((5.031,4.54,3.002),(4.5,2.4,.907),62,(.517,.69,1),.88,name='Verrière de la chapelle')

    # P380. La tribune, son garde-corps et le meuble du fond.
    section('17  /  Tribune et boiseries du revers')
    for z,w,h,m in [(2.691,1.497,.208,'Brun'),(2.879,1.573,.057,'Passement'),(2.928,1.554,.095,'Acajou')]:
        box(0,-13.98,z,7.64,w,h,m,.012)
    for z in (3.083,3.853):
        box(0,-13.232,z,7.493,.129,.074,'Noyer',.008)
    for i in range(39):
        x=(i-19)*.191
        lathe(x,-13.223,3.018,[(0,.043),(.091,.051),(.203,.022),(.296,.052),(.345,.022),(.724,.024),(.798,.042),(.878,.042)],'Bois',8)
    for k in (-1,1):
        for i in range(3):
            x=k*(1.449+i*.823)
            box(x,-14.473,.032,.792,.273,1.316,'Noyer',.016)
            for j in range(3):
                box(x,-14.286,.11+j*.417,.675,.063,.358,'Acajou',.011)
                box(x,-14.241,.148+j*.417,.594,.034,.274,'Bois',.007)
        box(k*.473,-14.532,0,.919,.238,2.137,'Brun',.012)
        for n in range(7):
            box(k*(.085+n*.13),-14.395,0,.125,.049,2.128,'Bois',.004)
    box(0,-14.468,2.13,2.16,.342,.162,'Bois',.013)
    # P362. Parement de moellons sur les piles et filets des impostes.
    section('18  /  Assises des piles et bancs de la nef')
    for j in range(3):
        y=-3.75-3.66*j
        for k in range(10):
            n=2 if k%2==0 else 3
            lo=y-.361
            for i in range(n):
                w=.722/n
                for x in (3.413,4.032):
                    box(x,lo+w*(i+.5),k*.287+.004,.042,w-.008,.276,stone(),.003)
        for z,w,h in [(0,.717,.129),(.13,.664,.107),(2.693,.737,.082),(2.786,.799,.096)]:
            box(3.722,y,z,w,w+.075,h,stone(),.006)
    for u in (-1,1):
        for y in [-2.26-.896*j for j in range(13)]:
            if u<0 and y>-3.65:continue
            x=u*1.895
            for k in (-1,1):
                xx=x+1.162*k
                box(xx,y,.513,.109,.384,.145,'Bois',.013)
                box(xx,y,.652,.129,.44,.063,'Acajou',.014)
                box(xx,y,.003,.137,.441,.064,'Noyer',.008)
                for z in (.177,.622):
                    bead((xx+.056*k,y-.037,z),.018,'Bronze',7)
            box(x,y-.237,.724,2.26,.081,.048,'Bois',.007)
            box(x,y-.271,.737,2.293,.024,.049,'Brun',.005)
            for i in range(4):
                if random.random()<.44:
                    box(x+.501*(i-1.5),y-.239,.761,.126,.031,.141,choix(['Rouge','Feuille','Brun']),.002)
    section('19  /  Appliques et couronnes de lumière')
    for y in (-5.49,-9.28,-12.14):
        x=-3.722
        box(x,y,2.584,.139,.193,.55,'Bronze',.017)
        for k in [-1,1]:
            pts=[(x+.25*sin(pi*i/16),y+k*.192*i/8,2.69+.163*(i/8)**3) for i in range(9)]
            beam(pts,pts[1:],.016,'Or',8)
            a,b,z=pts[-1]
            lathe(a,b,z,[(0,.011),(.035,.061),(.061,.073),(.077,.029)],'Bronze',12)
            rod((a,b,z+.071),(a,b,z+.217),.021,'Ivoire')
            rod((a,b,z+.217),(a,b,z+.299),.019,'Flamme',7,.002)
        light((x+.32,y,3.123),(0,y,3),23,(1.,.552,.214),.163,'POINT','Ambre des appliques')
    for k in [-1,1]:
        light((k*2.885,2.928,5.221),(k*1.337,2.61,7.91),103,(1.,.765,.552),1.93,name='Corniche éclairée')
        for x,y,z in [(k*1.743,2.184,4.085),(k*2.08,-3.88,4.11),(k*2.08,-9.94,4.06)]:
            for i in range(15):
                a=2*pi*i/15
                def q(r,h):
                    return (x+cos(a)*r,y+sin(a)*r,z+h)
                pts=[q(.299+.357*math.sin(pi*j/20),.142+.258*math.cos(pi*j/20))for j in range(10,21)]
                beam(pts,pts[1:],.011,'Vermeil',7)
                rod(q(.447,.074),q(.447,-.143),.006,'Étain',6)
                lathe(*q(.447,-.167),[(-.132,.002),(-.061,.032),(-.031,.026),(.022,.011)],'Cristal',6)
                bead(q(.401,.593),.023,'Cristal',7)
                rod(q(.401,.593),q(.083,.797),.004,'Vermeil',7)
                rod(q(.401,.593),q(.458,.081),.004,'Vermeil',7)
            light((x+.461,y,z+.427),(x,y,z),8.1,(1.,.664,.283),.15,'POINT','Reflet du cristal')
    light((.17,-8.13,5.741),(.02,-6.402,1.174),154,(1.,.827,.611),2.7,name='Retour du plafond')


    # La baie de la chapelle, P378. Décor sculpté interprété à l'échelle de la niche.
    section('20  /  Chapelle • Vierge à l’Enfant et console')
    mat('Calcaire',(.527,.439,.326),.578,scale=9.72,bump=.00069)
    mat('Pierre blonde',(.482,.358,.203),.549,scale=11.42,bump=.00062)
    mat('Bleu patiné',(.095,.158,.208),.464,scale=12.43,bump=.0008)
    X,Y=5.03,4.577
    for k in (-1,1):
        for i in range(10):
            w=.238+.104*(i%2)
            box(X+k*(.66+w/2),4.873,1.395+.275*i,w,.102,.265,stone(),.006)
        for i in range(8):
            w=.246+.095*(i%2)
            box(X+k*(.707+w/2),4.801,1.427+.331*i,w*.956,.056,.32,'Tuffeau1',.004)
    arch(tran(X,4.844,0),.657,4.134,.26,.119,'Granite',23,rise=.909)
    box(X,4.732,1.404,1.866,.387,.109,'Granite4',.012)
    box(X,4.732,1.513,1.921,.436,.069,'Tuffeau2',.009)
    for zz,w,h,m in [(1.581,.618,.084,'Granite3'),(1.665,.544,.042,'Calcaire'),(1.706,.431,.038,'Vermeil')]:
        box(X,Y+.122,zz,w,.37,h,m,.009)
    def rond(pt,radii,m,res=15):
        x,y,z=pt
        p=[]
        for k in range(11):
            a=-1.556+k*.3112
            for n in range(res):
                b=n*2*pi/res
                p.append((x+radii[0]*cos(a)*cos(b),y+radii[1]*cos(a)*sin(b),z+radii[2]*sin(a)))
        fs=[(j*res+i,j*res+(i+1)%res,(j+1)*res+(i+1)%res,(j+1)*res+i)for j in range(10)for i in range(res)]
        poly(p,fs+[list(range(res))[::-1],list(range(len(p)-res,len(p)))],m)
    def drape(x,y,z,a,coeur,m):
        # Des plis cintrés suivent le déhanchement de la figure.
        N=48
        pts=[]
        for i,(h,r,u,v)in enumerate(coeur):
            for n in range(N):
                t=n*2*pi/N
                e=r*(1+.086*sin(9*t+i*.296)+.064*cos(6*t-i*.182))
                pts.append((x+a*(u+e*cos(t)),y+a*(v+e*.763*sin(t)),z+a*h))
        fs=[(j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i)for j in range(len(coeur)-1)for i in range(N)]
        poly(pts,fs+[list(range(N))[::-1],list(range(len(pts)-N,len(pts)))],m)
    def figure_pierre(x,y,z,a,habit):
        def p(u,v,w):return V((x+u*a,y+v*a,z+w*a))
        def galet(u,v,w,rx,ry,rz,m='Calcaire'):
            rond(p(u,v,w),(rx*a,ry*a,rz*a),m)
        drape(x,y,z,a,[(0,.151,-.03,.015),(.054,.181,-.022,.011),(.207,.146,.014,.001),(.348,.126,.024,-.016),(.415,.149,.034,-.01),(.487,.146,.034,0),(.592,.102,.03,0),(.713,.151,-.002,-.016),(.774,.154,-.011,.002),(.823,.063,-.021,0)],habit)
        drape(x,y,z,a,[(.516,.141,.036,-.018),(.554,.145,.035,-.017),(.656,.14,-.01,-.006),(.724,.161,-.019,-.011),(.794,.16,-.02,-.004),(.846,.065,-.022,.014)],'Calcaire')
        galet(-.032,.012,.91,.093,.091,.124,'Pierre blonde')
        galet(-.033,-.037,.914,.071,.066,.095)
        galet(-.029,-.096,.903,.012,.021,.021)
        for k in (-1,1):
            galet(-.029+k*.032,-.098,.928,.018,.006,.007,'Pierre blonde')
            galet(-.032+k*.079,-.008,.842,.037,.057,.12,'Pierre blonde')
            rod(p(k*.129,-.02,.756),p(k*.153,-.107,.602),a*.048,'Calcaire',10,a*.043)
            rod(p(k*.153,-.107,.602),p(.04+k*.092,-.175,.694),a*.043,'Calcaire',10,a*.033)
            galet(.046+k*.092,-.184,.697,.029,.024,.047)
        lathe(*p(-.031,.002,.99),[(0,.071*a),(.018*a,.076*a),(.047*a,.086*a)],'Vermeil',14)
        for i in range(8):
            b=pi*i/4
            u=-.031+.078*cos(b);v=.002+.078*sin(b)
            rod(p(u,v,1.032),p(u,v,1.072),.011*a,'Vermeil',6,.003*a)
            bead(p(u,v,1.071),.009*a,'Vermeil',6)
        # Enfant porté sur le bras gauche. Le traitement reste celui d'une statuette.
        galet(.088,-.156,.743,.064,.052,.09)
        galet(.094,-.162,.847,.051,.056,.06,'Pierre blonde')
        galet(.094,-.18,.836,.047,.05,.05)
        for k in (-1,1):
            rod(p(.085+k*.043,-.155,.781),p(.098+k*.108,-.185,.821),.019*a,'Calcaire',9,.012*a)
            rod(p(.081+k*.031,-.171,.689),p(.061+k*.055,-.199,.619),.024*a,'Calcaire',9,.016*a)
    figure_pierre(X,Y+.123,1.742,1.035,'Calcaire')
    for k in (-1,1):
        x=X+k*.501
        lathe(x,Y+.126,1.578,[(0,.14),(.039,.14),(.087,.096)],'Tuffeau2')
        figure_pierre(x,Y+.126,1.665,.404,'Pierre blonde')
        x=X+k*1.368
        lathe(x,4.793,2.738,[(0,.064),(.073,.125),(.125,.152),(.163,.154)],'Pierre blonde')
        figure_pierre(x,4.781,2.902,.551,'Pierre blonde')
        # Deux candélabres ramifiés en laiton.
        x=X+k*.58
        lathe(x,4.248,1.155,[(0,.066),(.028,.058),(.044,.029),(.221,.018),(.255,.038)],'Vermeil',12)
        for sig in (-1,0,1):
            pts=[(x+sig*.157*sin(i*pi/16),4.248,1.314+.216*(1-cos(i*pi/16)))for i in range(9)]
            beam(pts,pts[1:],.009,'Vermeil',7)
            u,v,w=pts[-1]
            rod((u,v,w),(u,v,w+.066),.036,'Veilleuse',9)
            bead((u,v,w+.073),.013,'Flamme',7)
    for k in (-1,1):
        box(5.03+k*1.395,3.074,.174,.426,1.69,.398,'Noyer',.016)
        box(5.03+k*1.395,3.074,.567,.449,1.743,.057,'Acajou',.009)
        box(5.03+k*1.585,3.074,.616,.058,1.743,.451,'Bois',.009)
    light((5.977,3.31,3.22),(X,Y,2.11),39,(1.,.796,.576),.546,name='Retour sur la pierre sculptée')
    section('21  /  Soubassements en pierre et panneaux de la nef')
    for a,b in [(-14.59,-3.369),(-.87,-.41)]:
        for k in range(6):
            y=a
            while y<b-.022:
                l=min(U(.237,.588),b-y)
                if b-y-l<.124:l=b-y
                if k<=2 or random.random()<(6-k)/4:
                    box(-3.78,y+l/2,.258+k*.186,.034,l-.009,.18,stone(),.003)
                y+=l
    for y in (-4.37,-7.44,-10.967):
        box(-3.744,y,1.744,.091,.52,.77,'Brun',.009)
        box(-3.686,y,1.792,.039,.444,.686,'Passement',.006)
        box(-3.66,y,1.808,.026,.411,.649,'Noyer',.005)
        box(-3.636,y,1.916,.024,.037,.405,'Vermeil',.004)
        box(-3.636,y,2.193,.024,.253,.038,'Vermeil',.004)

    # Les parements sont groupés par lot et largeur de chanfrein.
    for (title,bevel),(vs,fs,ms) in buf.items():
        nom='Saint-Pierre • '+title
        me=bpy.data.meshes.new(nom)
        me.from_pydata(vs,[],fs)
        order={m:i for i,m in enumerate(dict.fromkeys(ms))}
        for m in order:me.materials.append(mats[m])
        me.polygons.foreach_set('material_index',[order[m]for m in ms])
        me.validate()
        me.update()
        ob=bpy.data.objects.new(nom,me)
        coll.objects.link(ob)
        if bevel:
            b=ob.modifiers.new('Usure des arêtes','BEVEL')
            b.width=bevel
            b.segments=2
            b.limit_method='ANGLE'
            b.angle_limit=.37

    def vue(i,titre,eye,look,mm,ev,az=16,alt=24):
        return dict(id='S%02d'%i,titre=titre,eye=list(eye),look=list(look),mm=mm,ev=ev,az=az,alt=alt)
    # V02, parvis. Les axes locaux du modèle V23 ont pour coordonnées
    # U = 6.46 + Y et V = 8.93 - X dans le repère du portail.
    seuil=[-6.6,-2.11,-.015]
    def monde(p):
        x,y,z=p
        u,v=6.46+y,8.93-x
        return [round(95.112+.99371*u+.112*v,6),round(-4.635-.112*u+.99371*v,6),round(23.81+z,6)]
    return dict(
        statut="Église paroissiale Saint-Pierre, intérieur autonome. Le repère commun concerne le seuil du parvis V02.",
        sources=['P362','P363','P365','P367','P370','P371','P372','P374','P376','P378','P379','P380','P382','P383','P384','P386'],
        filiation="Passage-Saint-Pierre V23, paroisse, porche et métiers. Contrôle du porche par les limites de percements.py et le repère de parcours.py.",
        hypotheses=[
            "Le plafond à caissons de la nef, le berceau du bas-côté et la tribune suivent P362, P372 et P380. Leurs dimensions et le nombre de travées restent interprétés.",
            "État avec croix du chœur selon P374 et P386. L’état avec tableau de P383 n’est pas superposé.",
            "Verrières, décors, luminaires, bouquets et mobilier interprétés. Les statuettes de la chapelle sont stylisées selon P378. Les inscriptions et le reste de la statuaire ne sont pas restitués.",
            "Vantaux repliés pour le passage comme en V23. La vue extérieure V02 conserve les vantaux fermés. Les volumes de la scène indépendante ne sont pas découpés dans le bourg."
        ],
        seuil=dict(local=seuil,bourg=monde(seuil),largeur_m=1.52,hauteur_sommet_m=2.78,axe_entree_local=[1,0,0],axe_entree_bourg=[-.112,-.99371,0],axe_nef_bourg=[.99371,-.112,0]),
        objets=len(coll.objects),faces=sum(len(o.data.polygons)for o in coll.objects if o.type=='MESH'),
        vues=[
            vue(1,'La nef et ses caissons',(.038,-11.46,1.524),(.039,1.71,3.92),22,.03),
            vue(2,'Sous les arcades de granite',(-3.336,-7.356,1.61),(2.483,-1.623,3.612),16,.09),
            vue(3,'Le retable et les deux verrières',(-.076,-1.816,1.535),(.007,4.873,3.442),18,-.17,42,32),
            vue(4,'Les veilleuses de la chapelle',(4.813,-.947,1.497),(5.029,4.431,2.196),21,.07,-16,22),
        ])
