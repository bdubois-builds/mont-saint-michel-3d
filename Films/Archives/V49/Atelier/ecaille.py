"""Ardoises à recouvrement. Le pureau est mesuré sur la pente, y compris sur la croupe."""
from profils import *
from maille import *
import numpy as np
from random import Random
from math import hypot,ceil,sqrt,cos,sin,pi
ARDOISES=['V49 • Ardoise du Mont %02d'%i for i in range(1,7)]
def palette():
    # Même grain que les logis. Équilibrage local sous lumière de jour, sans modifier les originaux.
    for k,n in enumerate(ARDOISES):
        mat=bpy.data.materials['V48 • Ardoise des logis %02d'%(k+1)].copy()
        mat.name=n
        t=.435
        mat.diffuse_color=tuple(t*x for x in mat.diffuse_color[:3])+(1.,)
        for node in mat.node_tree.nodes:
            if node.type=='VALTORGB':
                for l in node.color_ramp.elements:
                    a,b,c,d=l.color
                    if l.position>.75:l.color=(a*.64,b*.62,c*.52,d)
                    else:l.color=(a*t,b*t*1.033,c*t*1.105,d)
            elif node.type=='BSDF_PRINCIPLED':
                node.inputs['Roughness'].default_value=.67
                node.inputs['Specular IOR Level'].default_value=.225
            elif node.type=='BUMP':node.inputs['Strength'].default_value=.46


def ferme(nom,v,f,mi,uv,col):
    # Sommet partagé seulement à l'intérieur d'une ardoise. Arêtes de chant franches.
    me=bpy.data.meshes.new(nom);me.from_pydata(v,[],f)
    for n in ARDOISES:me.materials.append(bpy.data.materials[n])
    me.polygons.foreach_set('material_index',np.asarray(mi,'i'))
    tex=me.uv_layers.new(name='UVMap')
    ia=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',ia)
    tex.data.foreach_set('uv',np.asarray(uv,'f')[ia].ravel())
    me.update();obj=bpy.data.objects.new(nom,me);col.objects.link(obj)
    return obj
def versant(col,nom,CV,i,base,num,largeur=.217,pureau=.139):
    rnd=Random(40205+num);al=rnd.uniform
    a=CV.plans[i];P=CV.pans[i]
    # Repère du rampant. t croît de l'égout vers le faîte et u suit les rangs.
    X,Y,h=a;L=hypot(X,Y);k=sqrt(1+L*L)
    c=Y/L;s=-X/L
    def plat(x,y):return (x*c+y*s,(-x*s+y*c)*k)
    def pos(u,t,v):
        x=u*c-t*s/k;y=u*s+t*c/k
        return CV(x,y,plan(a,x,y)+v*k)
    Q=[plat(x,y)for x,y in P]
    v=[];faces=[];mi=[];uv=[];pieces=0
    us,ts=zip(*Q);t0=min(ts);t1=max(ts)
    l=min(us);r=max(us)
    base.prisme([pos(u,t,-.107)for u,t in Q],[pos(u,t,-.013)for u,t in Q],M_BOIS)
    # L'écran sous les joints est continu, les anciens pans sont déposés séparément.
    base.face([pos(u,t,-.0115)for u,t in Q],M_NOIR,vers=(0,0,1))
    bords=[]
    for j,b in enumerate(Q):
        p=Q[j-1];dx=b[0]-p[0];dy=b[1]-p[1]
        bords.append((dy,-dx,-dy*p[0]+dx*p[1]))
    nb=max(1,round((t1-t0)/pureau));dt=(t1-t0)/nb
    m=max(2,round((r-l)/largeur));du=(r-l)/m
    for j in range(nb):
        A=t0+dt*j;B=A+dt
        for t in range(0,m+1):
            u=l+(t-(j%2)*.5)*du
            if u>r-.003:continue
            w=u+du-.0025
            # Léger écart de la tête au modèle idéal pour que le chant porte une ombre.
            z=al(-.00125,.00125);err=al(-.0022,.0022)
            b0=A+(err if j else 0.)
            b1=B+.026
            d1,d2=al(.003,.013),al(.003,.012)
            poly=[(u+d1,b0),(w-d2,b0),(w,b0+d2),(w,b1),(u,b1),(u,b0+d1)]
            if u<=l or w>=r or j in (0,nb-1) or CV is S:
                for e in bords:
                    poly=clip(poly,e)
                    if len(poly)<3:break
            n=len(poly)
            if n<3 or abs(sum(p[0]*(poly[(o+1)%n][1]-poly[o-1][1])for o,p in enumerate(poly)))<.00023:continue
            # Arête inférieure apparente 8 à 10 mm devant le haut du rang inférieur.
            def haut(t):return .0054+z-.0113*(t-A)/dt
            k0=len(v)
            for dz in (-.0085,0):
                v.extend(pos(q,b,haut(b)+dz) for q,b in poly)
                uv.extend((q-l,b-t0)for q,b in poly)
            ix=list(range(k0,k0+n));iy=list(range(k0+n,k0+2*n))
            faces.extend([ix[::-1],iy])
            for f in range(n):faces.append([ix[f-1],ix[f],iy[f],iy[f-1]])
            teinte=rnd.choice((0,0,1,1,1,2,2,2,2,3,3,3,4,4,5))
            mi.extend([teinte]*(n+2));pieces+=1
    ob=ferme(nom,v,faces,mi,uv,col)
    ob['rangs']=nb;ob['ardoises']=pieces;ob['pureau_m']=dt;ob['largeur_m']=du
    return ob

