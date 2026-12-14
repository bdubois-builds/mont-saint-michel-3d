"""Dégagement local des verrières par déformation des revers du relevé, en mètres."""
from pathlib import Path
import sys
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'Construction'))
from espace import nef
from repere import CT,ST
BASE=np.array([[CT,-ST,0.],[ST,CT,0.],[0.,0.,1.]])
CENTRE=np.asarray(nef(0.,0.,0.))
SCANS=('Abbatiale','Tribunes et bâtiments monastiques','Merveille','Châtelet et logis','Flèche et clocher')
BAIES=('Bas-côté • fenêtres','Tripartition •','Bras sud •','Bras nord •','Portail de la façade occidentale')
def coords(o):
    a=np.empty(len(o.data.vertices)*3,np.float32)
    o.data.vertices.foreach_get('co',a)
    m=np.asarray(o.matrix_world)
    return (a.reshape(-1,3)@m[:3,:3].T+m[:3,3]-CENTRE)@BASE
def stores(p,axe,pas):
    """Grille intérieure au polygone original. Le trait du plomb n'est pas un obstacle du scan."""
    x,z=p[:,1-axe],p[:,2]
    u,h=np.meshgrid(np.arange(x.min()+pas*.5,x.max(),pas),np.arange(z.min()+pas*.5,z.max(),pas))
    dedans=np.zeros(u.shape,bool)
    for i in range(len(x)):
        if abs(z[i]-z[i-1])<1.e-8:continue
        dedans^=((h>=z[i-1])!=(h>=z[i])) & (u<x[i-1]+(x[i]-x[i-1])*(h-z[i-1])/(z[i]-z[i-1]))
    a=np.empty((int(dedans.sum()),3))
    a[:,axe]=p[:,axe].mean()
    a[:,1-axe],a[:,2]=u[dedans],h[dedans]
    return a
def ouvertures(pas=.06):
    for o in bpy.context.scene.objects:
        if not o.name.startswith(BAIES) or o.type!='MESH':continue
        p=coords(o)
        ids={i for i,m in enumerate(o.data.materials) if m and m.name.startswith('Verre soufflé • grisaille')}
        for f in o.data.polygons:
            if f.material_index not in ids or f.area<.05:continue
            v=p[list(f.vertices)]
            axe=int(np.argmin(np.ptp(v[:,:2],axis=0)))
            if np.ptp(v[:,axe])>.001:continue
            t=stores(v,axe,pas)
            yield o.name+'/'+str(f.index),v,axe,int(np.sign(v[:,axe].mean())),t
def examiner(pas=.06):
    objets=bpy.context.scene.objects
    baies=list(ouvertures(pas))
    bilan={'pas_m':pas,'ouvertures':len(baies),'points':sum(len(k[-1]) for k in baies),'traversees':{}}
    for nom in SCANS:
        o=objets.get(nom)
        if not o or o.hide_render:continue
        p=coords(o)
        # Réduire les données à la bande de l'église avant la triangulation.
        o.data.calc_loop_triangles()
        tri=np.empty((len(o.data.loop_triangles),3),np.int32)
        o.data.loop_triangles.foreach_get('vertices',tri.ravel())
        sel=(p[:,0]<-1)&(p[:,0]>-40)&(np.abs(p[:,1])<23.)&(p[:,2]>.05)&(p[:,2]<18)
        tri=tri[np.any(sel[tri],axis=1)]
        if not len(tri):continue
        bvh=BVHTree.FromPolygons(p,tri,all_triangles=True)
        for id_,v,axe,sens,t in baies:
            vers=np.zeros(3)
            vers[axe]=sens
            delta=Vector(vers)
            impacts=[]
            for xyz in (t-vers*1.22):
                hit,_,face,d=bvh.ray_cast(Vector(xyz),delta,1.223)
                if hit is not None:impacts.append((1.22-d,face))
            if impacts:
                ids=np.unique(tri[[r[1] for r in impacts]])
                ecart=(v[:,axe].mean()-p[ids,axe])*sens
                bilan['traversees'].setdefault(nom,{})[id_]=dict(contacts=len(impacts),sondes=len(t),
                    sommets=len(ids),max_m=round(max(x[0] for x in impacts),4),extremes_m=[round(float(x),4) for x in [ecart.min(),ecart.max()]])
        del bvh
    return bilan

def adoucir(p,origine,tri):
    """Limiter l'inclinaison des triangles aux bords du retrait sans ramener de point dans une baie.

    Le produit de la normale non normalisée du triangle initial par celle du triangle
    corrigé est affine sur les déplacements suivant Y. Imposer une marge positive en
    éloignant du centre les voisins pour lesquels ce produit augmente.
    """
    direction=np.sign(origine[:,1])
    actif=np.abs(p[:,1]-origine[:,1])>1.e-7
    for _ in range(8):
        actif[tri[actif[tri].any(1)].ravel()]=True
    faces=tri[actif[tri].any(1)]
    x,y,z=origine[faces].transpose(1,0,2)
    norm=np.cross(y-x,z-x)
    def scalaire(v):
        return np.einsum('ij,ij->i',norm,v)
    u=np.array([0.,1.,0.])
    g1=scalaire(np.cross(u,z-x))
    g2=scalaire(np.cross(y-x,u))
    grad=np.stack((-g1-g2,g1,g2),axis=1)*direction[faces]
    norme=scalaire(norm)
    deplacement=(p[:,1]-origine[:,1])*direction
    for _ in range(80):
        deficit=-.85*norme-(grad*deplacement[faces]).sum(1)
        mauvais=np.flatnonzero(deficit>1.e-18)
        if not len(mauvais):break
        for i in mauvais:
            sommets=faces[i]
            dep=deplacement[sommets]
            manque=-.85*norme[i]-grad[i]@dep
            if manque<=0:continue
            # Déplacer les sommets sans jamais dépasser le recul maximal local.
            marge=(dep.max()-dep)*(grad[i]>0)
            gain=grad[i]@marge
            if gain>1.e-19:
                deplacement[sommets]+=marge*min(1.,manque/gain*1.04)
    if np.max(deplacement)>.69:
        raise ValueError('Déformation excessive')
    p[:,1]=origine[:,1]+direction*deplacement

def appliquer():
    """Les triangles du scan sont conservés ainsi que leurs îlots UV. Compression vers le dos du mur."""
    bilan={}
    for nom in ('Abbatiale','Tribunes et bâtiments monastiques'):
        o=bpy.context.scene.objects[nom]
        p=coords(o)
        orig=p.copy()
        m=o.data
        m.calc_loop_triangles()
        tri=np.empty((len(m.loop_triangles),3),np.int32)
        m.loop_triangles.foreach_get('vertices',tri.ravel())
        low=p[tri].min(1)
        high=p[tri].max(1)
        for id_,v,a,sgn,sondes in ouvertures(.12):
            if a!=1:continue
            milieu=v[:,1].mean()
            # Marge pour le fer, les vues obliques et le joint de la voussure.
            xmin,ymin,zmin=v.min(0)-[.064,0.,.064]
            xmax,ymax,zmax=v.max(0)+[.064,0.,.064]
            proche=min(milieu-sgn*.65,milieu+sgn*.043)
            loin=max(milieu-sgn*.65,milieu+sgn*.043)
            overlap=(low[:,0]<xmax)&(high[:,0]>xmin)&(high[:,2]>zmin)&(low[:,2]<zmax)&(high[:,1]>proche)&(low[:,1]<loin)
            idx=np.unique(tri[overlap])
            d=(orig[idx,1]-milieu)*sgn
            dans=(d<.043)&(d>-.655)
            # Ne pas aplatir deux feuilles distinctes à la même cote.
            p[idx[dans],1]=milieu+sgn*(.043+.032*(d[dans]-.043))
        adoucir(p,orig,tri)
        indice=np.where(np.abs(orig[:,1]-p[:,1])>1e-6)[0]
        if not len(indice) or o.get('msm_baies_360'):continue
        t=np.asarray(o.matrix_world.inverted())
        xyz=(p[indice]@BASE.T+CENTRE)@t[:3,:3].T+t[:3,3]
        for i,v in zip(indice,xyz):
            m.vertices[int(i)].co=v
        m.update()
        o['msm_baies_360']=True
        affectees=np.isin(tri,indice).any(1)
        def normales(a):
            q=a[tri[affectees]]
            return np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
        an,bn=normales(orig),normales(p)
        aa,bb=[np.linalg.norm(t,axis=1) for t in (an,bn)]
        bilan[nom]=dict(sommets=len(indice),max_m=round(float(abs(orig[:,1]-p[:,1]).max()),4),
                         triangles=int(affectees.sum()),retournes=int(((an*bn).sum(1)<0).sum()),
                         aplatis=int(((aa>2e-7)&(bb<=2e-7)).sum()))
    return bilan
