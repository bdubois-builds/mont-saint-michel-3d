"""Pinacles de rive et suppression réversible des fragments résiduels du relevé."""
import bpy
import numpy as np
from mathutils import Vector
from arcs_boutants import Ouvrage, R, ORIGINE, NOM, BORD
from rives import composantes, _table
from baies import coords

# Centres des sections du relevé entre z local 13,4 et 15,75 m.
AXES=[(15.75,-13.88),(18.06,-12.42),(21.67,-8.41),(23.,-6.06),
      (25.16,-2.76),(27.02,-.77),(26.98,1.94),(24.98,3.74),
      (22.80,6.94),(21.36,9.32)]
NOUVEAU='Chevet • pinacles et corbeaux des chapelles'

def assise(c):
    # Pied tourné selon la face la plus proche de la chapelle.
    best=np.inf
    for a,b in zip(np.asarray(BORD)[:-1],np.asarray(BORD)[1:]):
        u=b-a
        p=a+np.clip(((c-a)@u)/(u@u),0.,1.)*u
        if np.linalg.norm(c-p)<best:
            cible=p
            best=np.linalg.norm(c-p)
    d=c-cible
    if best<.10:d=c-[8.61,0]
    d=d/np.linalg.norm(d)
    if d@(c-[8.61,0])<0:d=-d
    return cible,d

def ouvrage(g,c):
    p,d=assise(c)
    t=np.array([-d[1],d[0]])
    def carre(r):
        return np.asarray([c+i*r*d+j*r*t for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]])
    def lit(r,z,h,k=1.):
        g.prisme(carre(r),z,h,haut=k/r)
    # Retour dans le bandeau de la terrasse, console sur le contrefort.
    g.barre(p-.34*d,c+.30*d,.77,89.96,90.48)
    lit(.414,89.80,90.52,.414)
    lit(.49,90.43,90.59,.475)
    lit(.475,90.57,90.72,.369)
    lit(.363,90.69,92.82,.34)
    for z in (91.66,92.73):
        lit(.399,z,z+.13,.399)
        lit(.424,z+.118,z+.23,.347)
    # Fût carré à quatre petites colonnes engagées et pyramidion à crochets.
    lit(.297,92.84,93.77,.274)
    for i in (-1,1):
        for j in (-1,1):
            a=c+(i*d+j*t)*.272
            g.prisme(carre(.067)-c+a,92.90,93.73,haut=.95)
            g.prisme(carre(.09)-c+a,93.69,94.02,haut=.045)
    lit(.338,93.65,93.76,.338)
    lit(.34,93.745,93.85,.29)
    lit(.277,93.83,96.05,.044)
    for z in (94.15,94.64,95.13,95.62):
        r=.277-(z-93.83)*(.277-.044)/(96.05-93.83)
        for i in (-1,1):
            for j in (-1,1):
                a=c+(i*d+j*t)*(r+.012)
                g.prisme(carre(.061)-c+a,z-.06,z+.058,haut=1.24)
                g.prisme(carre(.077)-c+a,z+.052,z+.161,haut=.275)
    lit(.069,95.98,96.20,.069)
    lit(.124,96.084,96.174,.106)
    lit(.089,96.15,96.316,.013)

def masquer(o):
    m=o.data
    p=coords(o)
    masque=_table(m.attributes['Chœur'].data,'value',1,np.bool_)
    v=_table(m.loops,'vertex_index')
    centres=np.add.reduceat(p[v],_table(m.polygons,'loop_start'),axis=0)/_table(m.polygons,'loop_total')[:,None]
    x,y,z=centres.T
    zone=(~masque)&(x>14.)&(x<28.4)&(abs(y)<15.)&(z>10.32)&(z<16.69)
    # Remplacer les sommets émoussés et les départs en porte à faux.
    pts=centres[zone,:2]
    retrait=np.zeros(len(m.polygons),bool)
    retrait[zone]=np.min(np.linalg.norm(pts[:,None,:]-np.array(AXES)[None,:,:],axis=2),axis=1)<.965
    # Lambeaux de l'ancienne moulure devant les culées masquées, sans appui.
    groupes,sommets=composantes(m,p,~(masque|retrait))
    isoles=[]
    recherche=(x>12.)&(x<28.4)&(abs(y)<15.5)&(z>10.3)&(z<16.8)
    for k in np.unique(groupes[recherche&~retrait&~masque]):
        sel=(groupes==k)&~(masque|retrait)
        if not 0<sel.sum()<280:continue
        u=p[sommets==k]
        if u[:,0].min()>12 and u[:,2].min()>10.39 and u[:,2].max()<17.15 and abs(u[:,1]).max()<15.2:
            retrait|=sel
            isoles.append(int(sel.sum()))
    m.attributes.new('Pinacles 360','BOOLEAN','FACE').data.foreach_set('value',retrait)
    m.attributes['Chœur'].data.foreach_set('value',masque|retrait)
    m.update()
    return dict(retrait=int(retrait.sum()),fragments=isoles)

def appliquer():
    s=bpy.context.scene.objects
    if s.get(NOUVEAU):return {}
    source=s[NOM]
    g=Ouvrage()
    for p in AXES:
        ouvrage(g,np.array(p))
    xyz=np.asarray(g.v)
    xyz[:,:2]=xyz[:,:2]@R.T+ORIGINE
    mesh=bpy.data.meshes.new(NOUVEAU)
    mesh.from_pydata(xyz.tolist(),[],g.f)
    mat=source.data.materials[0]
    mesh.materials.append(mat)
    if mesh.validate():raise RuntimeError('Pinacles invalides')
    mesh.update()
    uv=mesh.uv_layers.new(name='Granite des pinacles')
    a,b=mat.get('msm_motif_metres',(1.,1.))
    for f in mesh.polygons:
        u=f.normal.cross(Vector((0,0,1)))
        u=u.normalized() if u.length>.001 else Vector((1,0,0))
        v=u.cross(f.normal)
        for i in f.loop_indices:
            co=mesh.vertices[mesh.loops[i].vertex_index].co
            uv.data[i].uv=(u.dot(co)/a,v.dot(co)/b)
    mesh.update()
    obj=bpy.data.objects.new(NOUVEAU,mesh)
    source.users_collection[0].objects.link(obj)
    resultat={n:masquer(s[n]) for n in ('Merveille','Abbatiale')}
    resultat.update(pinacles=len(AXES),faces=len(mesh.polygons))
    return resultat
