"""Degré du réfectoire. Les trois volées sont celles du master, dans le repère des Hôtes."""
from tailleur import *
from matieres import fabriquer
from math import acos

def portail(t):
    # Gorge continue, tailloirs et retombées du côté du palier haut.
    # Profil à deux centres de la porte existante, à la naissance de l'arc.
    c=19.11;w=1.797;H=1.19;z=10.96
    R=.25*w+H*H/w
    a=acos(1-w/(2*R))
    for k in (-1,1):
        def uv(h,u,d):
            return (c+k*(w*.5-R+(R+u)*cos(h)),-3.294-d,z+(R+u)*sin(h))
        prof=[(-.011,.001),(-.011,.055),(.012,.078),(.04,.078),(.048,.057),(.062,.051),
              (.091,.051),(.105,.058),(.118,.094),(.135,.099),(.153,.091),(.16,.056),(.211,.054),(.222,.034),(.222,.001)]
        for j in range(8):
            t.prisme([[uv(b*acos((R-w*.5)/(R+d))/a,d,e) for d,e in prof] for b in progression(a*j/8+.0018,a*(j+1)/8-.0018,5)],'arc')
        for j in range(6):
            t.prisme([[(c+k*(w*.5+d),-3.294-e,y) for d,e in prof]
                      for y in (9.003+j*.31,9.307+j*.31)],'granit')
        for u,U,l,d in [(9,9.11,.271,.134),(9.113,9.177,.24,.101),(10.861,10.925,.269,.12),(10.927,10.958,.255,.099)]:
            t.bloc(*sorted((c+k*(w*.5-.024),c+k*(w*.5+l))),-3.294-d,-3.29,u,U,'arc')
    # Sous-face à la jonction des deux murs.
    t.bloc(18.05,20.18,-3.341,-3.111,12.223,12.839,'granit')
    for k in range(4):
        x=c-.89+.445*k
        t.bloc(x+.003,x+.442,-3.32,-1.872,8.938,9.009,'pave')

def retour(p,f):
    # Appuis des deux baies, joints de lit, crapaudines en fer.
    for y in (-4.644,-7.036):
        for j in (-1,1):
            p.prisme([[(x,y+j*b,z) for x,z in [(31.679,6.302),(31.71,6.274),
                (31.866,6.274),(31.894,6.429),(31.728,6.431),(31.679,6.404)]]
                for b in (.003,.476)],'arc')
            for z in (6.79,7.87,8.944,10.02):
                f.barre((31.877,y+j*.346,z),(32.186,y+j*.346,z),.012,'fer')
                f.barre((31.911,y+j*.346,z),(31.919,y+j*.346,z),.024,'clou')
    # Rampants continus à joints ouverts, piédroits d'extrémité.
    for a,b,h0,h1,nb,voiles in [
            (23.63,29.83,9.,5.55,20,[(-3.294,1),(-6.01,-1)]),
            (24.25,29.83,2.44,5.55,18,[(-6.36,1),(-8.45,-1)])]:
        pente=(h1-h0)/(b-a)
        def z(x):return h0+(x-a)*pente+.085
        for y,k in voiles:
            mp=mury(y,k)
            for j in range(nb//2):
                x=a+(b-a)*2*j/nb
                p.prisme([[mp(t,z(t)+l,u) for l,u in
                          [(-.182,.016),(-.182,-.056),(.111,-.056),(.14,-.039),(.14,.013)]]
                          for t in (x+.003,x+.617)],'base')
            # Trois veilleuses côté main courante. Les cabochons restent derrière la lisse.
            if k>0:continue
            for j in (2,nb//2,nb-3):
                x=a+(j+.5)*(b-a)/nb;u=z(x)+.365
                p.bloc(x-.123,x+.123,y+.011,y+.046,u-.086,u+.086,'granit')
                f.bloc(x-.096,x+.096,y+.041,y+.064,u-.06,u+.061,'fer')
                f.bloc(x-.068,x+.068,y+.062,y+.066,u-.035,u+.019,'balise')
                f.bloc(x-.089,x+.089,y+.054,y+.097,u+.018,u+.04,'clou')
                for s in [-1,1]:
                    f.barre((x-.069,y+.07,u-.009+s*.011),(x+.069,y+.07,u-.009+s*.011),.004,'fer',8)
                    f.barre((x+s*.083,y+.062,u),(x+s*.083,y+.067,u),.0065,'clou',8)

    for a,b,y,h,H in [(23.72,29.71,-5.909,9.912,6.652),(24.38,29.75,-8.354,3.54,6.481)]:
        for i in range(5):
            u=.105+i*.198;x=a+(b-a)*u;z=h+(H-h)*u-.096
            f.tore((x,y-.072,z),(1,0,0),(0,0,1),.035,.035,.006,'clou',18,6)
            for k in (-1,1):
                f.barre((x+k*.024,y-.083,z),(x+k*.024,y-.071,z),.006,'fer',8)

def verre(objet):
    # Conserver le dessin de plomb et la transparence sélective de la grisaille V21.
    o=objet.copy();o.name='RF • '+objet.name
    for slot in o.material_slots:
        if not slot.material or 'Réfectoire • grisaille' not in slot.material.name:continue
        m=slot.material.copy();m.name='RF • '+m.name.split('.00')[0]
        slot.link='OBJECT';slot.material=m
        arbre=m.node_tree
        b=next(n for n in arbre.nodes if n.label=='Reflet de la baie')
        b.inputs['IOR'].default_value=1.504
        b.inputs['Roughness'].default_value=.168
        b.inputs['Transmission Weight'].default_value=.315
        em=next(n for n in arbre.nodes if n.label=='Grisaille diffusante')
        em.inputs['Strength'].default_value=2.05 if 'sud' in m.name else 1.57
        print('Grisaille',m.name,em.inputs['Strength'].default_value,b.inputs['Transmission Weight'].is_linked)
    return o

def ajouter(s,v,rep,remplacer):
    rac=bpy.data.collections.new('RF • Escalier à deux retours')
    mats=fabriquer()
    t,p,f=[Pierres(n) for n in ('Tableau et seuil du portail','Appuis et rampants de granit','Garnitures des rampes et veilleuses')]
    portail(t);retour(p,f)
    for obj,bev in [(t,.0024),(p,.0032),(f,.0012)]:
        o=obj.finir(rac,mats,rep,bev)
        print(o.name,obj.nb,len(o.data.polygons))
    sub={o:verre(o) for o in v.objects if o.type=='MESH' and
         any(slot.material and slot.material.name.startswith('Réfectoire • grisaille') for slot in o.material_slots)}
    assert len(sub)>=3
    for sc in (v,s):
        for c in list(sc.collection.children):
            r=remplacer(c,sub)
            if r!=c:sc.collection.children.unlink(c);sc.collection.children.link(r)
        sc.collection.children.link(rac)
        sc['RF • Degré des Hôtes']='20 + 18 + 14 hauteurs. Repère HT. Appareil des plinthes, portail et luminaires interprétés.'
        assert all(o in list(sc.objects) for o in sub.values()) and not any(o in list(sc.objects) for o in sub)

    # Réintroduire les objets du cloître visibles dans l'axe. Les scènes
    # historiques et la scène générale disposent déjà de leurs collections.
    arcades=bpy.data.collections.new('RF • Vue vers le préau')
    v.collection.children.link(arcades)
    for c in s.collection.children_recursive:
        if c.name.startswith(('Galerie • du réfectoire','Galerie • de la baie','Galeries • granit du dallage',
                              'Galeries • voûtes lambrissées','Préau • allée et herbe rase')):
            for o in c.objects:
                if o.type=='MESH' and o.name not in arcades.objects and o.name not in v.objects:
                    arcades.objects.link(o)
    print('Préau',len(arcades.objects),'objets du cloître')
    assert len(arcades.objects)>30
