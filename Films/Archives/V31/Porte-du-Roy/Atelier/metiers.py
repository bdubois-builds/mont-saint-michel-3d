"""Menuiserie, serrurerie, pierre et couverture. Mètres dans le repère du tournage."""
from maillage import *
from math import sin,cos,pi,sqrt,ceil,floor,tau,atan2,hypot
from collections import Counter
import random,json
Z=V((0,0,1));X=V((1,0,0));Y=V((0,1,0))
def az(a):return V((cos(a),sin(a),0))
rng=random.Random(303137);u=rng.uniform;choix=rng.choice
stats=Counter();journal=[];meshes=[];zones={};mats={}
nuances={
'Mortier':(.215,.187,.143),'Veine':(.302,.263,.205),'Gris chaud':(.251,.216,.173),'Gris clair':(.356,.300,.227),'Roux':(.32,.215,.134),'Gris':(.235,.21,.181),'Quartz':(.362,.311,.229),
'Fer':(.023,.024,.020),'Patine':(.079,.113,.103),'Cuivre':(.23,.104,.055),'Or':(.48,.244,.069),'Zinc':(.131,.127,.121),
'Noir':(.011,.0075,.005),'Chêne':(.096,.052,.031),'Noyer':(.048,.023,.016),'Rouille':(.195,.041,.028),'Sang':(.217,.018,.019),'Tavelé':(.095,.018,.016),
'Lin':(.686,.598,.478),'Crème':(.80,.638,.292),'Ivoire':(.81,.738,.577),'Bordeaux':(.20,.011,.018),'Lettre':(.084,.014,.012),'Amande':(.105,.183,.145),'Vieux gris':(.218,.202,.17),
'Reflet':(.072,.063,.058),'Ombre':(.034,.026,.025),'Verre':(.687,.612,.474),'Plomb':(.047,.054,.060),'Porcelaine':(.807,.767,.644),
'Laurier':(.032,.089,.019),'Pousse':(.16,.226,.043),'Lierre':(.039,.086,.025),'Vert gris':(.123,.214,.071),'Rubis':(.51,.022,.026),'Blanc':(.765,.693,.54),'Pollen':(.539,.354,.042),'Terre':(.049,.027,.015)}
roche=list(nuances)[:7];feuilles=['Laurier','Pousse','Lierre','Vert gris','Rubis','Blanc']
schistes=['Fumée','Graphite','Ardoise','Lilas','Acier','Gris bleu','Gris fer']
for n,c in zip(schistes,[(.056,.065,.079),(.045,.055,.065),(.066,.081,.100),(.075,.078,.103),(.087,.101,.118),(.071,.085,.111),(.103,.11,.117)]):nuances[n]=c
bois=['Bois flotté '+str(i+1) for i in range(6)]
for n,k in zip(bois,[.65,.89,1.,1.14,1.22,1.36]):nuances[n]=(.186*k,.130*k,.084*k)
def materiau(n):
    if n in mats:return mats[n]
    c=nuances[n];m=bpy.data.materials.new('Rue 31 • '+n);mats[n]=m
    m.use_nodes=True;m.diffuse_color=(*c,1.)
    t=m.node_tree;bs=next(q for q in t.nodes if q.type=='BSDF_PRINCIPLED');bs.location=(300,300)
    out=next(q for q in t.nodes if q.type=='OUTPUT_MATERIAL');out.location=(875,300)
    def node(typ,x,y,titre):
        q=t.nodes.new('ShaderNode'+typ);q.location=(x,y);q.label=titre;return q
    def mise(inp,a):
        if isinstance(a,bpy.types.NodeSocket):t.links.new(a,inp)
        elif isinstance(a,tuple):inp.default_value=(*a,1)
        else:inp.default_value=a
    geo=node('NewGeometry',-1690,400,'Coordonnées du Mont')
    def bruit(k,h,titre,d=3,rough=.65):
        q=node('TexNoise',-1430,h,titre);mise(q.inputs['Vector'],geo.outputs['Position'])
        for i,v in [('Scale',k),('Detail',d),('Roughness',rough)]:mise(q.inputs[i],v)
        return q.outputs['Fac']
    def mapv(a,l,r,b,h,x,y):
        q=node('MapRange',x,y,'Seuils');q.interpolation_type='SMOOTHSTEP'
        for i,v in enumerate((a,l,r,b,h)):mise(q.inputs[i],v)
        return q.outputs[0]
    def mix(k,a,b,x,y,titre,op='MIX'):
        q=node('MixRGB',x,y,titre);q.blend_type=op
        for i,v in enumerate((k,a,b)):mise(q.inputs[i],v)
        return q.outputs[0]
    def teinte(z):return tuple(e*z for e in c)
    metal=n in ['Fer','Patine','Cuivre','Or','Zinc','Plomb']
    bs.inputs['Roughness'].default_value=.52 if n in feuilles else .45 if metal else .84
    bs.inputs['Specular IOR Level'].default_value=.23 if n in feuilles else .36
    if metal:bs.inputs['Metallic'].default_value=.71
    if n in schistes:bs.inputs['Roughness'].default_value=.585
    if n in bois+['Chêne','Noyer','Rouille','Sang','Tavelé','Vieux gris','Amande']:
        mul=node('VectorMath',-1630,-360,'Fil debout');mul.operation='MULTIPLY'
        mise(mul.inputs[0],geo.outputs['Position']);mul.inputs[1].default_value=(2.9,2.9,.25)
        bs.inputs['Roughness'].default_value=.648
    else:mul=None
    if n in ['Reflet','Ombre','Verre']:
        mise(bs.inputs['Base Color'],c)
        mise(bs.inputs['Roughness'],.235 if n!='Verre' else .075)
        mise(bs.inputs['IOR'],1.49)
        if n=='Verre':
            # Une seule peau de verre aux impostes, transparente pour les ombres.
            tr=node('BsdfTransparent',320,540,'Transmission')
            mise(tr.inputs[0],(.78,.758,.719))
            fr=node('Fresnel',430,740,'Vitrage à incidence rasante')
            q=node('MixShader',650,370,'Éclat en bord de vue')
            for i,v in enumerate((fr.outputs[0],tr.outputs[0],bs.outputs[0])):mise(q.inputs[i],v)
            mise(out.inputs[0],q.outputs[0])
        else:mise(bs.inputs['Metallic'],.25)
        return m
    if n in feuilles:
        vari=bruit(5.2,300,'Variations du feuillage',2)
        col=mix(mapv(vari,.29,.70,0,1,-1120,450),teinte(.55),teinte(1.58),-800,520,'Pointes éclairées')
        mise(bs.inputs['Base Color'],col)
        tr=node('BsdfTranslucent',300,510,'Lumière à travers le limbe');mise(tr.inputs[0],col)
        q=node('MixShader',620,350,'Face et revers')
        for i,v in enumerate((.285,bs.outputs[0],tr.outputs[0])):mise(q.inputs[i],v)
        mise(out.inputs[0],q.outputs[0])
    else:
        a=bruit(1.18 if n!='Pelouse' else .77,940,'Patine');b=bruit(12.1,510,'Microlief',5,.68);grain=bruit(157,50,'Quartz et grains',2,.53)
        if mul:
            for q in t.nodes:
                if q.label=='Microlief':mise(q.inputs['Vector'],mul.outputs[0])
        col=mix(mapv(a,.30,.71,0,1,-1180,970),teinte(.61),teinte(1.32),-890,940,'Sous-ton')
        col=mix(1,col,mapv(b,.31,.69,.60,1.41,-1180,560),-665,730,'Mouchetures','MULTIPLY')
        col=mix(1,col,mapv(grain,.3,.73,.53,1.44,-1180,200),-464,580,'Grain','MULTIPLY')
        if n in roche or n in schistes:
            tache=bruit(4.25,-360,'Îlots de lichen',6,.74)
            col=mix(mapv(tache,.644 if n in schistes else .598,.696 if n in schistes else .651,0,.53,-1040,-295),col,(.429,.404,.331),-206,790,'Lichen gris')
            col=mix(mapv(tache,.272,.35,.36,0,-829,-330),col,(.099,.11,.038),21,654,'Mousses')
        if n in schistes:
            l=sum(c)/3
            col=mix(.76,col,tuple(.83*(e*.61+.39*l) for e in c),41,880,'Schiste grisé')
        if n in ['Ivoire','Lettre','Or','Crème','Lin','Bordeaux','Rouille','Sang']:col=mix(.74,col,c,-133,747,'Peinture')
        mise(bs.inputs['Base Color'],col)
        p=None
        for i,(tex,dist,force) in enumerate(((grain,.006,.48),(b,.019,.62))):
            q=node('Bump',-430+i*233,-55,'Relief du matériau')
            mise(q.inputs['Strength'],force);mise(q.inputs['Distance'],dist*(.035 if n in schistes else .086 if metal else .17 if n not in roche else .65))
            mise(q.inputs['Height'],tex)
            if p:mise(q.inputs['Normal'],p)
            p=q.outputs[0]
        mise(bs.inputs['Normal'],p)
    if n in ('Ambre','Opale','Laiton clair'):
        puissance={'Ambre':4.5,'Opale':1.7,'Laiton clair':.12}
        mise(bs.inputs['Emission Color'],c);mise(bs.inputs['Emission Strength'],puissance[n])
    assert all(l.is_valid for l in t.links)
    return m
def parent(s):
    global racine
    racine=bpy.data.collections.new('V31   /   De la Vieille Auberge à la porte du Roy')
    s.collection.children.link(racine)
def section(n):
    if n not in zones:
        c=bpy.data.collections.new('31   '+n);racine.children.link(c);zones[n]=c
    return zones[n]
class Lot:
    def __init__(self,quartier,titre):
        self.c=section(quartier);self.titre='V31 • '+titre
        self.v=[];self.f=[];self.m=[];self.ns={}
    def sommet(self,a):
        self.v.extend(tuple(p) for p in a);return len(self.v)-len(a)
    def faces(self,faces,m):
        self.f.extend(faces);self.m.extend([self.ns.setdefault(m,len(self.ns))]*len(faces))
    def fac(self,p,m):
        i=self.sommet(p);self.faces([tuple(range(i,i+len(p)))],m)
    def tube(self,A,m,ferme=True):
        """Anneaux tournés dans le sens direct autour de l'axe."""
        n=len(A[0]);i=self.sommet([p for r in A for p in r])
        f=[(j+k,j+(k+1)%n,j+(k+1)%n+n,j+k+n)for j in range(i,i+(len(A)-1)*n,n)for k in range(n)]
        if ferme:f.extend([tuple(range(i+n-1,i-1,-1)),tuple(range(i+(len(A)-1)*n,i+len(A)*n))])
        self.faces(f,m)
    def rond(self,a,b,r,m,n=6,r2=None):
        v=(b-a).normalized();e=v.orthogonal().normalized();f=v.cross(e)
        basis=[e*cos(t*tau/n)+f*sin(t*tau/n)for t in range(n)]
        self.tube([[a+k*r for k in basis],[b+k*(r if r2 is None else r2)for k in basis]],m)
    def bloc(self,a,b,w,h,m):
        e=(b-a).normalized();f=Z.cross(e).normalized()*w/2;g=e.cross(f.normalized())*h/2
        self.tube([[o-f-g,o+f-g,o+f+g,o-f+g]for o in (a,b)],m)
    def tourne(self,p,rz,m,n=18,ferme=True):
        self.tube([[p+az(t*tau/n)*r+Z*z for t in range(n)]for r,z in rz],m,ferme)
    def fin(self,smooth=False):
        if not self.f:return
        me=bpy.data.meshes.new(self.titre);me.from_pydata(self.v,[],self.f)
        for m in self.ns:me.materials.append(materiau(m))
        me.polygons.foreach_set('material_index',np.array(self.m,'i'))
        if smooth:me.polygons.foreach_set('use_smooth',np.ones(len(self.m),bool))
        me.update();assert not me.validate(),self.titre
        o=bpy.data.objects.new(self.titre,me);self.c.objects.link(o);meshes.append(o)
        journal.append([o.name,len(self.v),len(self.f)])
        self.v.clear();self.f.clear();self.m.clear()
        return o
base={int(k):v for k,v in json.loads((J/'Facades.json').read_text()).items()}
fonts={}
class Face(Lot):
    def __init__(self,j,titre,nom):
        super().__init__(titre,nom);self.j=j
        a,b=base[j];self.O=V((*a,0));v=V((*b,0))-self.O
        self.U=v.normalized();self.N=Z.cross(self.U);self.L=v.length
    def p(self,s,d,z):return self.O+self.U*s+self.N*d+Z*z
    def local(self,x):
        v=x-self.O
        return v.dot(self.U),v.dot(self.N),v.z
    def pr(self,pt,a,b,m):
        if sum(x*v-y*h for (x,y),(h,v) in zip(pt,pt[1:]+pt[:1]))<0:pt=pt[::-1]
        self.tube([[self.p(x,r,z)for x,z in pt]for r in (b,a)],m)
    def rect(self,x,y,a,b,z,t,m):
        self.pr([(x,z),(y,z),(y,t),(x,t)],a,b,m)
    def trait(self,x,z,y,t,a,b,w,m):
        c=(t-z)*w/2/hypot(t-z,y-x);d=(x-y)*w/2/hypot(t-z,y-x)
        self.pr([(x+c,z+d),(y+c,t+d),(y-c,t-d),(x-c,z-d)],a,b,m)
    def disc(self,x,z,a,b,r,m,n=24,ry=None):
        self.pr([(x+cos(j*tau/n)*r,z+sin(j*tau/n)*(ry or r)) for j in range(n)],a,b,m)
    def cadre(self,x,y,a,b,z,t,w,m):
        for g,h in [(x,x+w),(y-w,y)]:self.rect(g,h,a,b,z,t,m)
        for g,h in [(z,z+w),(t-w,t)]:self.rect(x+w,y-w,a,b,g,h,m)
    def courbe(self,pts,r,m='Fer',n=8):
        for a,b in zip(pts,pts[1:]):self.rond(self.p(*a),self.p(*b),r,m,n)
    def texte(self,txt,x,z,w,h,d,m,font='Serif-Bold',t=.005):
        if font not in fonts:fonts[font]=bpy.data.fonts.load('/usr/share/fonts/truetype/liberation/Liberation'+font+'.ttf')
        f=bpy.data.curves.new('Calque','FONT');f.font=fonts[font];f.body=txt;f.resolution_u=6;f.extrude=.009
        o=bpy.data.objects.new('Calque',f)
        me=o.to_mesh();verts=[v.co.copy()for v in me.vertices]
        mn=np.min(verts,axis=0);mx=np.max(verts,axis=0);c=(mn+mx)/2;dx,dy,dz=mx-mn
        q=self.sommet([self.p(x-(p.x-c[0])*w/dx,d+(p.z-mn[2])*t/dz,z+(p.y-c[1])*h/dy)for p in verts])
        self.faces([tuple(q+j for j in p.vertices)for p in me.polygons],m)
        o.to_mesh_clear();bpy.data.objects.remove(o);bpy.data.curves.remove(f)
    def clous(self,xs,zs,d,r=.009,m='Fer'):
        for x in xs:
            for z in zs:self.disc(x,z,d-.005,d+.005,r,m,8)
    def ferme(self,b=.002):
        o=self.fin()
        if not o:return
        if b:
            m=o.modifiers.new('Arêtes usées','BEVEL');m.width=b;m.segments=2;m.limit_method='ANGLE';m.angle_limit=.68;m.use_clamp_overlap=False;m.harden_normals=True
        return o
