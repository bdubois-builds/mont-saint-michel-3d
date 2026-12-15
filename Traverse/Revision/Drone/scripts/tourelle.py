"""Tourelle de la Merveille. Ajustement des étages aux deux centres du modèle."""
import bpy, numpy as np
from math import cos,sin,tan,pi,sqrt
from mathutils import Vector
from beffroi import Ossature
import random
NOM='Merveille • tourelle polygonale et clocheton'
ATTR='msm_tourelle_haute'

def masque(o):
    m=o.data
    c=np.empty((len(m.polygons),3),'f4')
    m.polygons.foreach_get('center',c.ravel());x,y,z=c.T
    r=np.hypot(x-40.91,y-28.81)
    sel=(z>=74.89)&(((z<82.65)&(r<2.435))|((z>=82.65)&(z<85.88)&(r<1.975))|((z>=85.88)&(r<1.976)))
    assert 600<sel.sum()<8000,int(sel.sum())
    att=m.attributes.new(ATTR,'BOOLEAN','FACE')
    att.data.foreach_set('value',sel)
    m.update()
    g=bpy.data.node_groups.new('Merveille • tourelle haute','GeometryNodeTree')
    for io in ['INPUT','OUTPUT']:
        g.interface.new_socket(name='Géométrie',in_out=io,socket_type='NodeSocketGeometry')
    a=g.nodes.new('NodeGroupInput');a.location=(-445,150)
    val=g.nodes.new('GeometryNodeInputNamedAttribute');val.location=(-445,-50)
    val.data_type='BOOLEAN';val.inputs['Name'].default_value=ATTR
    r=g.nodes.new('GeometryNodeDeleteGeometry');r.domain='FACE';r.location=(-136,150)
    b=g.nodes.new('NodeGroupOutput');b.location=(130,150)
    g.links.new(a.outputs[0],r.inputs[0]);g.links.new(val.outputs['Attribute'],r.inputs[1])
    g.links.new(r.outputs[0],b.inputs[0])
    o.modifiers.new(g.name,'NODES').node_group=g
    return int(sel.sum())

def construire():
    g=Ossature()
    rand=random.Random(401)
    # Rayon extérieur des facettes et origine du fût. Le haut du relevé se décale de 18 cm.
    def point(a,z,d):
        q=max(0,min(1,(z-75.5)/7.))
        return Vector((40.81+.1*q+d*cos(a),28.65+.16*q+d*sin(a),z))
    def anneau(za,zb,ra,rb,e=.38,n=8,joints=0.):
        for i in range(n):
            a=-.069-pi/8+i*2*pi/n
            b=a+2*pi/n
            decal=rand.uniform(-joints,joints)
            def face(z,r):
                return [point(u,z,d) for u,d in [(a,r+decal),(b,r+decal),(b,r-e),(a,r-e)]]
            g.bloc(face(za,ra),face(zb,rb))
    anneau(75.16,75.61,2.135,2.156,.61,24)
    anneau(75.56,75.69,2.154,2.30,.62,24)
    for i in range(8):
        # La surface utile de chaque pan est bornée par deux rayons.
        a=-.069+i*pi/4
        def local(x,d,z):
            return point(a,z,d)+Vector((-sin(a)*x,cos(a)*x,0))
        def pan(poly,d,e=.405,mat=0):
            g.bloc(*[[local(x*t/d,t,z) for x,z in poly] for t in (d,d-e)],mat)
        def rect(a,b,y,z,d,e=.405,mat=0):
            pan([(a,y),(b,y),(b,z),(a,z)],d,e,mat)
        # Deux niveaux de meurtrières suivent le sens de la vis.
        for r,z0,z1,jours in ((2.297,75.669,82.015,{0:(75.74,76.85),7:(78.16,79.19),1:(80.40,81.46),6:(81.04,81.88)}),
                              (1.972,82.264,85.92,{})):
            d=r*cos(pi/8); large=r*sin(pi/8)
            tranches=[z0,z1]
            if i in jours:tranches[1:1]=jours[i]
            for j,(s,t) in enumerate(zip(tranches,tranches[1:])):
                n=max(1,round((t-s)/.318))
                for k in range(n):
                    zb,zh=s+k*(t-s)/n,s+(k+1)*(t-s)/n
                    b=rand.uniform(-.22,.22)
                    for l,h in ([(-large,-.144),(.144,large)] if j==1 else [(-large,b),(b,large)]):
                        rect(l,h,zb,zh,d+rand.uniform(-.003,.005),.472)
                if j==1:
                    rect(-.15,.15,s-.015,t+.015,d-.31,.072,1)
        r=1.78;d=r*cos(pi/8);large=r*sin(pi/8)
        # Paire d'arcades par pan, évidée de part en part.
        for x in (-large*.5,large*.5):
            w=.211
            for u,t in [(x-large*.5,x-w),(x+w,x+large*.5)]:
                rect(u,t,86.207,88.065,d,.315)
            def val(k):return (x-w*cos(k*pi/12),88.065+.403*sin(k*pi/12))
            for k in range(12):
                u,v=val(k),val(k+1)
                pan([u,v,(v[0],88.62),(u[0],88.62)],d,.315)
            for s in (-1,1):
                c=x+s*(w+large*.5)*.5
                rect(c-.078,c+.078,87.971,88.09,d+.064,.147)
    for vals in [(81.997,82.099,2.295,2.369),(82.099,82.21,2.369,2.369),(82.21,82.299,2.369,1.981,.53),
                 (85.89,86.02,1.972,2.023),(86.02,86.107,2.023,2.023),(86.107,86.227,2.023,1.804),
                 (88.606,88.725,1.78,1.846),(88.725,88.86,1.846,1.719)]:
        anneau(*vals)
    for j in range(24):
        z0=88.86+j*.331
        r=1.721-j*.065
        anneau(z0,z0+.331,r,r-.065,min(.245,.54*(r-.065)),joints=.003)
    anneau(96.801,96.952,.13,.149,.065)
    anneau(96.952,97.512,.085,.033,.028)
    return g

def appliquer():
    if bpy.data.objects.get(NOM):return {}
    o=bpy.data.objects['Merveille']
    nb=masque(o)
    g=construire()
    mat=bpy.data.materials['Village  •  Moellons de granit']
    faces=g.creer(o.users_collection[0],[mat,bpy.data.materials['Croisée • profondeur des baies']],NOM)
    return dict(masque=nb,faces=faces,centre_haut=[40.91,28.81],centre_bas=[40.81,28.65],arcades=16)
