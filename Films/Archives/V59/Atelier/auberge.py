"""La salle et les cuivres, évocation de la Mère Poulard en deux espaces.
Scène de visite autonome. Les références ne servent qu'à l'observation.
En mètres, x vers la droite depuis la rue et y vers le fond de la salle.
"""
import bpy
from math import sin, cos, pi, tau, sqrt
from mathutils import Vector as V
from random import Random

X, Y, Z = V((1,0,0)), V((0,1,0)), V((0,0,1))

def couleur(hex):
    return tuple(((int(hex[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1.,)

class Maison:
    def __init__(self,c):
        self.coll=c
        self.batches={}
        self.palette={}
        self.lampes=[]
        self.rng=Random(59003)
        self.u=self.rng.uniform
        self.choix=self.rng.choice
        self.groupe='Maison'
        self.matieres()

    def matieres(self):
        def mat(n,base,r=.6,m=0,f=None,fr=10,ds=.001,emit=0,trans=0):
            a=bpy.data.materials.new('Auberge • '+n)
            self.palette[n]=a
            a.use_nodes=True
            a.diffuse_color=couleur(base)
            nodes=a.node_tree.nodes
            def noeud(t,x,y):
                q=nodes.new('ShaderNode'+t)
                q.location=(x,y)
                return q
            def lie(s,u,t,v):a.node_tree.links.new(s.outputs[u],t.inputs[v])
            b=next(t for t in nodes if t.type=='BSDF_PRINCIPLED')
            b.inputs['Base Color'].default_value=couleur(base)
            b.inputs['Roughness'].default_value=r
            b.inputs['Metallic'].default_value=m
            if emit:
                b.inputs['Emission Color'].default_value=couleur(base)
                b.inputs['Emission Strength'].default_value=emit
            if trans:
                b.inputs['Transmission Weight'].default_value=trans
                b.inputs['IOR'].default_value=1.47
            if f:
                geo=noeud('NewGeometry',-1600,140)
                mul=noeud('VectorMath',-1400,140)
                mul.operation='MULTIPLY'
                mul.inputs[1].default_value=(fr,fr,fr) if isinstance(fr,(int,float))else fr
                lie(geo,'Position',mul,0)
                bruit=noeud('TexNoise',-1140,200)
                bruit.inputs['Detail'].default_value=5.
                bruit.inputs['Scale'].default_value=1.
                bruit.inputs['Distortion'].default_value=.34
                lie(mul,0,bruit,'Vector')
                mix=noeud('ValToRGB',-890,230)
                for e,k,t in zip(mix.color_ramp.elements,[base,f],[.22,.78]):
                    e.position=t
                    e.color=couleur(k)
                lie(bruit,'Fac',mix,0)
                lie(mix,'Color',b,'Base Color')
                grain=noeud('TexNoise',-1140,-220)
                grain.inputs['Scale'].default_value=95.
                grain.inputs['Detail'].default_value=3.
                lie(geo,'Position',grain,'Vector')
                ajout=noeud('Math',-720,-170)
                ajout.operation='MULTIPLY_ADD'
                ajout.inputs[1].default_value=.36
                lie(grain,0,ajout,0)
                lie(bruit,0,ajout,2)
                norm=noeud('Bump',-480,-80)
                norm.inputs['Strength'].default_value=.37
                norm.inputs['Distance'].default_value=ds
                lie(ajout,0,norm,'Height')
                lie(norm,'Normal',b,'Normal')
            if n in ('Flamme','Coeur'):
                # Le feu émet sans réfléchir les lampes. La densité varie en 3D.
                geo=noeud('NewGeometry',-1410,80)
                mul=noeud('VectorMath',-1230,80)
                mul.operation='MULTIPLY'
                mul.inputs[1].default_value=(21,21,5)
                lie(geo,'Position',mul,0)
                bruit=noeud('TexNoise',-1040,80)
                bruit.inputs['Scale'].default_value=1.
                bruit.inputs['Detail'].default_value=2.1
                lie(mul,0,bruit,'Vector')
                rampe=noeud('ValToRGB',-830,30)
                rampe.color_ramp.elements.new(.5)
                for e,k,t in zip(rampe.color_ramp.elements,['731100',base,'ffda73'],[.24,.50,.80]):
                    e.position=t
                    e.color=couleur(k)
                lie(bruit,'Fac',rampe,0)
                flamme=noeud('Emission',-530,20)
                lie(rampe,0,flamme,0)
                flamme.inputs[1].default_value=emit
                transparence=noeud('BsdfTransparent',-540,-170)
                mix=noeud('MixShader',-250,40)
                lie(bruit,'Fac',mix,0)
                lie(transparence,0,mix,1)
                lie(flamme,0,mix,2)
                lie(mix,0,next(t for t in nodes if t.type=='OUTPUT_MATERIAL'),'Surface')
                nodes.remove(b)
        for k,b,f,r,s,d in [
            ('Chaux','bea888','f7e7bf',.85,2,.004),('Mortier','685241','96816f',.94,20,.003),
            ('Lin','ded4bd','fff9e5',.81,215,.0003),('Velours','691221','c74337',.70,76,.0006),
            ('Rouge','661324','ad3540',.38,(7,7,1),.0008),
            ('Noir','181314','3c322a',.63,14,.001),('Brûlé','120e09','473023',.9,33,.004),
            ('Vin','23111b','561328',.25,3,.0003),('Pain','7e411a','ecb358',.63,41,.003),
            ('Omelette','bc5c12','ffdc6f',.48,21,.0017),('Faïence','cbc6b4','fffbe9',.25,8,.0006),
            ('Blanc','e5dcc7','fffdfa',.22,8,.00013),('Ardoise','292a2a','666260',.74,5,.0012)]:
            mat(k,b,r,0,f,s,d)
        for j,hex in enumerate(['564137','473834','44382f','56443a','513c32','604639']):
            mat('D'+str(j),hex,.55,0,'a88365',6,.004)
        for j,hex in enumerate(['5d544c','6a5a50','8a7057','726151','524940']):
            mat('P'+str(j),hex,.76,0,'cab79e',8,.0065)
        for ax,w in enumerate(((1.6,34,34),(36,1.8,36),(37,37,2.1))):
            mat('Bois'+str(ax),'341c13',.52,0,'845131',w,.002)
            mat('Noyer'+str(ax),'251511',.35,0,'6b3c24',w,.0008)
        mat('Érable','875d39',.5,0,'e1b381',(53,2,55),.0013)
        mat('Cuivre','84361b',.317,.93,'e69c63',19,.00065)
        mat('Battue','9e4125',.31,.88,'efa06d',51,.0026)
        mat('Laiton','8d5c29',.30,.85,'e4bd72',34,.00064)
        mat('Fer','271e1a',.52,.61,'7a6960',72,.001)
        mat('Étain','777575',.31,.82,'dbceba',28,.0003)
        mat('Argent','c5c4bf',.17,.93)
        mat('Miroir','ccc6b4',.045,1)
        mat('Verre','f4fbff',.065,trans=.995)
        mat('Bouteille','334326',.2,.13)
        mat('Opaline','ffdeb0',.27,emit=2.3)
        mat('Lueur','ffcb7a',.21,emit=5.3)
        mat('Braise','8c1a08',.69,0,'ff6c19',19,.004,emit=.56)
        mat('Flamme','ff5d0a',.55,emit=2.38)
        mat('Coeur','ffaa35',.55,emit=3.1)
        mat('Ocre','bb9156')
        mat('Anis','597344')
        mat('Sapin','29442a')

    def mesh(self,m,pts,faces,br=0,lisse=False):
        p=self.batches.setdefault((self.groupe,br),[[],[],[],[]])
        ix=len(p[0])
        p[0].extend(tuple(v)for v in pts)
        p[1].extend(tuple(t+ix for t in f)for f in faces)
        p[2].extend([m]*len(faces))
        p[3].extend([lisse]*len(faces))
    def fin(self):
        for (titre,b),(verts,faces,mats,smooth) in self.batches.items():
            me=bpy.data.meshes.new('Auberge • '+titre)
            me.from_pydata(verts,[],faces)
            slots=dict.fromkeys(mats)
            for j,k in enumerate(slots):
                slots[k]=j
                me.materials.append(self.palette[k])
            me.polygons.foreach_set('material_index',[slots[k] for k in mats])
            me.polygons.foreach_set('use_smooth',smooth)
            me.update()
            assert not me.validate(verbose=False),titre
            ob=bpy.data.objects.new(me.name,me)
            self.coll.objects.link(ob)
            if b>0:
                md=ob.modifiers.new('Usure des arêtes','BEVEL')
                md.width=b
                md.segments=2
                md.use_clamp_overlap=True
                md.harden_normals=True
    def box(self,m,x,y,z,w,d,h,b=.003,a=0):
        assert min(w,d,h)>0,(m,x,y,z,w,d,h)
        u=V((cos(a),sin(a),0))*w/2
        v=V((-sin(a),cos(a),0))*d/2
        p=V((x,y,z))
        vs=[p+i*u+j*v+k*Z*h/2 for k in (-1,1)for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
        self.mesh(m,vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],b)
    def tour(self,m,c,profil,n=28,axe=Z,lisse=True):
        # Profil écrit du pied à la lèvre puis vers l'intérieur.
        c=V(c);k=V(axe).normalized()
        u=(Z if abs(k.z)<.9 else X).cross(k).normalized()
        v=k.cross(u)
        pts=[];faces=[]
        for j,(r,z)in enumerate(profil):
            for i in range(n):
                t=tau*i/n
                pts.append(c+k*z+(u*cos(t)+v*sin(t))*max(.00025,r))
                if j:
                    a=j*n+i;b=j*n+(i+1)%n
                    faces.append((a-n,b-n,b,a))
        self.mesh(m,pts,faces,0,lisse)
    def tube(self,m,a,b,r,n=12,r2=None):
        dv=V(b)-V(a);L=dv.length
        assert L>0
        self.tour(m,a,[(0,0),(r,0),(r,L),(0,L)] if r2 is None else [(0,0),(r,0),(r2,L),(0,L)],n,dv,False)
    def arc(self,m,c,u,v,r,debut=0,fin=tau,n=24):
        p=[V(c)+cos(t)*V(u)+sin(t)*V(v)for t in (debut+(fin-debut)*i/n for i in range(n+1))]
        for a,b in zip(p,p[1:]):self.tube(m,a,b,r,8)
    def sphere(self,m,c,r,h=None,n=16):
        self.tour(m,c,[(r*cos(t),(h or r)*sin(t))for t in (-pi/2+j*pi/10 for j in range(11))],n)
    def lumiere(self,nom,xyz,watts,r,cible=None,rgb=(1.,.58,.23)):
        obj=bpy.data.lights.new(nom,'AREA'if cible else'POINT')
        obj.energy=watts;obj.color=rgb
        ob=bpy.data.objects.new(nom,obj)
        ob.location=xyz
        if cible:
            obj.shape='DISK';obj.size=r
            ob.rotation_euler=(V(cible)-V(xyz)).to_track_quat('-Z','Y').to_euler()
        else:obj.shadow_soft_size=r
        self.coll.objects.link(ob)
        self.lampes.append(nom)

    def murs(self):
        self.groupe='Le sol et les baies sur la cour'
        B=self.box
        B('Mortier',.35,3.82,-.13,8.8,8,.18)
        for j in range(20):
            y=.1925+.385*j
            for i in range(24):
                x=-4.24+.388*i+(j%2)*.194
                B('D'+str(self.rng.randrange(6)),x,y,-.024,.382,.379,.048,.004)
        for x in [-4.12,4.82]:B('Chaux',x,3.85,1.69,.24,7.7,3.38)
        B('Chaux',.35,7.82,1.69,8.7,.24,3.38)
        B('Chaux',.35,3.85,3.46,8.7,7.7,.18)
        for i in range(22):
            x=-3.87+i*.4
            B('Bois1',x,3.85,3.303,.145,7.7,.15,.006)
        for y in [.13,2.55,5.03,7.55]:
            B('Bois0',.35,y,3.145,8.70,.23,.22,.009)
        for x,w in [(-3.748,.505),(-1.087,1.12),(1.833,.50),(4.53,.34)]:
            B('P2',x,-.19,1.68,w,.48,3.36)
            for k in range(11):B(self.choix(['P1','P2','P3']),x,.026,k*.303+.15,w+.015,.063,.296,.004)
            B('P1',x,.01,.13,w+.09,.19,.26,.005)
        B('Bois0',.35,-.15,3.08,8.72,.33,.63)
        for a,b,count in [(-3.546,-1.647,2),(-.527,1.583,2),(2.083,4.283,2)]:
            w=(b-a)/count
            for i in range(count):
                x=a+(i+.5)*w
                porte=abs(x)<.2
                for e in [-1,1]:B('Rouge',x+e*(w-.05)/2,-.044,1.4,.05,.155,2.8)
                for z in [2.73,2.39,2.05]+([]if porte else [.32,.85]):
                    B('Rouge',x,-.044,z,w,.142,.062)
                B('Rouge',x,-.04,2.39,.038,.13,.64)
                B('Verre',x,-.081,2.39,w-.1,.005,.6,0)
                if not porte:
                    B('Rouge',x,-.065,.16,w,.06,.32)
                    B('Verre',x,-.081,1.18,w-.1,.005,1.67,0)
                    for z in (.04,.287):B('Noyer0',x,-.008,z,w-.1,.038,.034)
                    B('Noyer0',x,.064,.86,w,.23,.044)
                else:
                    # Vantail rabattu contre la pile, passage libre de 90 cm.
                    for y in [.025,.898]:B('Rouge',-.475,y,1.015,.073,.066,2.026)
                    for z,h in [(.155,.29),(1.988,.062)]:B('Rouge',-.475,.46,z,.07,.88,h)
                    B('Verre',-.475,.46,1.144,.006,.809,1.62,0)
                    B('Laiton',-.429,.898,.992,.024,.034,.224)
                    self.tube('Laiton',(-.435,.92,1),(-.435,.752,1),.017)
        B('P2',0,-.18,-.044,1.,.54,.089)
        # Le dallage extérieur est un fond de visite à remplacer par les axes du village lors d'un raccord direct.
        B('P4',.4,-2.68,-.174,10.,5.,.15)
        for x in [-2.57,.5,3.1]:
            self.lumiere('Jour • cour du Boulevard',(x,-.46,1.64),215,1.94,(x,2.1,.92),(.85,.913,1.))
        # Lambris sur les murs de la salle, assemblage à panneaux et couvre-joints.
        for j in range(13):
            y=(j+.5)*7.7/13
            B('Rouge',4.655,y,.51,.07,.589,1.02)
            B('Noyer2',4.609,y-.269,.535,.056,.055,.87)
            for z in (.155,.883):B('Noyer1',4.61,y,z,.05,.514,.054)
        for z in (.073,.975,1.054):B('Noyer1',4.593,3.85,z,.14,7.7,.072)
        for y in [.15,2.55,5.03,7.55]:
            B('Bois2',4.581,y,2.046,.167,.182,1.963)
        B('Noyer0',.35,7.602,1.011,8.68,.157,.078)
        B('Rouge',.35,7.634,.485,8.68,.087,.97)


    def cuivre(self,p,r,axe,manche=0,bassine=False,mat='Cuivre'):
        n=V(axe).normalized()
        p=V(p)
        if bassine:
            prof=[(.001,0),(.45,.003),(.62,.09),(.82,.28),(.94,.51),(1.,.86),(.989,.91),(.954,.94),(.921,.91),(.929,.873),(.884,.56),(.75,.304),(.53,.13),(.36,.074),(.001,.074)]
        else:
            prof=[(.001,0),(.795,0),(.868,.04),(.94,.20),(.998,.323),(1.,.345),(.965,.37),(.935,.35),(.83,.12),(.77,.081),(.001,.081)]
        self.tour(mat,p,[(a*r,b*r)for a,b in prof],36,n)
        if manche:
            vers=Z if abs(n.z)<.8 else V((.905,-.42,.06)).normalized()
            d=p+vers*r*.9+n*r*.185
            b=d+vers*manche+n*.041
            self.tube('Fer',d,b,.014,12,.009)
            self.tube('Fer',d,d+vers*.043,.027,12,.016)
            self.tour('Laiton',b,[(.024,-.004),(.024,.004),(.014,.004),(.014,-.004),(.024,-.004)],18,n)
            self.sphere('Laiton',d+n*.018,.01,n=8)
        elif bassine:
            u=X if abs(n.x)<.8 else Y
            for e in [-1,1]:
                if abs(n.z)>.5:
                    self.arc('Laiton',p+u*r*.974*e+n*r*.705,u*e*r*.24,Y*r*.225,.0055,-pi/2,pi/2,12)
                else:
                    self.arc('Laiton',p+Z*r*.993+n*r*.70,u*r*.115,Z*r*.18,.006,0,pi,10)

    def cheminee(self):
        self.groupe='La cheminée et les longues poêles'
        B=self.box
        cy=2.39
        B('Brûlé',-3.947,cy,1.112,.108,2.55,2.2)
        # Les briques réfractaires noircissent au cœur du foyer.
        for j in range(13):
            z=.27+j*.108
            for k in range(10):
                y=1.135+.258*k+(j%2)*.129
                B(self.choix(['Brûlé','Brûlé','Noir']),-3.87,y,z,.09,.25,.102,.004)
        B('P3',-3.413,cy,.126,1.201,2.962,.251,.008)
        B('Ardoise',-3.392,cy,.27,1.26,2.675,.052,.005)
        for e in (-1,1):
            y=cy+e*1.277
            for i in range(5):
                B(self.choix(['P1','P2','P3']),-3.564,y,.39+.272*i,.858,.338,.268,.006)
            for i,(z,d)in enumerate([(1.54,.874),(1.649,.976),(1.731,1.11),(1.813,1.237)]):
                B('P1',-4+d/2,y,z,d,.382+i*.013,.095,.008)
            B('P3',-3.479,y,.277,1.037,.403,.147,.006)
        B('P3',-3.39,cy,2.012,1.236,2.946,.348,.012)
        B('P1',-3.33,cy,2.237,1.354,3.068,.114,.011)
        B('Noyer1',-3.324,cy,2.314,1.37,3.081,.043)
        q=[]
        for z,d,w in ((2.334,1.247,2.94),(3.33,.444,1.696)):
            q.extend([(-4.,cy-w/2,z),(-4.+d,cy-w/2,z),(-4.+d,cy+w/2,z),(-4,cy+w/2,z)])
        self.mesh('P1',q,[(0,1,5,4),(1,2,6,5),(2,3,7,6)],.004)
        for i in [-1,0,1]:
            self.cuivre((-3.068,cy+i*.614,2.628),.221,(.779,0,.627),0,True)
        # Chenets, crémaillère, bûches et foyer.
        for y in [cy-.578,cy+.578]:
            self.tube('Fer',(-3.652,y,.398),(-2.963,y,.398),.032,12)
            self.tube('Fer',(-3.011,y,.311),(-3.011,y,.675),.027)
            self.sphere('Fer',(-3.011,y,.686),.049)
            for e in (-1,1):self.tube('Fer',(-3.011,y+e*.094,.292),(-3.011,y,.371),.025)
        for y in [cy-1.109,cy+1.109]:
            self.tube('Fer',(-3.23,y,.299),(-3.23,y,1.843),.024)
            for j in range(6):
                z=.52+j*.155
                self.tube('Fer',(-3.23,y,z),(-2.997,y,z+.06),.012)
        for j in range(19):
            y=self.u(cy-.672,cy+.672)
            x=self.u(-3.65,-3.16)
            self.sphere(self.choix(['Brûlé','Braise','Braise']), (x,y,.346), self.u(.058,.149), self.u(.04,.101))
        for j in range(9):
            x=-3.555+j%3*.173
            dz=j//3*.089
            self.tube('Brûlé',(x+.035,cy-self.u(.57,.83),.332+dz),(x-.052,cy+self.u(.59,.78),.411+dz),.071,9)
        # Langues de feu aux silhouettes irrégulières et cœurs lumineux.
        for j in range(37):
            x=self.u(-3.675,-3.13)
            y=self.u(cy-.707,cy+.71)
            w=self.u(.024,.084)
            h=self.u(.122,.369)
            z=self.u(.406,.534)
            pts=[];fs=[]
            phase=self.u(0,tau)
            for i in range(8):
                t=i/7
                for k in range(8):
                    f=k*tau/8
                    l=w*(1-.996*t)*(1+.18*sin(k+phase))
                    pts.append((x+l*cos(f)+.48*w*sin(t*9+phase),y+l*.812*sin(f)+.32*w*cos(3*t+phase),z+t*h))
                    if i:
                        q=8*i+k;d=8*i+(k+1)%8
                        fs.append((q-8,d-8,d,q))
            self.mesh(self.choix(['Flamme','Flamme','Flamme','Coeur']),pts,fs,0,True)
        self.lumiere('Flambée',(-3.058,cy,.748),16,.29,rgb=(1.,.245,.039))
        for y in [cy-.674,cy+.63]:
            self.lumiere('Braises',(-3.32,y,.558),4,.16,rgb=(1.,.205,.021))
        # Deux longues poêles posées sur traverses.
        for y,z,inc in [(cy-.346,.847,-.26),(cy+.34,.966,.34)]:
            self.tube('Fer',(-3.229,cy-1.109,z-.013),(-3.229,cy+1.109,z-.013),.016)
            self.cuivre((-3.203,y,z),.212,Z)
            self.tube('Fer',(-3.036,y,z+.039),(-2.004,y+inc,z+.207),.014)
            self.tube('Bois0',(-2.216,y+inc*.798,z+.175),(-2.004,y+inc,z+.207),.026)
            if inc<0:
                self.sphere('Omelette',(-3.205,y,z+.038),.178,.031,36)
                for j in range(23):
                    a=self.u(-pi,pi);r=self.u(.012,.16)
                    self.sphere(self.choix(['Omelette','Omelette','Pain']),(-3.205+r*cos(a),y+r*sin(a),z+.059),self.u(.009,.021),.009,8)
        for j in range(7):
            y=3.709+j%3*.137
            z=.115+j//3*.169
            self.tube('Bois0',(-3.755,y,z),(-3.089+self.u(-.06,.06),y,z+.065),.09,9)
        self.groupe='Préparation des omelettes'
        B('Érable',-1.481,2.414,.876,.877,1.858,.087,.005)
        for x in [-1.823,-1.151]:
            for y in [1.626,3.209]:B('Bois2',x,y,.425,.111,.108,.85)
            B('Bois1',x,2.414,.763,.087,1.677,.145)
            B('Bois1',x,2.414,.192,.074,1.677,.077)
        # Vichy rouge et écru tissé sur la retombée plissée du billot.
        m=self.palette['Lin'].copy();m.name='Auberge • Toile à carreaux'
        self.palette['Vichy']=m
        nt=m.node_tree
        geo=nt.nodes.new('ShaderNodeNewGeometry')
        split=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(geo.outputs[0],split.inputs[0])
        partie=[]
        for axe in [1,2]:
            out=split.outputs[axe]
            for op,val in [('MULTIPLY',167.),('SINE',0.),('GREATER_THAN',0.)]:
                n=nt.nodes.new('ShaderNodeMath');n.operation=op
                n.inputs[1].default_value=val
                nt.links.new(out,n.inputs[0]);out=n.outputs[0]
            partie.append(out)
        somme=nt.nodes.new('ShaderNodeMath');somme.operation='ADD'
        for i in range(2):nt.links.new(partie[i],somme.inputs[i])
        nd=nt.nodes.new('ShaderNodeMath');nd.operation='MULTIPLY';nd.inputs[1].default_value=.5
        nt.links.new(somme.outputs[0],nd.inputs[0])
        rampe=nt.nodes.new('ShaderNodeValToRGB')
        rampe.color_ramp.elements.new(.5)
        for e,k in zip(rampe.color_ramp.elements,['fcf3d8','d28b81','951429']):e.color=couleur(k)
        nt.links.new(nd.outputs[0],rampe.inputs[0])
        nt.links.new(rampe.outputs[0],next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED').inputs[0])
        pts=[];fs=[]
        for i in range(13):
            t=i/12
            for j in range(146):
                y=1.663+j*.0103
                pts.append((-1.063-.027*t+.013*sin(45*y+t)+.004*sin(83*y),y,.836-t*(.704+.009*cos(26*y))))
                if i and j:
                    n=i*146+j
                    fs.append((n-147,n-1,n,n-146))
        self.mesh('Vichy',pts,fs,0,True)
        for y in [1.77,2.361,2.974]:
            self.cuivre((-1.47,y,.9195),.221,Z,0,True)
            a=V((-1.47,y,.954))
            v=V((.18,.11,.322))
            for k in range(7):
                u=V((cos(k*pi/7)*.047,sin(k*pi/7)*.047,0))
                for e in (-1,1):
                    p=a
                    for j in range(1,11):
                        t=j/10
                        q=a+v*t*.63+e*u*sqrt(sin(t*pi))
                        self.tube('Argent',p,q,.00155,6);p=q
            self.tube('Érable',a+v*.63,a+v,.019)
        for y in [2.028,2.745]:
            for i in range(3):
                self.sphere('Ocre',(-1.772+i*.059,y,.951),.026,.032)
        # Le garde-corps sépare la préparation de la circulation.
        for y in [1.385,3.456]:
            self.tour('Laiton',(-.855,y,0),[(.002,0),(.132,.002),(.122,.023),(.053,.058),(.021,.148),(.02,.789),(.031,.82),(.021,.856),(.002,.863)])
            self.sphere('Laiton',(-.855,y,.878),.058)
        self.tube('Laiton',(-.855,1.39,.794),(-.855,3.45,.794),.026)


    def cuisine(self):
        self.groupe='Le passe et ses carreaux'
        B=self.box
        # Passe carrelé au fond, entre le foyer et la cloison du palier.
        for x,w in [(-3.786,.45),(-.828,.42)]:
            B('Chaux',x,4.297,1.56,w,.225,3.12)
        B('Bois0',-2.296,4.282,2.246,3.432,.303,.257,.009)
        B('Chaux',-2.296,4.3,2.854,3.43,.206,.972)
        # Carreaux carrés et joint gris chaud.
        for i in range(6):
            for j in range(20):
                B('Faïence',-3.986+(j+.5)*.166,4.936,.086+.166*i,.1635,.211,.163,.001)
        B('Mortier',-2.326,4.991,.496,3.354,.268,.991)
        B('Étain',-2.312,5.028,1.012,3.415,.524,.044)
        B('Cuivre',-2.312,4.762,1.022,3.416,.02,.043)
        # Faïences du fond et tenture latérale. Vue par la baie du passe.
        B('Chaux',-.676,6,1.579,.201,3.4,3.158)
        B('Mortier',-2.366,7.596,1.285,3.31,.175,2.57)
        for j in range(20):
            for k in range(16):
                B('Faïence',-3.912+j*.16,7.483,.078+k*.16,.156,.036,.156,.002)
        B('Étain',-2.351,7.123,.459,3.204,.659,.916)
        B('Ardoise',-2.351,7.056,.956,3.285,.785,.077)
        for i in range(8):
            x=-3.69+i*.402
            B('Fer',x,6.784,.502,.391,.045,.657)
            B('Étain',x,6.747,.502,.356,.023,.631)
            self.tube('Noir',(x-.123,6.717,.773),(x+.123,6.717,.773),.013)
            self.tube('Fer',(x,6.774,.916),(x,6.695,.916),.035)
        # Cloison d'office avec étagères.
        for z in (.904,1.331,1.734):
            B('Étain',-3.778,5.973,z,.447,1.025,.054)
            for i in range(3):
                c=V((-3.703,5.63+i*.313,z+.027))
                for k in range(i+6):
                    self.tour('Blanc',c+Z*k*.013,[(.001,0),(.056,0),(.119,.027),(.12,.035),(.096,.032),(.068,.012),(.001,.012)])
        for y in [5.493,6.455]:
            for x in [-3.95,-3.592]:B('Étain',x,y,.922,.043,.055,1.846)
        # Hotte martelée en tronc de pyramide, joues saillantes.
        verts=[]
        for x,y,z,w,d in [(-2.212,6.78,1.884,2.58,1.324),(-2.212,7.048,2.783,1.867,.768)]:
            verts.extend([(x+i*w*.5,y+j*d*.5,z)for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]])
        self.mesh('Battue',verts,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],.004)
        B('Noir',-2.212,6.78,1.889,2.599,1.36,.067)
        for f in [0,.25,.5,.75,1]:
            self.tube('Cuivre',(-3.503+2.58*f,6.104,1.912),(-3.146+1.867*f,6.656,2.781),.016)
        for i in range(5):
            x=-3.296+i*.55
            self.tube('Fer',(x,7.358,2.055),(x,7.358,1.818),.017)
            self.cuivre((x,7.437,1.47),.183,-Y,.344)
            self.cuivre((x,7.094,1.),.19,Z,0,True)
        self.lumiere('Fourneaux',(-2.235,6.759,1.824),32,1.285,(-2.232,6.592,1),(.997,.754,.505))
        # Les casseroles suspendues au-dessus du passe, fonds tournés vers la salle.
        for j in range(6):
            x=-3.315+j*.412;r=[.184,.166,.145,.179,.169,.125][j]
            self.tube('Fer',(x,4.104,2.243),(x,4.034,2.243),.011)
            self.cuivre((x,3.998,1.964-r*.27),r,Y,.278-r*.61)
        for i in range(7):
            x=-3.755+i*.483
            for j in range(2):
                if i==3:continue
                z=2.561+j*.384
                if i<4:
                    r=[.169,.18,.151][i]
                    self.cuivre((x,3.995,z),r,Y,0,True)
                    self.tube('Laiton',(x,4.201,z+r*1.11),(x,4.086,z+r*1.11),.008)
                else:
                    self.cuivre((x,4.087,z),.145,Y,.078)
                    self.tube('Laiton',(x,4.201,z+.21),(x,4.097,z+.21),.009)
        self.cadre(-2.303,4.149,2.739,.707,.686,.02)
        self.cuivre((-2.906,4.957,1.034),.187,Z,0,True)
        self.cuivre((-1.127,4.937,1.034),.162,Z)
        for i in range(2):
            for j in range(7):
                self.assiette((-2.33+.355*i,5.019,1.034+j*.013),.142)
        # Batterie d'ustensiles à long manche, entre âtre et passe.
        for j in range(4):
            x=-3.631+.088*j
            self.tube('Fer',(x,4.017,.103),(x+.061,4.098,1.998),.016)
            self.cuivre((x+.061,4.098,1.95),.077,Z)
        B('Fer',-3.492,4.04,.08,.458,.182,.156)
        B('Cuivre',-3.471,4.06,1.731,.453,.119,.268)
        for j in range(8):
            z=.136+j*.242
            B('Faïence',-.836,4.168,z,.395,.042,.236,.002)
        self.lumiere('Reflets sur les cuivres',(-1.804,3.326,2.626),9,1.096,(-2.21,4.001,1.89),(.98,.801,.637))

    def assiette(self,p,r):
        self.tour('Blanc',p,[(.001,0),(.058,0),(.077,.007),(r-.004,.025),(r,.029),
                              (r-.002,.032),(r-.031,.0265),(.078,.011),(.001,.008)],38)
        self.tour('Anis',p,[(r-.019,.02995),(r-.017,.03028)],38)

    def cadre(self,x,y,z,w,h,angle=0,mode=0):
        # Affiches originales en relief. Papiers, filets dorés et profils du Mont.
        p=V((x,y,z));u=V((cos(angle),sin(angle),0));v=V((sin(angle),-cos(angle),0))
        def boite(m,dx,dz,r,t,l,ep=.011):
            a=p+u*dx+Z*dz+v*r
            self.box(m,*a,t,ep,l,.001,angle)
        boite('Noyer0',0,0,0,w,h,.061)
        boite('Lin',0,0,.033,w-.047,h-.047)
        for e in [-1,1]:
            boite('Laiton',e*(w*.5-.017),0,.034,.008,h-.023)
            boite('Laiton',0,e*(h*.5-.017),.034,w-.023,.009)
        boite('P2',0,0,.04,w*.79,h*.79,.005)
        if mode%2==0:
            for i in range(18):
                x=(i-8.5)*.042
                hauteur=(1-abs(x)*2.5)**1.35*self.u(.354,.711)
                boite('Ardoise',w*x,(-.243+hauteur/2)*h,.045,w*.0421,h*hauteur,.0021)
            boite('Ardoise',w*.007,.165*h,.0458,.031*w,h*.411,.002)
            for i in range(7):boite('D3',w*self.u(-.175,.175),h*(-.25-i*.017),.045,w*self.u(.145,.319),h*.008,.002)
        else:
            # Portrait stylisé en camaïeu sur fond sépia.
            u2=[(-.331,-.301),(-.321,-.124),(-.129,-.012),(-.126,.134),(-.181,.251),(-.154,.304),(.004,.326),(.173,.294),(.132,.193),(.158,.121),(.115,.089),(.126,.021),(.069,-.026),(.241,-.115),(.349,-.305)]
            self.mesh('D1',[p+a*w*u+b*h*Z+.046*v for a,b in u2],[tuple(reversed(range(len(u2))))])
            for i in range(3):boite('Lin',.009*w,(-.144-.052*i)*h,.048,w*.029,h*.021,.001)
    def arche(self):
        # Passage réservé à l'arrière de la salle. Arc plein cintre en granit.
        self.groupe='Le passage de pierre et le palier'
        B=self.box
        x=.177;y=5.689;h=1.666;r=.672
        for e in [-1,1]:
            for i in range(6):
                B('P'+str(self.rng.randrange(4)),x+e*.806,y,h*(i+.5)/6,.25,.386,h/6-.006,.005)
            B('P2',x+e*.816,y,h-.03,.312,.422,.093,.006)
        def claveau(a,b,ri,ro,m,z0=False):
            vs=[(x+rr*cos(t),y+dy,h+rr*sin(t)if not(z0 and rr==ro)else 3.16)
                for dy in [-.18,.18] for rr,t in ((ri,a),(ro,a),(ro,b),(ri,b))]
            self.mesh(m,vs,[(0,1,2,3),(4,7,6,5),(1,0,4,5),(2,1,5,6),(3,2,6,7),(0,3,7,4)],.003)
        for i in range(13):
            a=i*pi/13;b=(i+1)*pi/13
            claveau(a+.003,b-.003,r,.94,'P'+str(self.rng.randrange(5)))
            claveau(a,b,.941,.942,'Chaux',True)
        B('Chaux',1.257,y,1.556,.284,.342,3.112)
        B('Chaux',-.83,y,1.56,.148,.353,3.12)
        B('Bois0',.256,y,3.106,2.283,.407,.139)
        # Dallage et petit escalier de service menant au palier.
        B('P2',1.43,6.777,1.587,.285,1.837,3.174)
        for i in range(6):
            z=(i+1)*.148
            B('Bois0',.211,6.019+.297*i,z/2,1.872,.295,z,.003)
            B('Noyer0',.211,6.009+.297*i,z,1.884,.32,.031)
        for e in (-1,1):
            xx=.213+.888*e
            self.tube('Laiton',(xx,5.95,.953),(xx,7.584,1.899),.029)
            for j in range(6):
                yy=6.019+.297*j
                self.tube('Fer',(xx,yy,(j+1)*.148),(xx,yy,1.+.172*j),.012)
        self.cadre(.181,7.516,2.19,.654,.815)
        self.lumiere('Palier',(.331,6.892,2.42),18,.181)
        # Panneaux de portraits sur mur de fond.
        for i in range(5):
            for j in range(2):
                self.cadre(1.966+i*.556,7.525,1.504+j*.827,.488,.654,0,i+j)
        for i in range(3):
            y0=[.165,2.547,5.025][i]
            dy=[2.322,2.461,2.462][i]
            if i==1:
                B('Noyer1',4.548,y0+dy/2,1.991,.14,2.031,1.493)
                B('Miroir',4.474,y0+dy/2,1.991,.023,1.901,1.353)
                for e in (-1,1):
                    B('Laiton',4.459,y0+dy/2+.967*e,1.991,.042,.034,1.443)
                    B('Laiton',4.46,y0+dy/2,1.991+.704*e,.042,1.94,.033)
            else:
                for j in range(3):
                    for k in range(2):
                        self.cadre(4.594,y0+(j+.5)*dy/3,1.548+k*.87,.62,.695,-pi/2,i+j+k)
        # L'horloge de parquet peinte en rouge, à droite du passage.
        x=1.829;y=5.413
        for z,w,d,h in [(.142,.569,.4,.279),(.317,.508,.382,.069),(.978,.436,.34,1.289),(1.665,.477,.361,.097),(2.01,.585,.391,.613),(2.356,.632,.423,.094)]:
            B('Rouge',x,y,z,w,d,h,.009)
        B('Noyer2',x,y-.177,.96,.291,.034,1.074)
        self.tube('Laiton',(x,y-.208,.625),(x,y-.208,1.469),.009)
        self.tour('Laiton',(x,y-.219,.611),[(0,0),(.092,0),(.108,.022),(.084,.044),(0,.05)],40,-Y)
        self.tour('Laiton',(x,y-.19,2.018),[(.01,0),(.185,0),(.231,.029),(.221,.055),(.19,.058),(.184,.044)],48,-Y)
        self.tube('Faïence',(x,y-.203,2.018),(x,y-.236,2.018),.19,44)
        for i in range(12):
            a=i*tau/12
            self.tube('Noir',(x+.141*sin(a),y-.241,2.018+.141*cos(a)),(x+.17*sin(a),y-.241,2.018+.17*cos(a)),.006)
        for a,l in [(.971,.142),(-1.186,.089)]:
            self.tube('Noir',(x,y-.247,2.018),(x+l*sin(a),y-.247,2.018+l*cos(a)),.007)
        self.sphere('Laiton',(x,y-.254,2.018),.017)
        for xloc in [-.22,0,.22]:
            self.tour('Rouge',(x+xloc,y,2.403),[(.043,0),(.023,.034),(.054,.066),(.04,.084),(.002,.13)],18)


    def chaise(self,x,y,ang):
        p=V((x,y,0))
        u=V((cos(ang),sin(ang),0));v=V((-sin(ang),cos(ang),0))
        def pt(a,b,z):return p+u*a+v*b+Z*z
        def b(m,a,t,z,w,d,h,r=.003):self.box(m,*pt(a,t,z),w,d,h,r,ang)
        b('Noyer0',0,0,.443,.442,.418,.055,.008)
        b('Velours',0,0,.478,.411,.403,.03,.009)
        for i in [-1,1]:
            for j in [-1,1]:
                self.tube('Noyer2',pt(.21*i,.204*j,0),pt(.19*i,.172*j,.438),.017,8,.024)
            self.tube('Noyer2',pt(.19*i,-.172,.417),pt(.198*i,-.237,.906),.022,8)
            b('Noyer1',.185*i,0,.396,.047,.391,.065)
            self.tube('Noyer1',pt(.197*i,-.192,.202),pt(.197*i,.19,.202),.01)
            self.tube('Noyer0',pt(.191*i,-.187,.546),pt(-.192*i,-.23,.82),.014,7)
        b('Noyer0',0,-.234,.874,.442,.056,.082,.009)
        b('Noyer0',0,-.187,.532,.409,.041,.033)
        b('Laiton',0,-.208,.672,.036,.037,.033)
        b('Noyer0',0,.185,.391,.41,.056,.073)
        b('Noyer0',0,-.003,.201,.398,.031,.032)

    def nappe(self,x,y,w,d):
        # Les quatre pans tombent de manière indépendante avec un retour plissé aux angles.
        z=.776;lx=w/2;ly=d/2
        self.box('Lin',x,y,z-.003,w,d,.006,.001)
        for axe in range(2):
            for sig in [-1,1]:
                pts=[];faces=[]
                a,b=(lx,ly) if axe==0 else (ly,lx)
                for i in range(81):
                    s=i/40-1
                    co=s*a;bord=abs(s)**8
                    for j in range(12):
                        t=j/11
                        plis=t*(.011*sin(19*co+axe)+.008*cos(33*co+1.8*t)+.018)
                        c=co+t*(.06+.022*cos(co*24))*s*bord
                        e=sig*(b+plis+(.037*bord*t))
                        h=z-t*(.227+.113*bord+.015*cos(co*8.4+sig))
                        pts.append((x+c,y+e,h) if not axe else(x+e,y+c,h))
                        if i and j:
                            k=i*12+j
                            f=(k-13,k-1,k,k-12)
                            faces.append(f if (axe==0)==(sig>0)else f[::-1])
                self.mesh('Lin',pts,faces,0,True)
        # Un pan triangulaire à chaque angle masque le fond de table.
        for i in [-1,1]:
            for j in [-1,1]:
                a=(x+lx*i,y+ly*j,z-.003)
                self.mesh('Lin',[a,(x+(lx-.147)*i,y+(ly+.019)*j,z-.225),
                    (x+(lx+.048)*i,y+(ly+.049)*j,z-.378),
                    (x+(lx+.015)*i,y+(ly-.131)*j,z-.238)],[(0,1,2),(0,2,3)])

    def verre(self,p,e):
        self.tour('Verre',p,[(r*e,z*e)for r,z in [
            (.001,0),(.033,0),(.035,.002),(.03,.003),(.008,.007),(.003,.013),(.0025,.074),(.005,.078),
            (.021,.087),(.039,.102),(.044,.129),(.042,.154),(.035,.182),(.034,.183),(.033,.182),
            (.04,.154),(.042,.129),(.037,.102),(.019,.091),(.005,.083),(.001,.082)]],28)
    def place(self,x,y,face):
        # Couvert face au centre de la table.
        p=V((x,y,.777));u=X*face;v=Y*face;B=self.box
        self.assiette(p,.133)
        for i in range(3):
            B('Lin',x+.001*i,y,.799+i*.003,.157-i*.004,.065,.003,.001,face*.102)
        self.arc('Laiton',p+Z*.021,v*.034,Z*.018,.004,0,pi,18)
        for e in (-1,1):
            a=p+u*e*.166+Z*.003
            self.tube('Argent',a-v*.102,a+v*.029,.0055,9,.0035)
            self.tube('Argent',a-v*.1,a-v*.033,.0082,9,.005)
            if e==-1:
                B('Argent',a.x,a.y+face*.042,.782,.024,.031,.004,.001)
                for i in [-3,-1,1,3]:
                    self.tube('Argent',a+v*.052+u*i*.003,a+v*.092+u*i*.003+Z*.004,.0017,6,.0007)
            else:
                B('Argent',a.x,a.y+face*.068,.784,.016,.112,.005,.001)
        self.verre(p+u*.22+v*.112,1)
        self.verre(p+u*.298+v*.133,.747)
    def table(self,x,y,w):
        B=self.box
        B('Noyer0',x,y,.733,w,.933,.073,.007)
        for e in (-1,1):
            xx=x+e*(w/2-.103)
            for j in (-1,1):
                self.tour('Noyer2',(xx,y+.373*j,0),[(.01,0),(.04,.002),(.04,.035),(.022,.058),(.025,.16),(.034,.266),(.046,.298),(.026,.351),(.044,.373),(.039,.627),(.055,.659),(.055,.718)])
            B('Noyer1',xx,y,.602,.081,.82,.192)
        self.nappe(x,y,w+.016,.937)
        for u in (-1,1):
            for e in (-1,1):
                xx=x+u*w*.249
                self.place(xx,y-.258*e,e)
                self.chaise(xx+self.u(-.02,.02),y-e*self.u(.634,.695),pi*(1-e)/2+self.u(-.073,.073))
        # Baguettes dans un panier de vannerie, carafe et ménagère.
        q=V((x+.132,y,.777))
        for i in range(8):
            z=i*.012
            self.tour('Pain',q,[(.052+.3*z,z),(.057+.3*z,z+.004),(.056+.3*z,z+.009),(.051+.3*z,z+.012)],23)
        for i in range(12):
            a=tau*i/12;v=V((sin(a),cos(a),0))
            self.tube('Ocre',q+v*.054,q+v*.08+.1*Z,.0035,7)
        for j in range(5):
            a=tau*j/5
            u=V((cos(a),sin(a),0))
            v=V((-sin(a),cos(a),0))
            p=q+u*.03
            h=self.u(.168,.224)
            self.tube('Pain',p,p+Z*h+u*.037,.021,12,.025)
            self.sphere('Pain',p+Z*h+u*.037,.025,.027)
            for g in range(3):
                t=.60+g*.14;c=p+(Z*h+u*.037)*t+u*.022
                self.tube('Ocre',c-.013*v,c+.013*v+.013*Z,.003,6)
        p=V((x-.114,y,.776))
        self.tour('Bouteille',p,[(.001,0),(.032,0),(.035,.003),(.035,.169),(.032,.19),(.014,.209),(.012,.281),(.016,.286),(.015,.299),(.008,.299)])
        self.tour('Lin',p,[(.0355,.036),(.0355,.135)])
        self.tour('Velours',p,[(.0356,.068),(.0356,.089)])
        self.tour('Laiton',p,[(.0127,.231),(.0127,.27)])
        for j in (-1,1):
            t=V((x,j*.046+y,.776))
            self.tour('Faïence'if j==1 else'Noyer2',t,[(.001,0),(.026,0),(.024,.039),(.022,.061),(.012,.076),(.02,.08)])
            self.sphere('Étain',t+Z*.078,.022,.014)

    def brasserie(self):
        self.groupe='Nappes, verrerie et chaises à croisillons'
        for j,(x,y,w)in enumerate([(2.736,1.449,2.125),(2.835,3.719,2.112),(3.182,6.37,1.865)]):
            self.table(x,y,w)
            self.lustre(x,y,2.245,.875)
        # Guéridon de service, bouquets et réserve de verres.
        x=1.079;y=3.837
        self.tour('Noyer2',(x,y,0),[(.001,0),(.258,.002),(.246,.024),(.102,.085),(.068,.173),(.048,.482),(.085,.592),(.083,.764),(.249,.829),(.303,.84),(.32,.866),(.001,.866)],32)
        self.tour('Cuivre',(x,y,.867),[(.001,0),(.315,0),(.32,.01),(.312,.015),(.001,.015)],36)
        self.tour('Blanc',(x,y,.882),[(.001,.001),(.059,.001),(.091,.082),(.067,.168),(.047,.213),(.054,.243),(.039,.24),(.041,.19)],32)
        self.tour('Anis',(x,y,.882),[(.075,.139),(.073,.15)],32)
        for i in range(14):
            a=tau*i/14
            u=V((cos(a),sin(a),0))
            v=V((-sin(a),cos(a),0))
            c=V((x,y,1.083))
            p=c+u*self.u(.037,.182)+Z*self.u(.18,.39)
            self.tube('Sapin',c,p,.0024,6)
            self.sphere('Ocre',p,.015,.012,8)
            for j in range(6):
                f=tau*j/6
                self.sphere('Velours'if i%3 else'Lin',p+u*.018*sin(f)+v*.019*cos(f),.014,.017,8)
            for j in [-1,1]:
                d=c.lerp(p,self.u(.34,.8))
                self.mesh('Anis',[d,d+u*.024+j*.008*v+Z*.069,d+j*.061*v+Z*.092,d-u*.017+j*.009*v+Z*.027],[(0,1,2,3)])
        self.lustre(-1.348,2.66,2.326,.744)
        self.lumiere('Rebond de salle',(.322,1.925,2.836),71,1.4,(.329,4.51,1.521),(.999,.817,.65))

    def lustre(self,x,y,h,diam):
        # Suspension à réservoir en laiton et globe de verre vert à jupe opaline.
        c=V((x,y,h));d=diam
        self.tube('Laiton',c-Z*.035,c+Z*(3.225-h),.009)
        self.tour('Laiton',(x,y,3.159),[(.006,0),(.072,.056),(.078,.083),(.001,.084)])
        for z in [-.051,.133,.331,.5]:
            self.sphere('Laiton',c+Z*z,.031)
        for i in range(3):
            f=tau*i/3
            u=V((cos(f),sin(f),0))
            self.tube('Laiton',c+Z*.584,c+Z*.184+u*.251*d,.004)
            self.arc('Laiton',c+.122*Z+.147*d*u,.086*d*u,.104*Z,.006,pi,2.28*pi,16)
        self.tour('Laiton',c,[(.002,-.1),(.042,-.057),(.045,-.043),(.012,-.026),(.072,-.012),(.105,.037),(.099,.076),(.058,.093),(.048,.122),(.022,.126)])
        self.tour('Opaline',c,[(.069,.094),(.102,.138),(.101,.192),(.061,.221),(.043,.288),(.042,.337),(.031,.336)],32)
        self.tour('Anis',c,[(d*.271,.168),(d*.258,.204),(d*.141,.273),(.081,.343),(.077,.361)])
        self.tour('Lueur',c,[(d*.268,.164),(d*.239,.198),(d*.12,.263),(.067,.319)])
        self.tour('Laiton',c,[(d*.263,.161),(d*.272,.166),(d*.268,.181),(d*.264,.179)],36)
        self.lumiere('Lanterne de salle',c-Z*.126,32,.179)
        self.lumiere('Lueur de plafond',c+Z*.421,7,.163)

def construire(s,coll):
    a=Maison(coll)
    a.murs()
    a.cheminee()
    a.cuisine()
    a.arche()
    a.brasserie()
    a.fin()
    def cadre(k,titre,eye,look,mm,ev):
        return dict(id='H%02d'%k,titre=titre,eye=eye,look=look,mm=mm,ev=ev,az=288,alt=26)
    vues=[
        cadre(1,'La batterie de cuivre',(.035,1.161,1.555),(-2.42,3.158,1.49),20,.13),
        cadre(2,'La salle au seuil de la cour',(.196,.87,1.536),(.182,4.061,1.475),16.5,.27),
        cadre(3,'Le service sous les solives',(3.862,.381,1.537),(2.017,4.263,1.251),22,.51),
        cadre(4,'Les poêles à long manche',(-1.321,1.164,1.519),(-3.05,2.666,.937),33,.34)]
    return dict(
        nom='La Mère Poulard, la cuisine et la salle basse',
        source=['P099','P101','P103','P104','https://www.aubergelamerepoulard.com/',
                'https://www.aubergelamerepoulard.com/meilleur-restaurant-mont-saint-michel/',
                'Traverse/Construction/Rue/zones/entree/rue-entree.json',
                'Traverse/Controle/Rue/journaux/rue-entree.journal.json'],
        repere=dict(batiment='003',seuil=[0,0,0],sortie=[0,-1,0],seuil_mont=[35.845,-110.876,8.4],
                    normale_mont=[-.201,-.98,0],largeur=8.7,profondeur=7.7,hauteur=3.37),
        observations='Menuiseries carmin et piliers, cheminée à gauche, batterie de cuivres sur deux registres, poêles à long manche, hotte martelée, passe carrelé, solives sombres, billot et vichy. Les photos de l’auberge montrent aussi les nappes claires, chaises à croisillons, portraits encadrés, horloge rouge et arc en pierre.',
        hypotheses='Visite autonome. Rapprochement de la cuisine et de la salle sur un même niveau, disposition, dimensions et palier supposés. Affiches, silhouettes et mobilier recréés. Le seuil projeté sur la cour du Boulevard sert au repérage. Le passage vers le village doit changer de scène.',
        chemin=[[0,0,1.55],[.113,1.332,1.55],[.148,3.38,1.55],[.176,5.36,1.55]],
        vues=vues,lumieres=len(a.lampes),sommets=sum(len(v[0])for v in a.batches.values()),
        faces=sum(len(v[1])for v in a.batches.values()),materiaux=len(a.palette))

