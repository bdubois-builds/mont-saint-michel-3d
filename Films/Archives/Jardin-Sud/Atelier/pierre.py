"""Couches de sol, texture de granite et maçonnerie de la terrasse sud."""
from calage import *
from math import ceil,atan2,exp
import random
def matiere(nom,bas,haut,f,g,rough=.84,relief=.006,contraste=.46):
    m=bpy.data.materials.new('Sud • '+nom)
    m.use_nodes=True
    m.diffuse_color=(*haut,1)
    n=m.node_tree.nodes;link=m.node_tree.links.new
    bs=n.get('Principled BSDF');bs.location=(575,85)
    n.get('Material Output').location=(900,85)
    bs.inputs['Roughness'].default_value=rough
    bs.inputs['IOR'].default_value=1.48
    def node(t,label,x,y):
        a=n.new('ShaderNode'+t);a.label=label;a.location=(x,y)
        return a
    pos=node('NewGeometry','Échelle du monde',-1140,0).outputs['Position']
    def bruit(freq,y,detail):
        b=node('TexNoise','Échelle %.3f m'%(1/freq),-900,y)
        b.inputs['Scale'].default_value=freq
        b.inputs['Detail'].default_value=detail;b.inputs['Roughness'].default_value=.63
        link(pos,b.inputs['Vector'])
        return b.outputs['Fac']
    def couleur(t,a,b,x,y,l,h):
        k=node('ValToRGB','Nuances',x,y)
        for e,col,location in zip(k.color_ramp.elements,(a,b),(l,h)):
            e.color=(*col,1);e.position=location
        link(t,k.inputs[0]);return k.outputs[0]
    sous=bruit(f,530,5.0);grain=bruit(g,191,3.5);pores=bruit(g*4.4,-162,2.3)
    base=couleur(sous,bas,haut,-600,512,.29,.703)
    ombre=couleur(grain,(.095,.088,.072),(1,1,1),-600,220,.247,.59)
    sable=couleur(pores,(.085,.073,.065),(1,1,1),-602,-101,.28,.57)
    def mul(a,b,k,x,y):
        t=node('MixRGB','Pigment',x,y)
        t.blend_type='MULTIPLY';t.inputs[0].default_value=k
        link(a,t.inputs[1]);link(b,t.inputs[2]);return t.outputs[0]
    t=mul(base,ombre,contraste,-250,490)
    t=mul(t,sable,contraste*.85,23,330)
    if nom=='Pré tondu':
        # Îlots desséchés. Les plages et les brins partagent l'éclairage du monde.
        large=bruit(.84,-560,5.8);fin=bruit(7.8,-925,3.8)
        pat=node('MixRGB','Reprises',-592,-586)
        pat.inputs[0].default_value=.42
        link(large,pat.inputs[1]);link(fin,pat.inputs[2])
        masque=couleur(pat.outputs[0],(0,0,0),(.81,.81,.81),-316,-610,.53,.643)
        foin=couleur(grain,(.068,.049,.018),(.34,.245,.093),-308,805,.32,.661)
        sec=node('MixRGB','Paille et mousse',272,466)
        for j,p in enumerate((masque,t,foin)):link(p,sec.inputs[j])
        t=sec.outputs[0]
    if nom.startswith('Granite'):
        # Lichen incrusté à la pierre, sans teinte auto-émissive.
        noise=bruit(18.,-545,4.4)
        k=couleur(noise,(0,0,0),(.86,.86,.86),-578,-556,.603,.672)
        clair=couleur(pores,(.131,.128,.047),(.57,.54,.425),-318,811,.27,.63)
        pat=node('MixRGB','Lichen et efflorescences',263,411)
        for j,p in enumerate((k,t,clair)):link(p,pat.inputs[j])
        t=pat.outputs[0]
    link(t,bs.inputs['Base Color'])
    for i,(tex,d) in enumerate([(grain,relief),(pores,.36*relief)]):
        b=node('Bump','Microrelief',-150+246*i,-85)
        b.inputs['Distance'].default_value=d;b.inputs['Strength'].default_value=.57
        link(tex,b.inputs['Height'])
        if i:link(previous,b.inputs['Normal'])
        previous=b.outputs['Normal']
    link(previous,bs.inputs['Normal'])
    return m
def palette():
    mats={}
    for i,(r,g,b) in enumerate([(.33,.285,.222),(.272,.24,.211),(.365,.324,.267),(.40,.371,.317),(.305,.297,.27),(.29,.235,.186)]):
        mats[i]=matiere('Granite %02d'%(i+1),(r*.32,g*.35,b*.37),(r,g,b),5,87,.85,.008,.65)
    mats['joint']=matiere('Joint de chaux',(.104,.094,.076),(.231,.212,.177),6,87,.91,.005)
    mats['banc']=matiere('Granit des assises',(.158,.138,.112),(.395,.367,.316),7,77,.72,.004,.48)
    mats['stabilise']=matiere('Sable et gravier',(.226,.177,.124),(.442,.377,.29),2.3,46,.93,.014,.68)
    mats['usure']=matiere('Terre tassée',(.112,.075,.039),(.321,.237,.132),4.3,81,.97,.012,.53)
    mats['herbe']=matiere('Pré tondu',(.024,.058,.008),(.125,.194,.030),.98,33,.92,.018,.73)
    return mats
class Lot:
    def __init__(self):
        self.v=[];self.f=[];self.keys=[]
    def face(self,ids,key):
        self.f.append(tuple(ids));self.keys.append(key)
    def quad(self,points,key):
        i=len(self.v)
        self.v.extend(points)
        self.face(range(i,len(self.v)),key)
    def poser(self,col,nom,mats,smooth=False):
        me=bpy.data.meshes.new(nom)
        me.from_pydata([monde(*v) for v in self.v],[],self.f)
        assert not me.validate(),nom
        slots={key:i for i,key in enumerate(dict.fromkeys(self.keys))}
        for key in slots:me.materials.append(mats[key])
        me.polygons.foreach_set('material_index',np.array([slots[t]for t in self.keys],'i'))
        if smooth:me.polygons.foreach_set('use_smooth',np.ones(len(self.f),dtype=bool))
        me.update()
        o=bpy.data.objects.new('Sud • '+nom,me)
        col.objects.link(o)
        return o
    def bloc(self,A,B,l,h,key,chanfrein=.012):
        # Quatre anneaux octogonaux, arêtes biseautées en volume.
        x,y,z=A
        dx,dy,dz=B[0]-x,B[1]-y,B[2]-z
        L=sqrt(dx*dx+dy*dy);a=dx/L;b=dy/L
        k=min(chanfrein,L*.12,l*.16,h*.21)
        for j,(du,dv) in enumerate([(k,0),(0,k),(0,h-k),(k,h)]):
            e=l/2-du;c=k*.84 if du==0 else k*.34
            start=len(self.v)
            for t,r in ((du+c,-e),(L-du-c,-e),(L-du,-e+c),(L-du,e-c),
                        (L-du-c,e),(du+c,e),(du,e-c),(du,-e+c)):
                self.v.append((x+a*t-b*r,y+b*t+a*r,z+t/L*dz+dv))
            if j==0:self.face(range(start+7,start-1,-1),key)
            else:
                for i in range(8):
                    k1=start+i;k2=start+(i+1)%8
                    self.face([k1-8,k2-8,k2,k1],key)
        self.face(range(start,start+8),key)
def niveau(u,v):
    return sol(u,v)+.0031*sin(3*u+1.9*v)+.0028*sin(2.88*v-u)
def haut(u):
    return float(np.interp(u,[-5.78,-4.34,2,7.15,13,20.5,23.2,24.5],[36.38,36.303,36.324,36.349,36.316,36.345,36.26,36.062]))
def mur(col,mats,rng):
    base=Lot();pierres=Lot();dalles=Lot();n=0
    # Aux deux changements de direction, les pierres de couronnement se rejoignent sur le noyau.
    for x,y in [(-5.85,-4.34),(-4.34,7.15),(7.15,24.52)]:
        def pt(t,h):
            return (t,rive(t),haut(t)-h)
        c=[x]+[a for a in (2,13,20.5,23.2) if x<a<y]+[y]
        for a,b in zip(c,c[1:]):base.bloc(pt(a,2.18),pt(b,2.18),.722,2.090,'joint',.002)
        for rang in range(10):
            k=round((y-x)/rng.uniform(.364,.548))
            coupes=np.array([rng.uniform(.59,1.39)for j in range(k)])
            coupes=np.r_[x,x+(y-x)*np.cumsum(coupes)/sum(coupes)]
            z0=.14+rang*.201
            for u,v in zip(coupes,coupes[1:]):
                larg=rng.uniform(.746,.79)
                h=rng.uniform(.182,.198)
                pierres.bloc(pt(u+.006,z0+h),pt(v-.006,z0+h),larg,h,rng.randrange(6),rng.uniform(.009,.021))
                n+=1
        k=round((y-x)/.744)
        c=np.linspace(x,y,k+1);c[1:-1]+=[rng.uniform(-.114,.114)for _ in range(k-1)]
        for u,v in zip(c,c[1:]):
            dalles.bloc(pt(u,.138),pt(v,.138),rng.uniform(.822,.85),.138,rng.choice([1,2,3,4,4]),.015)
    base.poser(col,'Soubassement et joints',mats)
    e=random.Random(8437)
    pierres.v=[(x+e.uniform(-.003,.003),y+e.uniform(-.004,.004),z+e.uniform(-.0035,.0035)) for x,y,z in pierres.v]
    pierres.poser(col,'Appareil du mur de soutènement',mats)
    dalles.poser(col,'Dalles du couronnement',mats)
    return n
def assises(col,mats):
    stats=[]
    for j,(u,v) in enumerate(BANCS):
        e=Lot()
        z=niveau(u,v)
        # Les pieds descendent dans l'assise pour reprendre le dévers du sol.
        for a in [u-.522,u+.522]:
            e.bloc((a-.113,v,z-.047),(a+.113,v,z-.047),.38,.382,1,.013)
            e.bloc((a-.14,v,z-.024),(a+.14,v,z-.024),.425,.073,4,.008)
        e.bloc((u-.813,v,z+.327),(u+.813,v,z+.327),.482,.128,'banc',.013)
        e.poser(col,'Banc %d • dalle et deux sommiers'%(j+1),mats)
        stats.append([round(t,3)for t in monde(u,v,z+.455)])
    return stats
def sols(col,mats,rng):
    nappe=Lot()
    # Pas régulier en longueur. Les bandes partagent leurs rives, y compris autour des bancs.
    n=480
    ruban=['stabilise']*17+['usure']*2+['herbe']*100+['usure']*2+['stabilise']*16
    for i,u in enumerate(np.linspace(-8.7,27.2,n+1)):
        va=rive(u)+.015
        vb=max(va+.10,chemin(u))
        vc=bord(u)-.13+.045*cos(3.1*u)+.058*sin(1.86*u)
        from raccords import RAMPE
        limite=np.interp(u,*np.array(RAMPE)[:,:2].T)
        vd=vc+2.55+min(1,max(0,18.-u))*max(0,limite-vc-2.5)
        k=rng.uniform(.025,.088)
        if u>24.5:va+=1.85*min(1,(u-24.5)/1.2);vb=max(va+.115,vb)
        lignes=np.r_[np.linspace(va,vb,18),vb+.4*k,vb+k,
           np.linspace(vb+k,vc,101)[1:],vc+k*.6,vc+k,np.linspace(vc+k,vd,17)[1:]]
        for j,v in enumerate(lignes):
            z=niveau(u,v)
            if 19<=j<=119:z+=.014+.004*sin(4.7221*u+v*3.14)
            # Raccord avec les allées latérales et les dalles du palier haut.
            z+=.090*min(1,max(0,(v-vc)/.47))
            z-=.19*min(1,max(0,(v-vd+.79)/.79))*min(1,max(0,u-17.))
            z-=.31*max(0,min(1,(-7.6-u)/1.1,(v+2)*2))
            z-=.26*max(0,min(1,(u-26.25)/.95))
            nappe.v.append((u,v,z))
            if j and i:
                a=len(nappe.v)-1;b=a-len(lignes)
                nappe.face((b-1,a-1,a,b),ruban[j-1])
    plante=nappe.poser(col,'Pré, quatre dégagements et deux allées',mats,True)
    return round(sum(p.area for p in plante.data.polygons if p.material_index==2),1)
