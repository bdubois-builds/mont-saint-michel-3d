"""Réfectoire, Blender 4.5. Affiner les grisailles de Traverse-Drone en mémoire."""
import bpy
import bmesh
import numpy as np

NORD='Mur nord • réfectoire'
SUD='Mur sud et chaire • réfectoire'
EST='Mur de la croix'
OUEST='Porte du cloître'
MARQUE='msm_lancettes_entrelacs_v1'
ATTR='Calage des barlotières'
MOTIFS=('Treillis','Médaillons','Tresse','Quatre-feuilles','Mandorles','Losanges')


def dessin(n=320):
    """Carton analytique. Six bandes périodiques avec des filets de plomb,
    des passages dessus-dessous et des variations discrètes du verre.
    Le canal rouge porte le plomb, le vert la nuance de grisaille.
    """
    y,x=(np.indices((n,n),dtype=np.float32)+.5)/n-.5
    u=np.abs(x)
    t=2*np.pi*y
    e=.011
    min2=np.minimum
    def bord(d,a=e):
        return np.clip((a-abs(d))*n+.5,0.,1.)
    def cycle(v,p=1.):
        return (v+.5*p)%p-.5*p
    def rubans(a,b,r,paire):
        # Les deux traits du ruban passent alternativement en tête.
        sa=bord(abs(a)-r)
        sb=bord(abs(b)-r)
        return np.where(paire,np.where(abs(a)<r,sa,np.maximum(sa,sb)),
                              np.where(abs(b)<r,sb,np.maximum(sa,sb)))
    # Les deux familles de diagonales du premier panneau se croisent en quinconce.
    a,b=x+y,x-y
    treillis=rubans(cycle(a,.5)*.7071,cycle(b,.5)*.7071,.062,
                    (np.rint(a*2)+np.rint(b*2))%2==0)
    medaillons=rubans(np.hypot(x,y)-.355,np.hypot(x,cycle(y+.5))-.355,
                      .043,x*y>0)
    # Tresse continue aux brins arrondis, joints en quinconce.
    z=np.sin(t)
    a=.29*np.tanh(1.32*z)
    pente=2.405*np.cos(t)/np.cosh(1.32*z)**2
    r=np.hypot(1,pente)
    tresse=rubans((x-a)/r,(x+a)/r,.069,abs(y)<.25)
    # Quatre lobes circulaires autour d'un cœur, entourés d'un médaillon.
    fleur=min2(np.hypot(u-.148,y),np.hypot(x,abs(y)-.148))
    feuille=rubans(fleur-.156,np.hypot(x,y)-.289,.031,abs(x)>abs(y))
    feuille=np.maximum(feuille,bord(np.hypot(x,y)-.072))
    feuille=np.maximum(feuille,bord(np.hypot(x,cycle(y+.5))-.177))
    mandorles=rubans(np.hypot(u+.31,y)-.598,
                     np.hypot(u+.31,cycle(y+.5))-.598,.034,x*y>0)
    losanges=np.maximum(bord(cycle(x+y,.5)*.707,.006),bord(cycle(x-y,.5)*.707,.006))
    panneaux=[]
    for k,p in enumerate((treillis,medaillons,tresse,feuille,mandorles,losanges)):
        lim=.412 if k!=5 else .455
        p=np.where(u<lim,p,0.)
        p=np.maximum(p,bord(u-lim,e*.91))
        p=np.maximum(p,bord(u-.468,.007))
        p=np.maximum(p,np.where(u>=lim,bord(cycle(y,.25),.008),0.))
        nuance=.51+.18*np.sin(t+2*k)+.17*np.cos(6*np.pi*x+t+k)+.11*np.sin(5*t+1.6*x)
        panneaux.append(np.stack([p,nuance,np.zeros_like(x),np.ones_like(x)],-1))
    return np.concatenate(panneaux,axis=1).astype('f4')


def carton():
    a=dessin()
    h,w,_=a.shape
    image=bpy.data.images.new('Réfectoire • cartons de grisaille et réseaux de plomb',width=w,height=h,alpha=False)
    image.colorspace_settings.name='Non-Color'
    image.pixels.foreach_set(a.ravel())
    image.update()
    image.pack()
    if not image.packed_file:
        raise RuntimeError('Le carton doit rester incorporé')
    return image


def trefle(m):
    """Trois lobes autour du même centre et reprise des deux profils de rive.
    Conserver la topologie de l'ancien panneau de 35 sommets et les onglets.
    """
    f=m.polygons[7726]
    if tuple(f.vertices)!=tuple(range(9127,9162)):
        raise ValueError('Le panneau supérieur a changé')
    a=np.arange(35)*2*np.pi/35-np.pi/2
    u=np.column_stack((np.cos(a),np.sin(a)))
    # Rayon extérieur de l'union de trois disques partiellement superposés.
    axes=np.arange(3)*2*np.pi/3-np.pi/2
    q=.183*u@np.array([np.cos(axes),np.sin(axes)])
    r=(q+np.sqrt(.265**2-.183**2+q*q)).max(1)
    v=u*r[:,None]*[1.115,.957]+[3.5,9.686]
    b=np.roll(v,-1,axis=0)-v
    b=np.column_stack([b[:,1],-b[:,0]])/np.linalg.norm(b,axis=1)[:,None]
    c=np.roll(b,1,axis=0)
    onglet=(b+c)/(1.+(b*c).sum(1))[:,None]
    # Les profondeurs sont celles de l'ouverture d'origine.
    for premier,rayons in ((9127,[0.]),(9162,.076*np.array([-.025,0,.12,.16,.19,.29,.32,.38,.48,.54,.59,.75,.8,.93,1.,1.])),
                            (9762,[0.,.019,.019,-.003])):
        for j,(p,n) in enumerate(zip(v,onglet)):
            for i,largeur in enumerate(rayons):
                pt=m.vertices[premier+j*len(rayons)+i]
                pt.co.y,pt.co.z=p+n*largeur
    m.update()



def affiner(m,idx,nom):
    """Têtes de la baie orientale et division des panneaux.
    Les positions dépendent du type de baie et du niveau de son appui.
    """
    supprimer=[]
    barres=0
    for f in m.polygons:
        if f.material_index!=idx:
            continue
        p=np.array([m.vertices[j].co[:] for j in f.vertices])
        bas,haut=p[:,2].min(),p[:,2].max()
        j=f.index+561
        while j+6<len(m.polygons) and len(m.polygons[j+5].vertices)==5:
            j+=7
        if nom==EST:
            # La largeur se resserre au-dessus des deux lobes latéraux.
            # Le dos du dernier tore garde son tracé contre la maçonnerie.
            v=p[:,1]
            c=(v.max()+v.min())*.5
            adj=np.interp(p[:,2],[7.74,7.795,7.85,7.89,7.925,7.953,8.066,8.16,8.218],
                          [1.,.972,.90,.807,.675,.626,.66,.76,1.])
            delta=(v-c)*(adj-1.)
            lead=m.polygons[j+48].vertices[0]
            hood=m.polygons[f.index+1].vertices[0]
            for k,off in enumerate(delta):
                m.vertices[f.vertices[k]].co.y+=off
                profil=(1.,1.,.957,.933,.897,.835,.759,.703,.657,.593,.512,.317,.262,.119,0.,0.)
                for i,part in enumerate(profil):
                    m.vertices[hood+16*k+i].co.y+=off*part
                for i in range(4):
                    m.vertices[lead+4*k+i].co.y+=off
        if nom in (NORD,SUD):
            n=round((5.243-bas)/.72)
            centres=np.linspace(bas,haut,n+2)[1:-1]
        elif nom==EST:
            # La deuxième traverse passe derrière le croisillon de pierre.
            n=8
            centres=3.554+np.arange(-1,5)*.976
            centres[0]=3.022
        else:
            continue
        for i in range(n):
            fs=[m.polygons[j+6*i+k] for k in range(6)]
            if any(m.materials[q.material_index].name!='Ferrures brunies' for q in fs):
                raise ValueError('Barlotière introuvable')
            if i>=len(centres):
                supprimer.extend(q.index for q in fs)
                continue
            ids={v for q in fs for v in q.vertices}
            dz=centres[i]-np.mean([m.vertices[v].co.z for v in ids])
            for v in ids:
                m.vertices[v].co.z+=dz
            barres+=1
    m.update()
    return supprimer,barres


def deposer(m,idx,retire):
    """Déposer uniquement les anciens fils droits à section pentagonale.
    L'encadrement en plomb, les traverses de fer et les verres restent en place.
    """
    plomb=m.materials.find('Noues de plomb oxydées')
    sup=[]
    for f in m.polygons:
        if f.material_index!=idx:
            continue
        i=f.index+561
        # Un fil a cinq flancs, puis deux bouchons pentagonaux.
        while (i+6<len(m.polygons) and m.polygons[i].material_index==plomb
               and len(m.polygons[i+5].vertices)==5 and len(m.polygons[i+6].vertices)==5):
            sup.extend(range(i,i+7))
            i+=7
    if not sup:
        raise ValueError('Ancien réseau non reconnu')
    b=bmesh.new()
    b.from_mesh(m)
    b.faces.ensure_lookup_table()
    faces=[b.faces[j] for j in sup]
    if any(f.material_index!=plomb for f in faces):
        raise ValueError('Les profils de plomb ont changé')
    faces += [b.faces[j] for j in retire]
    bmesh.ops.delete(b,geom=faces,context='FACES')
    b.to_mesh(m)
    b.free()
    m.update()
    return len(sup)//7


def caler(m,idx,nom):
    """Calage en largeur de chaque panneau. Les fers ont un entraxe
    différent dans les deux travées de la chaire et sur les pignons."""
    if not m.uv_layers:
        m.uv_layers.new(name='Grisailles • carton',do_init=False)
    attr=m.attributes.new(ATTR,'FLOAT','CORNER')
    layer=next(l for l in m.uv_layers if l.active_render)
    axe=0 if nom in (NORD,SUD) else 1
    v=sorted([f for f in m.polygons if f.material_index==idx],key=lambda f:f.center[axe])
    hist={}
    for i,f in enumerate(v):
        p=np.array([(m.vertices[j].co[axe],m.vertices[j].co.z) for j in f.vertices])
        x,z=p.T
        largeur=np.ptp(x)
        motif=(i-12+(2 if nom==SUD else 0))%5 if axe==0 else 5
        # Périodes de répétition relevées en proportion du jour clair.
        pas=(.382,.428,.439,.275,.612,.457)[motif]
        hauteur=5.243 if axe==0 else 7.74 if nom==EST else 8.754
        haut=nom==OUEST and z.min()>9.
        fers=round((hauteur-z.min())/.72)
        for loop,(u,h) in zip(f.loop_indices,p):
            layer.data[loop].uv=((motif+.002+.996*(u-x.min())/largeur)/6.,(h-z.min())/pas)
            attr.data[loop].value=.25 if haut else (h-z.min())*fers/(hauteur-z.min())
            if axe==0:
                attr.data[loop].value=(h-z.min())*(fers+1)/np.ptp(z)
            elif nom==EST:
                attr.data[loop].value=(h-3.554)/.976
        hist[MOTIFS[motif]]=hist.get(MOTIFS[motif],0)+1
    m.update()
    return layer.name,hist


def matiere(m,uv,image):
    """Agir sur les rayons vus ou réfléchis, garder la branche indirecte."""
    g=m.node_tree
    def node(t,nom,x,y):
        n=g.nodes.new('ShaderNode'+t)
        n.label=nom
        n.location=x,y
        return n
    def ancien(label):
        return next(n for n in g.nodes if n.label==label)
    coord=node('UVMap','Carton de la baie',-780,1240)
    coord.uv_map=uv
    tex=node('TexImage','Filets et nuances',-530,1240)
    tex.image=image
    tex.extension='REPEAT'
    tex.interpolation='Linear'
    g.links.new(coord.outputs[0],tex.inputs[0])
    canaux=node('SeparateColor','Plomb et grisaille',-174,1240)
    g.links.new(tex.outputs[0],canaux.inputs[0])
    verre=node('MixRGB','Tons de verre clair',110,1130)
    verre.inputs[1].default_value=(.588,.767,.852,1.)
    verre.inputs[2].default_value=(.965,.91,.854,1.)
    g.links.new(canaux.outputs[1],verre.inputs[0])
    jour=ancien('Grisaille diffusante')
    g.links.new(verre.outputs[0],jour.inputs[0])
    jour.inputs[1].default_value=1.81
    plomb=node('BsdfPrincipled','Plomb des entrelacs',610,1550)
    plomb.inputs['Base Color'].default_value=(.032,.037,.041,1.)
    plomb.inputs['Metallic'].default_value=.503
    plomb.inputs['Roughness'].default_value=.48
    b=node('Bump','Bourrelet du plomb',250,1600)
    b.inputs['Distance'].default_value=.0018
    b.inputs['Strength'].default_value=.38
    g.links.new(canaux.outputs[0],b.inputs['Height'])
    g.links.new(b.outputs[0],plomb.inputs['Normal'])
    mix=node('MixShader','Réseau plombé recto et verso',1130,830)
    for j,s in enumerate((canaux.outputs[0],ancien('Intérieur et extérieur').outputs[0],plomb.outputs[0])):
        g.links.new(s,mix.inputs[j])
    g.links.new(mix.outputs[0],ancien('Éclairage préservé').inputs[2])
    cal=node('Attribute','Pas réel des barlotières',-865,-2000)
    cal.attribute_name=ATTR
    phase=cal.outputs['Fac']
    if m.name.endswith('• est'):
        # Le petit panneau sous la traverse en pierre possède une seule
        # barre, plus haute que ne le suggère le pas des quatre du haut.
        haut=node('Math','Au-dessus de la traverse',-610,-2160)
        haut.operation='MAXIMUM'
        haut.inputs[1].default_value=0.
        g.links.new(phase,haut.inputs[0])
        bas=node('MapRange','Sous la traverse',-610,-2360)
        bas.clamp=True
        for j,v in enumerate((-1.49*.532/.976,0.,-1.49,0.),1):
            bas.inputs[j].default_value=v
        g.links.new(phase,bas.inputs[0])
        joint=node('Math','Fers du pignon',-365,-2160)
        joint.operation='ADD'
        g.links.new(haut.outputs[0],joint.inputs[0])
        g.links.new(bas.outputs[0],joint.inputs[1])
        phase=joint.outputs[0]
    g.links.new(phase,ancien('Distance aux fers').inputs[0])
    for label in ('Entraxe des barlotières','Coordonnées de la baie'):
        g.nodes.remove(ancien(label))


def appliquer():
    objets=bpy.context.scene.objects
    if objets[NORD].get(MARQUE):
        return {}
    image=carton()
    ret={'carton':list(image.size),'murs':{}}
    for nom,nb in ((NORD,31),(SUD,27),(EST,2),(OUEST,4)):
        m=objets[nom].data
        idx=next(i for i,v in enumerate(m.materials) if v.name.startswith('Réfectoire • grisaille •'))
        if nom==OUEST:
            trefle(m)
        retire,barres=affiner(m,idx,nom)
        n=deposer(m,idx,retire)
        uv,hist=caler(m,idx,nom)
        if sum(hist.values())!=nb:
            raise ValueError('Nombre de baies inattendu')
        matiere(m.materials[idx],uv,image)
        ret['murs'][nom]={'fils_deposes':n,'fers_recales':barres,'fers_en_trop':len(retire)//6,'panneaux':nb,'motifs':hist}
    objets[NORD][MARQUE]=True
    bpy.context.view_layer.update()
    return ret
