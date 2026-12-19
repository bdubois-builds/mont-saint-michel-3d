"""Parement du fond, acrotère et chéneau du terrasson au pied du chevet."""
import numpy as np
from mathutils import Vector as V
import bpy,random
def reprendre(s,locale):
    bpy.context.view_layer.update()
    ancien=s.objects['Merveille']
    # Ne rendre locales que les collections sur la branche qui reçoit la correction.
    def localiser(racine):
        for branche in list(racine.children):
            if ancien.name not in branche.all_objects:continue
            copie=branche.copy()
            racine.children.unlink(branche)
            racine.children.link(copie)
            if ancien.name in copie.objects:return copie
            return localiser(copie)
        if ancien.name in racine.objects:return racine
        raise KeyError('Merveille')
    mat=ancien.matrix_world.copy()
    c=localiser(s.collection)
    o=ancien.copy();o.data=ancien.data.copy()
    c.objects.unlink(ancien);c.objects.link(o)
    o.name='Merveille'
    bpy.context.view_layer.update()
    dalle=s.objects['Descente • murs, lumière et ferronneries']
    a,b,_,d=[dalle.matrix_world@dalle.data.vertices[i].co for i in dalle.data.polygons[44788].vertices]
    u=(b-a).normalized();v=(d-a).normalized();z=V((0,0,1))
    n=len(o.data.vertices)
    co=np.empty(n*3,dtype='f');o.data.vertices.foreach_get('co',co)
    m=np.array(mat)
    w=co.reshape(-1,3)@m[:3,:3].T+m[:3,3]-np.asarray(a)
    X,Y,Z=(w@np.array([u,v,z]).T).T
    # Les deux éclats du fond se trouvent devant le retour à -2,73 m.
    fond=(X>-2.91)&(X<-1.95)&(Y>-.16)&(Y<5.49)&(Z>-.52)&(Z<2.79)
    angle=(X>-3.71)&(X<2.08)&(Y>4.84)&(Y<6.35)&(Z>-.05)&(Z<4.82)
    # Laisser le mur en contrebas et les contreforts hors emprise.
    rive=(X>-2.1)&(X<14.19)&(Y>-2.54)&(Y<.05)&(Z>-1.21)&(Z<.49)
    rive|=(X>13.72)&(X<14.94)&(Y>-2.58)&(Y<.025)&(Z>-3.2)&(Z<.32)
    ids=np.flatnonzero(fond|angle|rive)
    print('Rive',a,u,v,len(ids),mat.translation,flush=True)
    assert 0<len(ids)<3500,(a,len(ids),w.min(0),w.max(0))
    g=o.vertex_groups.new(name='V58 • Rive basse et fond')
    g.add(ids.tolist(),1.,'REPLACE')
    mod=o.modifiers.new(g.name,'MASK');mod.vertex_group=g.name;mod.invert_vertex_group=True
    # Réemployer les matériaux de la maquette, sans charger de texture externe.
    def materiau(nom):
        return next(m for m in bpy.data.materials if m.name==nom)
    pierres=[materiau('Montée 29 • '+nom)for nom in ['Gris','Gris chaud','Gris clair','Quartz']]
    zinc=materiau('V58 • Métal patiné 01')
    bourrelet=materiau('V58 • Repli des feuilles')
    rng=random.Random(5890)
    pts=[];faces=[];idx=[]
    def bloc(x,X,y,Y,h,H,k,pente=0):
        start=len(pts)
        for dz in (h,H):
            for ex,ey in [(x,y),(X,y),(X,Y),(x,Y)]:
                pts.append(tuple(a+u*ex+v*ey+z*(dz+pente*ey)))
        for r in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
            faces.append(tuple(start+i for i in r));idx.append(k)
    # Chaîner les assises contre le mur existant. Joints laissés sur le mortier d'origine.
    n=0
    for j in range(13):
        h=-.197+j*.202
        p=-.054
        while p<5.34:
            q=min(5.365,p+rng.uniform(.326,.635))
            if q>5.14:q=5.365
            bloc(-2.75,-2.679+rng.uniform(-.014,.016),p+.006,q-.006,h+.006,h+.195,rng.choice([0,1,1,2,2,2,3]))
            p=q;n+=1
    # Chaperon de la paroi et étanchéité du rejet en contrebas.
    for i in range(10):
        bloc(-2.88,-2.63,i*.535+.002,(i+1)*.535-.002,2.426,2.501,rng.choice([0,1,2]))
    for i in range(4):
        bloc(-2.67+i*.67,-2.67+(i+1)*.67,-.015,5.257,.004,.014,4,.009)
        bloc(-2.67+i*.67,-2.653+i*.67,-.02,5.259,.014,.038,5,.009)
    # Hypothèse de restitution de la rive étroite. Le relevé donne le nu du mur et le niveau du fond.
    for i in range(25):
        x=-2.115+i*.65
        bloc(x,x+.65,-2.178,-.016,-.98,-.72,4,.115)
        bloc(x,x+.023,-2.179,-.014,-.72,-.684,5,.115)
    for i in range(33):
        x=-2.12+i*.492
        bloc(x+.003,x+.489,-2.491,-2.163,-1.401,-.79,rng.choice([0,0,1]))
        bloc(x+.002,x+.490,-2.527,-2.114,-.791,-.607+rng.uniform(-.004,.004),rng.choice([0,1,2]))
    bloc(-2.121,14.115,-.04,.012,-.77,-.43,5)
    bloc(-2.121,14.115,-2.181,-2.142,-1.,-.83,5)
    # Fermer le tableau sous le chéneau au nu du mur et reprendre le bandeau, au-dessus des arcs.
    bloc(13.82,14.064,-2.486,-.015,-3.40,-.97,0)
    for j in range(11):
        z0=-.953-j*.211
        p=-2.475
        while p<-.018:
            q=min(-.016,p+rng.uniform(.29,.63))
            if q>-.18:q=-.016
            bloc(14.052,14.095+rng.uniform(-.008,.015),p+.005,q-.005,z0-.201,z0,rng.choice([0,0,1,2]))
            p=q
    for j in range(8):
        z0=-.099-j*.201
        p=.002
        while p<5.24:
            q=min(5.25,p+rng.uniform(.36,.73))
            if q>5.08:q=5.25
            bloc(14.474,14.52+rng.uniform(-.007,.014),p+.005,q-.005,z0-.191,z0,rng.choice([1,1,2,2,2,3]))
            p=q
    for j in range(12):
        bloc(14.463,14.581,j*.44+.003,(j+1)*.44-.003,-.114,.021,rng.choice([1,2,2]))
    for j in range(27):
        bloc(j*.527+.002,(j+1)*.527-.002,-.312,.002,-.125,.032,rng.choice([0,1,2]))
    ma=bpy.data.meshes.new('Terrasson • maçonnerie et métallerie')
    ma.from_pydata(pts,[],faces)
    for m in [*pierres,zinc,bourrelet]:ma.materials.append(m)
    ma.polygons.foreach_set('material_index',idx);ma.update()
    piece=bpy.data.objects.new('Terrasson • mur du fond et chéneau latéral',ma)
    locale.objects.link(piece)
    bev=piece.modifiers.new('Arêtes adoucies','BEVEL');bev.width=.004;bev.segments=2
    return dict(points_masques=len(ids),pierres_du_fond=n)

