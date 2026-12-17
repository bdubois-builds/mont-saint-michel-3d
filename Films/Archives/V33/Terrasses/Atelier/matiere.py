"""Petites surfaces minérales et végétales, couleurs linéaires, distances en mètres."""
from site33 import *
import random,collections
rng=random.Random(33017)
u=rng.uniform
pick=rng.choice
def az(a):return X*cos(a)+Y*sin(a)
def direction(q):
    d=q.normalized()
    t=d.orthogonal().normalized()
    return t,d.cross(t)
def tour(q,n):
    a,b=direction(q)
    return [a*cos(tau*k/n)+b*sin(tau*k/n)for k in range(n)]

racine=None
materiaux={}
journal=[]
inventaire=collections.Counter()
def init():
    global racine
    racine=bpy.data.collections.new('V33 • Terrasses, murs et arrière-cours')
    bpy.context.scene.collection.children.link(racine)
    return racine

# Facteurs de la diffusion, de la transmission foliaire et de la rugosité.
palette={
'Aubier':(.075,.044,.027),'Rameau':(.074,.068,.021),'Liège':(.117,.072,.036),
'Feu de vigne':(.224,.043,.038),'Pourpre':(.093,.013,.024),'Bronze':(.19,.051,.041),
'Reflet':(.116,.201,.065),'Lierre':(.022,.064,.024),'Lierre frais':(.048,.117,.03),'Ronce':(.038,.097,.014),
'Ombre':(.013,.045,.011),'Clair':(.117,.232,.025),'Fougère':(.072,.173,.02),'Jeune':(.19,.277,.044),
'Sauge':(.127,.215,.105),'Buis':(.054,.108,.019),'Ajonc':(.23,.217,.063),'Paille':(.277,.191,.063),
'Feuille morte':(.23,.101,.025),'Cuivré':(.28,.147,.037),'If':(.013,.061,.036),
'Crème':(.81,.717,.556),'Lin':(.53,.607,.694),'Fleur':(.696,.59,.559),'Rose':(.544,.13,.202),
'Grenat':(.386,.013,.028),'Framboise':(.528,.032,.081),'Lavande':(.269,.23,.425),'Bleu':(.086,.168,.362),
'Lilas':(.285,.169,.33),'Nacre':(.589,.594,.388),'Coeur':(.723,.336,.024),
'Terre':(.081,.051,.025),'Roche':(.137,.115,.095),'Mousse':(.059,.088,.012),'Mousse sèche':(.12,.127,.021),
'Chaux':(.55,.503,.437),'Granit brun':(.238,.18,.138),'Granit blond':(.354,.291,.229),'Sombre':(.136,.126,.114),'Brun':(.235,.161,.094),'Gris':(.213,.202,.18),
'Lichen':(.448,.467,.348),'Lichen vert':(.211,.268,.121),'Oxydes':(.327,.192,.058),'Gris doux':(.289,.24,.195),
'Étain':(.184,.223,.255),'Zinc':(.622,.669,.652),'Plomb':(.089,.127,.142),'Fonte':(.036,.036,.029),'Clou':(.129,.097,.058)
}
def mat(n):
    if n in materiaux:return materiaux[n]
    m=materiaux[n]=bpy.data.materials.new('V33 · '+n);m.use_nodes=True
    c=palette[n];m.diffuse_color=(*c,1)
    arbre=m.node_tree
    metal=n in ['Zinc','Étain','Plomb','Clou','Fonte']
    feuille=3<=list(palette).index(n)<=list(palette).index('Coeur')
    def node(t,x,y,label=''):
        a=arbre.nodes.new('ShaderNode'+t);a.location=x,y;a.label=label;return a
    def lien(a,b):arbre.links.new(a,b)
    bs=arbre.nodes.get('Principled BSDF');bs.location=(0,80)
    out=arbre.nodes.get('Material Output');out.location=(595,85)
    bs.inputs['Roughness'].default_value=.44 if metal else .49 if feuille else .84
    bs.inputs['Specular IOR Level'].default_value=.27
    if metal:bs.inputs['Metallic'].default_value=.52
    coords=node('NewGeometry',-1260,260)
    def bruit(k,y):
        a=node('TexNoise',-1045,y,'Grain en coordonnées du site')
        a.inputs['Scale'].default_value=k;a.inputs['Detail'].default_value=3.4
        a.inputs['Roughness'].default_value=.69
        lien(coords.outputs['Position'],a.inputs['Vector']);return a.outputs[0]
    def couleur(src,y,f,g):
        r=node('ValToRGB',-815,y)
        for e,k,t in zip(r.color_ramp.elements,[f,g],[.285,.697]):
            e.color=(*[min(1.,k*a)for a in c],1);e.position=t
        lien(src,r.inputs[0]);return r.outputs[0]
    pat=couleur(bruit(5.4 if feuille else 3.2,300),310,.43 if feuille else .54,1.64 if feuille else 1.38)
    grain=bruit(112 if feuille else 93,-160)
    mix=node('MixRGB',-353,135)
    mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.45 if feuille else .74
    lien(pat,mix.inputs[1])
    ramp=node('MapRange',-798,-148)
    for i,k in enumerate((.27,.705,.45,1.63),1):ramp.inputs[i].default_value=k
    lien(grain,ramp.inputs[0]);lien(ramp.outputs[0],mix.inputs[2])
    lien(mix.outputs[0],bs.inputs['Base Color'])
    if n in ('Gris','Gris chaud','Granit brun','Gris doux','Grège','Bleuté','Roche','Mortier','Sombre'):
        # Ocres diffuses, plages de lichen gris et fluctuations de rugosité à l'échelle de la pierre.
        taille=bruit(13.5,-555);tache=bruit(1.72,-915)
        def ponderer(src,a,b,x,y):
            t=node('MapRange',x,y)
            for i,k in enumerate((a,b,0,1),1):t.inputs[i].default_value=k
            lien(src,t.inputs[0]);return t.outputs[0]
        t=node('MixRGB',-785,-500)
        t.inputs[0].default_value=.36;lien(taille,t.inputs[1]);lien(grain,t.inputs[2])
        ox=node('MixRGB',-52,-792,'Oxydes')
        lien(ponderer(tache,.542,.74,-715,-835),ox.inputs[0])
        lien(mix.outputs[0],ox.inputs[1]);ox.inputs[2].default_value=(.312,.218,.137,1)
        facteur=node('MixRGB',-493,-620);facteur.inputs[0].default_value=.31
        lien(t.outputs[0],facteur.inputs[1]);lien(tache,facteur.inputs[2])
        li=node('MixRGB',156,-524,'Lichen clair')
        lien(ponderer(facteur.outputs[0],.577,.626,-249,-561),li.inputs[0])
        lien(ox.outputs[0],li.inputs[1]);li.inputs[2].default_value=(.505,.51,.405,1)
        lien(li.outputs[0],bs.inputs['Base Color'])
        lien(ponderer(taille,.141,.646,-290,-1045),bs.inputs['Roughness'])
        grain=t.outputs[0]
    if not feuille:
        b=node('Bump',-282,-228)
        b.inputs['Strength'].default_value=.64;b.inputs['Distance'].default_value=.0009 if metal else .0125
        lien(grain,b.inputs['Height']);lien(b.outputs[0],bs.inputs['Normal'])
    else:
        tr=node('BsdfTranslucent',14,293,'Transmission du limbe')
        lien(mix.outputs[0],tr.inputs[0])
        me=node('MixShader',350,76)
        me.inputs[0].default_value=.23 if n!='Lierre' else .16
        lien(bs.outputs[0],me.inputs[1]);lien(tr.outputs[0],me.inputs[2]);lien(me.outputs[0],out.inputs[0])
    return m

class Lot:
    def __init__(self,titre):
        self.nom='V33 • '+titre
        self.v=[];self.f=[];self.id=[];self.pal={}
    def ajout(self,pts,faces,teinte):
        i=len(self.v);self.v.extend(tuple(p)for p in pts)
        self.f.extend(tuple(i+j for j in k)for k in faces)
        self.id.extend([self.pal.setdefault(teinte,len(self.pal))]*len(faces))
    def tube(self,rangs,c,fin=True):
        m=len(rangs[0]);l=m*(len(rangs)-1)
        faces=[(i+k,i+(k+1)%m,i+m+(k+1)%m,i+m+k)for i in range(0,l,m) for k in range(m)]
        if fin:faces.extend([tuple(reversed(range(m))),tuple(range(l,l+m))])
        self.ajout([p for r in rangs for p in r],faces,c)
    def axe(self,p,q,r,c,n=6,t=None):
        if (p-q).length<.00005:return
        w=tour(q-p,n)
        self.tube([[a+v*h for v in w]for a,h in ((p,r),(q,t if t!=None else r))],c)
    def bloc(self,p,q,l,h,c):
        a=(q-p).normalized();d=Z.cross(a).normalized()
        if d.length<.01:d=X.copy()
        f=a.cross(d)*(.5*h);d*=.5*l
        self.tube([[v-d-f,v+d-f,v+d+f,v-d+f]for v in (p,q)],c)
    def boule(self,p,x,y,z,c,n=7,brut=0):
        self.tube([[p+V((x*a.x*r,y*a.y*r,h*z))*u(1-brut,1+brut)for a in [az(i*tau/n)for i in range(n)]]for h,r in [(-.92,.38),(-.35,.92),(.35,.94),(.93,.38)]],c)
    def fin(self,lisse=False):
        if not self.f:raise ValueError(self.nom)
        me=bpy.data.meshes.new(self.nom);me.from_pydata(self.v,[],self.f)
        for c in self.pal:me.materials.append(mat(c))
        me.polygons.foreach_set('material_index',np.array(self.id,'i'))
        if lisse:me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
        me.update()
        if me.validate():raise ValueError(self.nom)
        o=bpy.data.objects.new(self.nom,me);racine.objects.link(o)
        journal.append([o.name,len(me.vertices),len(me.polygons)])
        self.v=[];self.f=[];self.id=[]
        return o
