"""Retirer les anciennes baies en applique puis ouvrir la façade nord et le soubassement du Cellier."""
import bpy,bmesh
from mathutils import Vector
from reperes import *
def retirer_plaques(bm):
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
        if min(u.co.z for u in groupe)<2.38 or max(u.co.z for u in groupe)>6.91:continue
        ok=all(-.086<u.co.y<.32 and -26.1<u.co.x<-1.10 for u in groupe)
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
    def dessus(f):return all(abs(v.co.z-1.41)<.003 for v in f.verts)
    limites=[(O-.045,E+.048,S-.047,N+.022),
        (O-.66,O+.02,PORTAIL-1.18,PORTAIL+1.18),(O-1.361,O+.023,-4.256,-3.053),
        (E-.02,E+.56,AUM-.948,AUM+.948),(E-.02,E+.41,-10.84,-9.72),
        (NICHES-.941,NICHES+.941,N-.02,N+.711)]
    limites.extend((c-1.15,c+1.15,N-.04,N+.165) for c in JOURS)
    for x,X,y,Y in limites:
        n=decouper(bm,dessus,[(0,x,X),(1,y,Y)])
        print('Terrasse',round(x,2),round(y,2),n)
    # Les retours verticaux du massif traversaient le dernier entrecolonnement
    # et le fond du degré. Conserver la maçonnerie sous le sol et à l'extérieur.
    for lo,hi,y,Y in [(-4.25,-4.005,S-.047,N+.022),(-28.53,-28.486,-4.256,-3.053)]:
        def flanc(f):
            return all(lo<v.co.x<hi and v.co.z<1.414 for v in f.verts) and abs(f.normal.z)<.005
        n=decouper(bm,flanc,[(2,-.043,1.424),(1,y,Y)])
        print('Retours latéraux',lo,n)
        assert n
def percer(bm):
    n=retirer_plaques(bm)
    print('Sommets des appliques',n)
    assert n==1380
    for c in JOURS:
        for niveau,w,bas,haut in [(-2.,1.205,1.337,7.173),(0.,.347,2.47,6.644)]:
            def peau(f):return all(abs(v.co.y-niveau)<.025 for v in f.verts)
            n=decouper(bm,peau,[(0,c-w,c+w),(2,bas,haut)])
            print('Baie',round(c,2),niveau,n)
            assert n
def appliquer(s):
    abb=s.collection.children['Abbaye']
    nom='Merveille • salle des Chevaliers'
    o=abb.objects[nom]
    if o.library:
        cp=o.copy();cp.data=o.data.copy()
        abb.objects.unlink(o);abb.objects.link(cp);cp.name=nom
        o=cp
    for ob,fonction in [(s.objects['Terrasse ouest et soubassements'],soubassement),(o,percer)]:
        assert not ob.library and not ob.data.library
        me=ob.data;t=REP.inverted()@ob.matrix_world
        bm=bmesh.new();bm.from_mesh(me);bm.transform(t);bm.normal_update()
        fonction(bm)
        bm.transform(t.inverted());bm.normal_update();bm.to_mesh(me);bm.free();me.update()
        ob['Cellier']='Percements des cinq jours de la Merveille et dégagement du niveau bas.'
