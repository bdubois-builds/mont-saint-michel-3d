"""Adapter uniquement trois maillages de la copie du Mont.

Bisections sur parements ciblés. L'UV porté par une face existante est
interpolé aux points de coupe. Les embrasures et la nouvelle menuiserie
sont dans la collection Aumônerie. Les autres étages restent en place.
"""
import bpy,bmesh
from mathutils import Vector
from reperes import REP,R,L,FENETRES,ENTREE
TITRE='00 • Le Mont • master'
MURS=['Terrasse ouest et soubassements','Merveille • réfectoire et salle des Hôtes','Merveille • logis et contreforts à l’est']

def dupliquer():
    sc=bpy.data.scenes[TITRE]
    ancienne=sc.collection.children['Abbaye']
    copie=ancienne.copy()
    for scene in bpy.data.scenes:
        if ancienne in list(scene.collection.children):
            scene.collection.children.unlink(ancienne)
            scene.collection.children.link(copie)
    for nom in MURS:
        base=copie.objects[nom]
        nouveau=base.copy();nouveau.data=base.data.copy()
        copie.objects.unlink(base);copie.objects.link(nouveau)
        nouveau.name=nom

def retirer_plaques(bm,est):
    vus=set();sortie=[]
    for v in bm.verts:
        if v in vus:continue
        stack=[v];groupe=set(stack);vus.add(v)
        while stack:
            z=stack.pop()
            for e in z.link_edges:
                a=e.other_vert(z)
                if a not in vus:groupe.add(a);stack.append(a);vus.add(a)
        if len(groupe)>36:continue
        if min(u.co.z for u in groupe)<2.02 or max(u.co.z for u in groupe)>6.88:continue
        if est:
            ok=all(2.8<u.co.x-L<3.37 and -3.2<u.co.y<4.046 for u in groupe)
        else:
            ok=all(2.062<u.co.y-R<2.55 for u in groupe)
        if ok:sortie.extend(groupe)
    assert len(sortie)>100
    bmesh.ops.delete(bm,geom=sortie,context='VERTS')
    return len(sortie)

def decouper(bm,zone,limites):
    # Sélection par faces, dans un sous-ensemble planaire de la peau.
    def retenues():
        return [f for f in bm.faces if zone(f)]
    for k,a,b in limites:
        for v in [a,b]:
            faces=[f for f in retenues() if min(o.co[k] for o in f.verts)<v-.00001 and max(o.co[k] for o in f.verts)>v+.00001]
            if not faces:continue
            n=Vector((0.,0.,0.));n[k]=1
            geo=list(set(faces+[e for f in faces for e in f.edges]+[p for f in faces for p in f.verts]))
            bmesh.ops.bisect_plane(bm,geom=geo,dist=.000008,plane_co=v*n,plane_no=n)
    out=[]
    for f in retenues():
        c=f.calc_center_median()
        if all(a<=c[k]<=b for k,a,b in limites):out.append(f)
    bmesh.ops.delete(bm,geom=out,context='FACES')
    return len(out)

def soubassement(bm):
    def dessus(f):return all(abs(v.co.z-1.41)<.002 for v in f.verts)
    # Retrait au-dessus du niveau du dallage, entièrement sous la Merveille.
    # L'emprise est légèrement plus large que le nu des murs.
    n=decouper(bm,dessus,[(0,-1.671,L+.064),(1,-R-.053,R+.072)])
    n+=decouper(bm,dessus,[(0,ENTREE-.878,ENTREE+.878),(1,-R-1.105,-R+.002)])
    for face,c,b,d,r in FENETRES:
        est=face=='E'
        n+=decouper(bm,dessus,[(1 if est else 0,min(c-1.252,b-r-.201),max(c+1.252,b+r+.201)),
                              (0 if est else 1,L if est else R,(L if est else R)+d-.352)])
    # Les flancs du soubassement à l'est aboutissent dans les deux tableaux.
    def retour(f):
        return all(L+.49<v.co.x<L+3.04 and -5.079<v.co.y<7.76 and v.co.z<1.414 for v in f.verts)
    n+=decouper(bm,retour,[(2,.396,1.415),(1,-4.18,4.244)])
    print('Soubassement • faces retranchées',n)
    assert n
def percer(bm,est):
    print('Anciennes appliques • sommets retirés',retirer_plaques(bm,est))
    for face,c,b,d,r in FENETRES:
        if (face=='E')!=est:continue
        for exterieur in [False,True]:
            # Le nu du pignon n'est pas tout à fait parallèle à celui des baies.
            axe=0 if est else 1
            niveau=(L if est else R)+(d if exterieur else .203)
            def peau(f):
                return all(abs(t.co[axe]-niveau)<(.131 if est else .045) for t in f.verts)
            u=b if exterieur else c
            w=r+.026 if exterieur else 1.36
            bas,haut=(1.266,5.769) if exterieur else (.467,6.316)
            n=decouper(bm,peau,[(1-axe,u-w,u+w),(2,bas,haut)])
            print(face,round(c,3),'extérieur' if exterieur else 'intérieur',n)
            assert n
def appliquer(lie):
    if lie:dupliquer()
    s=bpy.data.scenes[TITRE]
    for i,nom in enumerate(MURS):
        o=s.objects[nom];me=o.data
        assert not o.library and not me.library
        t=REP.inverted()@o.matrix_world
        bm=bmesh.new();bm.from_mesh(me);bm.transform(t)
        if i==0:soubassement(bm)
        else:percer(bm,i==2)
        bm.transform(t.inverted())
        bm.normal_update()
        bm.to_mesh(me);bm.free()
        me.update()
        print(nom,len(me.polygons),'faces')
        o['Aumônerie']='Retrait local pour le volume et les baies de la salle basse.'

