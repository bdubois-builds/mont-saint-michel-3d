"""Variante de travail pour la couverture du chevet. Blender 4.5, sans extension."""
from collections import Counter
from math import atan2, cos, sin, hypot
import bpy
from mathutils.geometry import delaunay_2d_cdt

NOMS=('Zinc • Bacs à patine variable','Zinc • Joints debout et agrafures','Zinc • Relevés et solins')
NOM='Étude • Couverture minérale du chevet'
ANGLE=atan2(.102,.994)+.162
C,S=cos(ANGLE),sin(ANGLE)

def niveau(p):
    # Même géométrie de pente que V39, Atelier/couverture.py.
    u,v=p[0]+14,p[1]-26.96
    return 90.579+.0036*(18.6-hypot(max(C*u+S*v-22.04,0),C*v-S*u+29.4))

def matiere():
    m=bpy.data.materials.new('Terrasse • mortier minéral mat | essai')
    m.diffuse_color=(.315,.30,.27,1)
    m.use_nodes=True
    n=m.node_tree.nodes
    link=m.node_tree.links.new
    bs=n.get('Principled BSDF')
    bs.location=(510,90)
    bs.inputs['Metallic'].default_value=0
    bs.inputs['Roughness'].default_value=.83
    bs.inputs['IOR'].default_value=1.46
    n.get('Material Output').location=(840,90)
    def node(nom,t,x,y):
        a=n.new('ShaderNode'+t)
        a.name=a.label=nom
        a.location=x,y
        return a
    pos=node('Coordonnées en mètres','NewGeometry',-1240,0).outputs['Position']
    def bruit(nom,freq,y):
        b=node(nom,'TexNoise',-990,y)
        b.inputs['Scale'].default_value=freq
        b.inputs['Detail'].default_value=4
        b.inputs['Roughness'].default_value=.69
        link(pos,b.inputs['Vector'])
        return b.outputs['Fac']
    def gamme(nom,source,paires,x,y):
        a=node(nom,'ValToRGB',x,y)
        rampe=a.color_ramp
        rampe.elements.remove(rampe.elements[-1])
        for i,(v,rgb) in enumerate(paires):
            e=rampe.elements.new(v) if i else rampe.elements[0]
            e.position=v
            e.color=(*rgb,1)
        link(source,a.inputs[0])
        return a.outputs['Color']
    def mult(nom,a,b,k,x,y):
        t=node(nom,'MixRGB',x,y)
        t.blend_type='MULTIPLY'
        t.inputs[0].default_value=k
        link(a,t.inputs[1])
        link(b,t.inputs[2])
        return t.outputs[0]
    a=bruit('Lavage irrégulier',1.55,650)
    b=bruit('Granulat',16.5,280)
    g=bruit('Grain de surface',82,-150)
    base=gamme('Gris de chaux et de sable',a,[(.25,(.176,.171,.155)),(.51,(.271,.259,.235)),(.74,(.312,.305,.285))],-700,650)
    gres=gamme('Hétérogénéité du mortier',b,[(.28,(.57,.55,.53)),(.58,(1,1,1))],-700,290)
    grain=gamme('Pores',g,[(.22,(.16,.15,.14)),(.47,(1,1,1))],-700,-50)
    fond=mult('Patine minérale',base,gres,.68,-360,560)
    ton=mult('Sable fin',fond,grain,.6,-130,480)
    rive=node('Dépôt en rive','Attribute',-350,90)
    rive.attribute_name='Rive'
    ao=node('Creux au pied des maçonneries','AmbientOcclusion',-360,-430)
    ao.samples=5
    ao.inputs['Distance'].default_value=.30
    empreinte=mult('Pied des maçonneries',ton,rive.outputs['Fac'],1,67,600)
    link(mult('Dépôt local',empreinte,ao.outputs['AO'],.43,250,380),bs.inputs['Base Color'])
    normal=None
    for i,(source,h,k) in enumerate(((b,.004,.37),(g,.0019,.45))):
        bump=node('Relief '+str(i+1),'Bump',-110+i*275,-170)
        bump.inputs['Distance'].default_value=h
        bump.inputs['Strength'].default_value=k
        link(source,bump.inputs['Height'])
        if normal:link(normal,bump.inputs['Normal'])
        normal=bump.outputs['Normal']
    link(normal,bs.inputs['Normal'])
    return m

def surface(bacs):
    # Ressouder la découpe des feuilles, y compris les raccords en T.
    co=[v.co.xy for v in bacs.vertices]
    verts,_,tris,_,_,parents=delaunay_2d_cdt(co,[],[list(p.vertices) for p in bacs.polygons],0,.00005)
    faces=[f for f,i in zip(tris,parents) if i]
    assert max(map(len,parents))==1
    edges=Counter(tuple(sorted((a,b))) for f in faces for a,b in zip(f,f[1:]+f[:1]))
    border=Counter(a for e,k in edges.items() if k==1 for a in e)
    assert set(border.values())=={2} and max(edges.values())==2
    assert len(verts)-len(edges)+len(faces)==1-10
    area=sum(abs((verts[b]-verts[a]).cross(verts[c]-verts[a]))/2 for a,b,c in faces)
    assert abs(area-342.097)<.001
    return [(p.x,p.y,niveau(p)) for p in verts],faces,[1.]*len(verts),area

def raccord(solins):
    # Deux points du profil des anciens solins donnent chaque bissectrice.
    # Le petit congé de mortier est une hypothèse de jonction, sans profil métallique.
    profil=[(-.018,.057,.63),(.002,.056,.63),(.007,.031,.65),(.014,.017,.68),
            (.025,.008,.73),(.045,.003,.83),(.063,.001,.93),(.077,-.002,1.)]
    verts=[];faces=[];teintes=[];index={}
    def coupe(i,j):
        a,b=(solins.vertices[v].co.xy for v in (i,j))
        n=(b-a)/.155
        origine=a+.027*n
        ids=[]
        for w,z,k in profil:
            p=origine+w*n
            v=(p.x,p.y,niveau(p)+z)
            if v not in index:
                index[v]=len(verts)
                verts.append(v)
                teintes.append(k)
            ids.append(index[v])
        return ids
    for i in range(0,len(solins.vertices),36):
        u,v=coupe(i,i+35),coupe(i+1,i+34)
        for j in range(len(profil)-1):
            faces.append((u[j],v[j],v[j+1],u[j+1]))
    return verts,faces,teintes

def basculer(s,actif):
    col=s.collection.children[NOM]
    for n in col['sources']:
        s.objects[n].hide_render,s.objects[n].hide_viewport=(True,True) if actif else (False,False)
    col.hide_render=col.hide_viewport=not actif

def appliquer(s):
    if s.collection.children.get(NOM):
        basculer(s,True)
        return dict(s.collection.children[NOM]['mesures'])
    objets=[s.objects[n] for n in NOMS]
    assert [len(o.data.polygons) for o in objets]==[958,2802,1980]
    assert all(o.matrix_world.is_identity and not o.hide_render and not o.hide_viewport for o in objets)
    v,f,t,aire=surface(objets[0].data)
    w,g,k=raccord(objets[2].data)
    col=bpy.data.collections.new(NOM)
    col['sources']=list(NOMS)
    mat=matiere()
    for titre,V,F,T in [('Couverture continue',v,f,t),('Congés au pied des appuis',w,g,k)]:
        me=bpy.data.meshes.new(titre)
        me.from_pydata(V,[],F)
        assert not me.validate()
        me.update()
        assert min(p.area for p in me.polygons)>0
        if V is v:assert min(p.normal.z for p in me.polygons)>.99
        me.attributes.new('Rive','FLOAT','POINT').data.foreach_set('value',T)
        me.materials.append(mat)
        o=bpy.data.objects.new('Essai • '+titre,me)
        col.objects.link(o)
    result=dict(aire_projetee_m2=round(aire,5),triangles=len(f),appuis=10,
                pente=0.0036,segments_de_rive=len(g)//7)
    from ajours import appliquer as ajourer
    result['ajours']=ajourer(s,col)
    col['mesures']=result
    s.collection.children.link(col)
    basculer(s,True)
    return result
