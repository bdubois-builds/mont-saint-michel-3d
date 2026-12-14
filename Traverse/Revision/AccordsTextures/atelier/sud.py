"""Granite du Saut-Gaultier. Développer une seule bande par pierre, joint à l'arrière."""
from math import sin,cos
import numpy as np
import bpy
from mathutils import Vector
import controle

MUR='Tribunes et bâtiments monastiques'
ARC='Saut-Gaultier • arc rampant et deux arcs brisés'
PAREMENT='Saut-Gaultier • joints du petit appareil 1'
ETAT='msm_accord_sud'
def developper(m):
    # Chaque anneau antérieur du montage comporte 5 sections de 7 points.
    # Les assises comportent 4 sections de 6 points, y compris les chanfreins.
    # Dérouler autour de la face étroite de référence et laisser la couture
    # sur le retour enterré. Les deux bouchons sont déjà projetés à plat.
    uv=m.uv_layers.active
    p=controle.tableau(m.vertices,'co',3,'f4').astype(float)
    ancien=controle.tableau(uv.data,'uv',2,'f4')
    cible=ancien.copy()
    a=depart=0
    def bande(b,m,n):
        pts=p[b:b+m*n].reshape(m,n,3)
        largeur=np.linalg.norm(np.diff(pts,axis=1),axis=-1)
        dx=np.linalg.norm(np.diff(pts,axis=0),axis=-1)
        y=np.column_stack((np.zeros(m),np.cumsum(largeur,axis=1)))
        y-=y[:,2:3].copy()
        # Les coupes de la clef ne sont pas parallèles. Une correction affine
        # conserve la largeur réelle sur chaque bord du chanfrein.
        x=np.vstack((np.zeros(n),np.cumsum(dx,axis=0)))
        x-=x[-1,:]*.5
        return x,y
    objets=[]
    for q in range(125):
        r,n=(5,7)if q<69 else (4,6)
        x,y=bande(a,r,n)
        base=np.array([.754877666*q%1,.569840296*q%1])
        for k in range(r-1):
            for t in range(n-1):
                f=m.polygons[depart+1+k*n+t]
                for h,i in zip(f.loop_indices,f.vertices):
                    s,j=divmod(i-a,n)
                    assert s in (k,k+1) and j in (t,t+1)
                    cible[h]=base+[x[s,j],y[s,j]]
                objets.append(f.index)
        depart+=n*(r-1)+2
        a+=r*n
    assert depart==len(m.polygons)and a==len(p)
    uv.data.foreach_set('uv',cible.ravel())
    m.update()
    mask=np.zeros(len(m.polygons),bool)
    mask[objets]=True
    assert not controle.uv_plats(m,mask).any()
    return dict(pierres=125,faces_developpees=len(objets),coutures_enterrees=125)

def shader(nt,k,t,x,y):
    n=nt.nodes.new('ShaderNode'+k);n.label=t;n.location=(x,y)
    return n

def blocs(obj):
    out=[]
    for i,base in enumerate(obj.data.materials):
        m=base.copy();m.name='Gaultier • '+('granite gris','granite chaud','pierre tachée')[i]
        nt=m.node_tree
        lien=nt.links.new
        bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
        x,y=bs.location
        sat=shader(nt,'HueSaturation','Patine du soubassement',x,y+200)
        sat.inputs['Saturation'].default_value=[.70,.74,.78][i]
        sat.inputs['Value'].default_value=[1.10,1.08,1.03][i]
        lien(bs.inputs['Base Color'].links[0].from_socket,sat.inputs['Color'])
        lien(sat.outputs[0],bs.inputs['Base Color'])
        bs.location.x+=300
        for node in nt.nodes:
            if node.label=='Lichen ocre':node.inputs['To Max'].default_value*=.5 if i!=2 else .82
        obj.data.materials[i]=m
        out.append(m.name)
    return out

def raccord(ob):
    m=ob.data
    ids=controle.tableau(m.polygons,'material_index')
    vert=controle.tableau(m.loops,'vertex_index')
    start=controle.tableau(m.polygons,'loop_start')
    mat=m.materials[PAREMENT];j=m.materials.find(PAREMENT)
    pos=controle.tableau(m.vertices,'co',3,'f4')
    M=np.array(ob.matrix_world)
    x,y,z=(pos@M[:3,:3].T+M[:3,3]).T
    # Couvrir les zones floues de part et d'autre du raccord du relevé,
    # sans plaquer le motif sur la végétation, les ouvertures ou les toits.
    bord=y+27.27-.294*(x+30)
    q=np.minimum.reduce([(x+37.02)*.88,(-22.64-x)*.97,(z-65.)*.24,
        (83.9-z)*1.58,(bord+3.28)*.8,(1.32-bord)*1.4])
    q=np.clip(q,0,1)*.77
    pente=y+30.045-.055*(x+15)
    q2=np.clip(np.minimum.reduce([(x+23.8)*.8,(-8.12-x)*1.4,(z-66.9)*.42,(74.0-z)*.55,
        (pente+1.5)*1.5,(1.13-pente)*3,(z-67.6-.65*(x+14))*.8]),0,.76)
    initial=controle.tableau(m.attributes['Granit du Saut-Gaultier'].data,'value',1,'f4')
    q=np.maximum.reduce([q,q2,initial]).astype('f4')
    # Ne pas réutiliser un sommet de la bande graduelle de la terrasse.
    terrasse=ids==m.materials.find('Terrasse ouest • joints du petit appareil 1')
    q[vert[np.repeat(terrasse,controle.tableau(m.polygons,'loop_total'))]]=0
    index=m.materials.find('Granite, ardoise et jardins   ·   04')
    ext=(ids==index)&(np.maximum.reduceat(q[vert],start)>0)
    assert not np.any((ids==m.materials.find('Terrasse ouest • joints du petit appareil 1'))&(np.maximum.reduceat(q[vert],start)>0))
    ids[ext]=j
    m.polygons.foreach_set('material_index',ids)
    att=m.attributes.new('Raccords du flanc sud','FLOAT','POINT')
    att.data.foreach_set('value',q)
    m.update()
    nt=mat.node_tree
    get=lambda tag:next(n for n in nt.nodes if n.label==tag)
    get('Emprise de la reprise').attribute_name=att.name
    fac=get('Préserver la patine du relevé')
    fac.inputs[1].default_value=.76
    source=get('Granit et relevé').inputs[1].links[0].from_socket
    img=get('Moellons et mortier')
    relief=get('Joints des moellons')
    relief.inputs['Distance'].default_value=.030
    lien=nt.links.new
    def node(k,t,x,y):return shader(nt,k,t,x,y)
    lum=node('RGBToBW','Densité du relevé',-355,-1660)
    lien(source,lum.inputs[0])
    ombre=node('MapRange','Réserver embrasures et sous-faces',-150,-1660)
    ombre.inputs[1].default_value=.022;ombre.inputs[2].default_value=.122
    ombre.interpolation_type='SMOOTHSTEP'
    lien(lum.outputs[0],ombre.inputs[0])
    mul=node('Math','Conserver les ombres portées',90,-1510)
    mul.operation='MULTIPLY'
    lien(ombre.outputs[0],mul.inputs[0]);lien(fac.outputs[0],mul.inputs[1])
    # Retenir la valeur des joints clairs. Une variation lente du liant
    # évite la répétition trop régulière de la même zone de l'atlas.
    tex=node('TexNoise','Nuances du mortier à l’échelle du mur',-338,-2055)
    tex.inputs['Scale'].default_value=.68
    tex.inputs['Detail'].default_value=3.7
    lien(get('Repère métrique').outputs['Position'],tex.inputs[0])
    pat=node('MapRange','Patine localisée',-70,-2055)
    for k,val in enumerate([.29,.7,.69,1.],1):pat.inputs[k].default_value=val
    lien(tex.outputs[0],pat.inputs[0])
    gain=node('Math','Quantité de moellons',294,-1530)
    gain.operation='MULTIPLY'
    lien(mul.outputs[0],gain.inputs[0]);lien(pat.outputs[0],gain.inputs[1])
    lien(gain.outputs[0],get('Granit et relevé').inputs[0])
    lien(gain.outputs[0],relief.inputs['Strength'])
    gamma=node('Gamma','Calmer les joints trop blancs',35,-1235)
    gamma.inputs[1].default_value=1.06
    lien(img.outputs[0],gamma.inputs[0])
    sat=node('HueSaturation','Liant et granite',276,-1210)
    sat.inputs['Saturation'].default_value=.94
    lien(gamma.outputs[0],sat.inputs['Color'])
    lien(sat.outputs[0],get('Granit et relevé').inputs[2])
    assert all(l.is_valid for l in nt.links)
    return dict(faces_voisines=int(ext.sum()),faces=int((ids==j).sum()),motif_m=2.3)
def appliquer():
    s=bpy.context.scene
    if s.objects[ARC].get(ETAT):return dict(deja_fait=True)
    bilan=developper(s.objects[ARC].data)
    bilan['materiaux']=blocs(s.objects[ARC])
    bilan['raccord']=raccord(s.objects[MUR])
    s.objects[ARC][ETAT]=True
    return bilan
