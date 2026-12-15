"""Reprise du côté jardin et du parapet entre les deux niveaux du Châtelet.
Les stations du fichier de base sont le nu des axes. L'orientation des chaînes
est celle de la montée, face à rue à droite en suivant le mur.
"""
import random
from math import hypot
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector as V
from taille import Taille,Z
from granite import temperer

MURS='Murets, terrasses et garde-corps'
RIVES='Moellons • '+MURS
RACINE=Path(__file__).resolve().parent.parent
GROUPE='Montée • maçonneries et ferronnerie'
def serie(a,b):
    return list(range(a,b+1,10))

def reserver(obj,face_ids):
    """Réserver seulement les anciennes faces, sans renuméroter les masques antérieurs."""
    me=obj.data
    key='Montée • maçonneries remplacées'
    assert me.attributes.get(key) is None
    selection=np.zeros(len(me.polygons),dtype=bool)
    selection[list(face_ids)]=True
    me.attributes.new(key,'BOOLEAN','FACE').data.foreach_set('value',selection)
    mod=obj.modifiers.new(key,'NODES')
    g=bpy.data.node_groups.new(key,'GeometryNodeTree')
    mod.node_group=g
    for sens in ('INPUT','OUTPUT'):
        g.interface.new_socket(name='Géométrie',in_out=sens,socket_type='NodeSocketGeometry')
    a=g.nodes.new('NodeGroupInput')
    d=g.nodes.new('GeometryNodeDeleteGeometry')
    d.domain='FACE'
    t=g.nodes.new('GeometryNodeInputNamedAttribute')
    t.data_type='BOOLEAN'
    t.inputs['Name'].default_value=key
    b=g.nodes.new('NodeGroupOutput')
    a.location=(-465,100)
    t.location=(-475,-68)
    b.location=(230,100)
    g.links.new(a.outputs[0],d.inputs['Geometry'])
    g.links.new(t.outputs['Attribute'],d.inputs['Selection'])
    g.links.new(d.outputs[0],b.inputs[0])
    return int(selection.sum())

def matieres():
    taille=bpy.data.materials['Village  •  Pierre taillée']
    mats=[]
    for nom,gris,facteur in [('Ragréage',.56,.52),('Gris',.48,.84),('Roux',.29,.80),
            ('Bleuté',.79,.69),('Clair',.57,1.04),('Vieille rive',.50,.86),('Couvertine',.60,1.01)]:
        m=taille.copy()
        m.name='Montée • '+nom
        t=m.node_tree
        n={q.label:q for q in t.nodes if q.label}
        n['Colonies de lichens'].inputs['Scale'].default_value=8.3
        n['Lichen clair'].inputs['From Min'].default_value=.563 if nom=='Vieille rive' else .595
        n['Éclaircies'].inputs[2].default_value=(.53,.54,.48,1)
        n['Ocres'].inputs[2].default_value=(.25,.209,.091,1)
        if nom=='Bleuté':n['Ocres'].inputs[2].default_value=(.11,.147,.106,1)
        mats.append(temperer(m,gris,facteur,.17))
    iron=bpy.data.materials.new('Montée • fer bruni du portillon')
    iron.use_nodes=True
    bs=next(n for n in iron.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    iron.diffuse_color=bs.inputs['Base Color'].default_value=(.027,.029,.026,1.)
    bs.inputs['Roughness'].default_value=.46
    bs.inputs['Metallic'].default_value=.68
    return mats+[iron]

def plan(v):
    return V((v.x,v.y,0.))

def bandes(points):
    dirs=[plan(b-a).normalized() for a,b in zip(points,points[1:])]
    travers=[]
    for i in range(len(points)):
        d=dirs[max(0,i-1)]
        e=dirs[min(i,len(dirs)-1)]
        assert d.dot(e)>-.33
        travers.append((d+e).cross(Z)/(1+d.dot(e)))
    return travers

def pose(k,me):
    f=me.polygons[k]
    assert f.material_index==2 and f.normal.z>.05
    a,b,c,d=(me.vertices[i].co.copy() for i in f.vertices)
    return (a+d)*.5,(b+c)*.5

def chaine(me,ids,hauteurs=None):
    rang=[pose(k,me) for k in ids]
    p=[rang[0][0]]+[(a[1]+b[0])*.5 for a,b in zip(rang,rang[1:])]+[rang[-1][1]]
    if hauteurs is not None:
        assert len(hauteurs)==len(p),(len(hauteurs),len(p))
        for q,h in zip(p,hauteurs):q.z=h
    return p

def appareil(g,pts,travers,half,ep,prof,rng,sens,retour=False):
    """Lits presque horizontaux dépliés sur le linéaire. Les blocs traversent les
    stations de la courbe. Les pierres sous le chaperon sont retaillées en biais."""
    from bisect import bisect_right
    from math import dist
    longueurs=[0.]
    for a,b in zip(pts,pts[1:]):
        longueurs.append(longueurs[-1]+plan(b-a).length)
    def poste(x):
        j=max(0,min(len(pts)-2,bisect_right(longueurs,x)-1))
        return j,(x-longueurs[j])/(longueurs[j+1]-longueurs[j])
    def sol(x):
        j,t=poste(x)
        return (1-t)*pts[j].z+t*pts[j+1].z-ep-.004
    def pierre(x,z,d):
        j,t=poste(x)
        p=pts[j].lerp(pts[j+1],t)+travers[j].lerp(travers[j+1],t)*(sens*(half+d))
        p.z=z
        return p
    def tailler(poly,vers):
        # Etêter chaque coin, en variant le recul du parement.
        centre=tuple(sum(a)/len(a) for a in zip(*poly))
        contour=[]
        for i,p in enumerate(poly):
            for q in (poly[i-1],poly[(i+1)%len(poly)]):
                fraction=min(.27,rng.uniform(.009,.051)/dist(p,q))
                contour.append(tuple(a+(b-a)*fraction for a,b in zip(p,q)))
        face=[]
        for d,r in ((-.044,0),(.013,.008),(rng.uniform(.019,.041),rng.uniform(.034,.066))):
            face.append([vers(x+r*(centre[0]-x),z+r*(centre[1]-z),d) for x,z in contour])
        g.bloc(face,rng.choice((1,1,1,1,2,2,3,4,5,5)))
    bas=min(p.z for p in pts)-prof
    haute=max(p.z for p in pts)-ep
    while bas<haute-.055:
        h=rng.uniform(.148,.239) if haute-bas<prof+1 else rng.uniform(.191,.27)
        x=0
        while x<longueurs[-1]-.015:
            u=x+.005
            x+=rng.uniform(.239,.586) if x else rng.uniform(.156,.44)
            if x>longueurs[-1]-.17:x=longueurs[-1]
            v=x-.005
            a,b=sol(u),sol(v)
            base=bas+.004+rng.uniform(-.002,.002)
            if max(a,b)<base+.063 or min(a,b)<base-prof-.18 or min(a,b)>base+prof+.16:continue
            # Réserver les petites pointes sous la tablette au lit de mortier.
            if min(a,b)<base+.033:
                coupe=u+(v-u)*(base+.033-a)/(b-a)
                if a<b:u,a=coupe,base+.033
                else:v,b=coupe,base+.033
            if v-u<.092:continue
            haut=bas+h-.005+rng.uniform(-.002,.002)
            q=[(u,base),(v,base),(v,min(haut,b))]
            if min(a,b)<haut<max(a,b):
                c=u+(v-u)*(haut-a)/(b-a)
                if u+.047<c<v-.047:q.append((c,haut))
            q.append((u,min(haut,a)))
            tailler(q,pierre)
        bas+=h
    if retour:
        # About vertical de la rive. Le retrait laisse la place au passage.
        for t in (0,-1):
            sommet=pts[t].z-ep
            u=travers[t]
            d=plan(pts[t]-pts[1 if t==0 else -2]).normalized()
            def bout(x,z,b):
                return plan(pts[t])+u*x+d*b+Z*z
            while sommet>pts[t].z-min(3.7,prof):
                bas=sommet-rng.uniform(.158,.243)
                tailler([(-half,bas+.005),(half,bas+.005),(half,sommet-.005),(-half,sommet-.005)],bout)
                sommet=bas

def ouvrage(g,pts,largeur,profondeur,rng,brut=False,relief=True):
    """Mur continu, lits inclinés, blocs posés avec une arête adoucie. Les
    abouts sont sur la bissectrice du coude. Un lit en retrait joint les dalles."""
    travers=bandes(pts)
    ep=.165 if brut else .121
    half=largeur/2
    if relief:
        appareil(g,pts,travers,half,ep,profondeur,rng,1,largeur>.38 or len(pts)==2)
        if largeur>.38 or brut:
            appareil(g,pts,travers,half,ep,min(profondeur,3.45),rng,-1)
    for i,(a,b) in enumerate(zip(pts,pts[1:])):
        L=plan(b-a).length
        e,f=travers[i:i+2]
        def point(t,r,z):
            return a.lerp(b,t)+e.lerp(f,t)*r+Z*z
        # Les joints entre tronçons ne laissent jamais voir le vide.
        g.bloc([[point(t,r,z) for r,z in [(-half,-ep+.026),(half,-ep+.026),
                                         (half,.5-a.lerp(b,t).z),(-half,.5-a.lerp(b,t).z)]] for t in [0.,1.]],0)
        nb=max(1,round(L/(.396 if brut else .74)))
        cuts=[0]+[(j+rng.uniform(-.115,.115))/nb for j in range(1,nb)]+[1]
        for t1,t2 in zip(cuts,cuts[1:]):
            # Chanfrein supérieur et larmier discret, joints de 6 à 11 mm.
            u=half+(.031 if brut else .059)+rng.uniform(-.005,.005)
            j=rng.uniform(.003,.0055)
            haut=rng.uniform(-.006,.006) if brut else rng.uniform(-.0025,.0025)
            w=.022 if brut else .011
            sections=[]
            for t,rr in [(t1+j/L,.006),(t1+(j+.009)/L,0),(t2-(j+.009)/L,0),(t2-j/L,.006)]:
                x=u-rr
                h=haut-rr
                sections.append([point(t,r,z) for r,z in [(-x+w,h),(x-w,h),(x,h-w),
                    (x,-ep+rr+.009),(x-.009,-ep+rr),(-x+.009,-ep+rr),(-x,-ep+rr+.009),(-x,h-w)]])
            g.bloc(sections,rng.choice((1,2,3,4,5)) if brut else rng.choice((5,6,6,5,1)))

def prisme(g,a,b,d,w,h,mat):
    g.bloc([[p+d*u*w/2+Z*v*h/2 for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]] for p in (a,b)],mat)

def vantaux(g,axes):
    """Les vantaux sont présentés ouverts, repliés le long des deux retours."""
    for sens,p in zip([1,-1],axes):
        u=V((.975,.221,0))
        v=u.cross(Z)
        base=plan(p)+Z*35.51
        pilier=base+v*.22
        for h in range(6):
            z=pilier+Z*(h*.222+.11)
            prisme(g,z-u*.171,z+u*.171,v,.46,.22,1+(h%4))
        z=pilier+Z*1.39
        prisme(g,z-u*.199,z+u*.199,v,.50,.125,5)
        t=base-u*(sens*.193)+v*.079
        for haut in (.105,.31,.52,.73,.94,1.13):
            z=t+Z*haut
            prisme(g,z-v*.02,z+v*.401,u,.023,.025,7)
        for x in [0,.205,.387]:
            z=t+v*x+Z*.618
            prisme(g,z-v*.018,z+v*.018,u,.033,1.202,7)
        for haut in (.16,1.04):
            z=t+Z*haut
            prisme(g,z-u*.057,z+u*.057,v,.063,.061,7)

def encastre(g,a,b,largeur):
    u=plan(b-a).normalized()
    v=u.cross(Z)
    c=a.lerp(b,.66)+v*(largeur/2+.05)-Z*.434
    for j in range(9):
        p=c+Z*((j-4)*.017)
        prisme(g,p-u*.213,p+u*.213,v,.023,.015,7)
    for sens in (-1,1):
        p=c+u*sens*.215
        prisme(g,p-u*.016,p+u*.016,v,.034,.184,7)
        p=c+Z*sens*.085
        prisme(g,p-u*.209,p+u*.209,v,.034,.023,7)

def appliquer():
    s=bpy.context.scene
    assert GROUPE not in bpy.data.collections
    grp=bpy.data.collections.new(GROUPE)
    s.collection.children.link(grp)
    grp.color_tag='COLOR_03'
    mo=s.objects[MURS]
    me=mo.data
    obj=s.objects[RIVES]
    assert len(me.polygons)==48798 and len(obj.data.vertices)==430060
    mats=matieres()
    rng=random.Random(141218)
    journal={}
    reserve=set()
    decors=set()
    # Les anciennes pierres saillantes sont des groupes complets de 20 sommets,
    # dix faces latérales et une face frontale chacune.
    petits=obj.data
    xyz=np.empty((len(petits.vertices),3),'f')
    petits.vertices.foreach_get('co',xyz.ravel())
    centre=xyz.reshape(-1,20,3).mean(1)
    lot=np.where((centre[:,0]>44)&(centre[:,0]<110)&(centre[:,1]>11)&(centre[:,1]<71))[0]
    def effacer(ids):
        for k in ids:
            assert k not in reserve
            reserve.add(k)
            a,b=pose(k,me)
            l=plan(b-a).length
            u=plan(b-a)/l
            v=u.cross(Z)
            w=centre[lot]-np.array(a)
            t=w@u
            q=(np.abs(w@v)<.203)&(t>-.035)&(t<l+.035)&(w[:,2]-(b.z-a.z)*t/l<.18)
            decors.update(lot[q].tolist())
    def inscrire(nom,g,pts=()):
        o=g.enregistrer(grp,'Montée • '+nom,mats)
        journal[o.name]=dict(volumes=len(g.debuts),faces=len(g.f),
               axe=[list(q) for q in pts],longueur=sum(plan(b-a).length for a,b in zip(pts,pts[1:])))
    def ligne(nom,ids,p,w,prof,brut=False):
        effacer(ids)
        g=Taille()
        ouvrage(g,p,w,prof,rng,brut)
        inscrire(nom,g,p)

    # Repères t119–120 et échappée du pied de rue. Le soutènement monte
    # jusqu'au dernier lit de moellons, sans tablette claire au-dessus.
    ids=serie(31977,32087)
    p=chaine(me,ids,[24.50,24.48,24.45,24.53,24.61,24.72,24.81,24.92,25.01,25.13,25.27,25.40,25.53])
    ligne('01 • mur de la Grande Rue',ids,p,.285,3.7,True)
    ids=serie(34787,35097)
    p=chaine(me,ids,[25.51,25.50,25.66,25.88,26.08,26.32,26.60,26.94,27.29,
                     27.94,28.59,29.13,29.24,29.35,29.47,29.64,29.98,30.63,31.65,
                     32.03,32.24,32.27,31.64,31.68,31.83,32.02,32.28,32.54,32.82,
                     33.12,33.37,33.64,33.84])
    # Retour vers la parcelle de la maison du curé, au changement de pente.
    # Ressaut maçonné de 63 cm à la place du long glacis inversé.
    p[21].z=32.31
    p[22].z=32.32
    p[23].z=31.69
    ligne('02 • coude et jardin',ids,p[:23],.285,4.5,True)
    r=[V((p[22].x,p[22].y,31.58))]+p[23:]
    ligne('03 • dernier lit des jardins',[],r,.285,3.8,True)
    # Le couronnement est commun aux deux peaux d'un même ouvrage.
    # On conserve le nu de l'escalier principal et celui de la venelle.
    a=chaine(me,serie(35107,35137))
    b=list(reversed(chaine(me,serie(35477,35507))))
    p=[(x+y)*.5 for x,y in zip(a,b)]
    p[0]=V((71.77,64.53,33.84))
    p.append(V((66.555,63.343,36.34)))
    for q,h in zip(p,[33.84,34.47,35.12,35.76,36.22,36.34]):q.z=h
    ligne('04 • perron à deux niveaux',serie(35107,35137)+serie(35477,35507)+serie(34007,34027),p,.712,4.7)
    hinge=p[-1].copy()
    # Petit retour plus haut côté jardin. Conserver le mur transversal,
    # en raccourcissant son sommet pour ne pas traverser la tablette.
    ret=chaine(me,[35467],[36.91,36.16])
    ligne('04 • retour du jardin',[35467],ret,.285,3.6,True)
    # La seconde volée et son changement de pente à proximité de la plaque.
    a=chaine(me,serie(34047,34087))
    b=list(reversed(chaine(me,serie(34107,34147))))
    p=[(x+y)*.5 for x,y in zip(a,b)]
    for q,h in zip(p,[36.64,37.22,37.83,38.15,38.73,39.22]):q.z=h
    ligne('05 • escalier du palier',serie(34037,34147),p,.713,4.5)
    fer=Taille()
    vantaux(fer,[hinge+V((.014,.003,0)),p[0]-V((.014,.003,0))])
    encastre(fer,p[1],p[2],.713)
    inscrire('05 • portillon ouvert et grille à lames',fer)
    # Les trois rives superposées à droite remontaient sur le mur suivant.
    p=[V(pt) for pt in [(63.24,67.53,39.54),(64.43,67.76,38.38),(65.52,67.98,36.94)]]
    ligne('05 • aile du soutènement',serie(34517,34557)+[34717,34727],p,.61,5.5)
    p=[V(pt) for pt in [(66.742,68.232,36.12),(67.91,68.465,35.74),
                       (69.02,68.69,35.21),(70.14,68.90,34.69),(71.28,68.90,34.29)]]
    ligne('05 • rive de la première volée',serie(34567,34647)+serie(34737,34767),p,.606,4.)
    # Le début de la séparation des volées était noyé dans l'escalier.
    # Niveaux déduits du profil IGN et des paliers, parapet de 0,85 à 1,10 m.
    ids=serie(35157,35257)
    p=chaine(me,ids,[40.75,41.27,41.73,42.22,42.71,43.20,43.70,44.18,44.85,45.50,46.19,46.80])
    # Rattraper le petit retour de 26 cm par un décalage progressif sur les deux marches.
    p[-2].x=52.035
    p.insert(-1,V((52.003,47.79,46.624)))
    p[-1].x=51.811
    q=chaine(me,serie(35277,35357),[46.8,47.15,47.64,48.18,48.70,49.22,49.82,50.27,50.62,50.83])
    p+=q[1:]
    # Le dernier palier avait des moignons transversaux sous la voussure.
    # Les dalles de l'escalier continuent en dessous. Reprendre les deux
    # joues dans le prolongement des passages latéraux.
    p+=[V((51.465,35.32,51.225)),V((51.352,34.169,51.66))]
    effacer([40147,40167,40177,40357,40367])
    ligne('06 • retour sur le palier',[40157],[V((48.10,35.28,52.48)),V((48.12,36.45,51.46))],.325,1.55,True)
    ligne('06 • parapet du Châtelet',ids+[35267]+serie(35277,35357),p,.39,5.05)
    # Corps profonds, sous la ligne visible. Le socle rejoint l'altitude de
    # fondation de la construction d'origine, même sur le côté aval du Mont.
    old=[f for k in sorted(reserve) for f in range(k-9,k+1)]
    n=reserver(mo,old)
    for k in decors:
        assert petits.polygons[11*k+10].loop_total==10
        assert min(petits.polygons[k*11].vertices)==20*k
    f=reserver(obj,[11*k+i for k in sorted(decors) for i in range(11)])
    bpy.context.view_layer.update()
    return dict(objets=journal,faces_initiales_masquees=n,faces_saillantes_masquees=f,
        troncons=sorted(reserve),longueur=sum(r['longueur']for r in journal.values()))
