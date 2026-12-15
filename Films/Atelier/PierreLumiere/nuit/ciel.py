"""La Veille. Ciel marin en coordonnées angulaires, lune et nuages animés."""
import bpy
from mathutils import Vector

LUNE = Vector((.674,-1.,.277)).normalized()


def construire(s):
    w = s.world = bpy.data.worlds.new('La Veille • nuit de Manche')
    w.use_nodes = True
    w.cycles.sampling_method='MANUAL'
    w.cycles.sample_map_resolution=256
    g = w.node_tree
    g.nodes.clear()
    # Les références croisées sont triées en colonnes en fin de construction.
    def node(t,nom=''):
        n=g.nodes.new('ShaderNode'+t)
        n.label=nom
        return n

    def lien(n,i,x):
        if isinstance(x,bpy.types.NodeSocket):
            g.links.new(x,n.inputs[i])
        else:
            n.inputs[i].default_value=x

    def op(f,a,b):
        n=node('Math')
        n.operation=f
        lien(n,0,a)
        lien(n,1,b)
        return n.outputs[0]

    def vec(f,a,b):
        n=node('VectorMath')
        n.operation=f
        lien(n,0,a)
        lien(n,3 if f=='SCALE' else 1,b)
        return n.outputs[1 if f=='DISTANCE' else 0]

    def plage(a,x,y,debut=0.,fin=1.,nom=''):
        n=node('MapRange',nom)
        n.interpolation_type='SMOOTHSTEP'
        for k,t in enumerate((a,x,y,debut,fin)):
            lien(n,k,t)
        return n.outputs[0]

    def teinte(a,x,y):
        n=node('MixRGB')
        lien(n,0,a)
        for i,v in enumerate((x,y)):
            lien(n,1+i,(*v,1) if isinstance(v,tuple) else v)
        return n.outputs[0]

    def relief(p,f,detail,nom):
        n=node('TexNoise',nom)
        lien(n,0,p)
        n.inputs['Scale'].default_value=f
        n.inputs['Detail'].default_value=detail
        n.inputs['Roughness'].default_value=.612
        n.inputs['Distortion'].default_value=.205
        return n.outputs[0]

    def derive(p,a,b,nom):
        n=node('VectorMath',nom)
        n.operation='ADD'
        lien(n,0,p)
        for i,q in ((1,a),(288,b)):
            n.inputs[1].default_value=q
            n.inputs[1].keyframe_insert('default_value',frame=i)
        return n.outputs[0]

    def plus(a,b):return vec('ADD',a,b)
    def fois(a,b):return op('MULTIPLY',a,b)
    def gain(a,t):return vec('SCALE',a,t)

    dir_=node('TexCoord','Hémisphère').outputs['Generated']
    split=node('SeparateXYZ')
    lien(split,0,dir_)
    z=split.outputs[2]
    d=vec('DISTANCE',dir_,LUNE)
    # Lointain. Légère ouverture désaturée à l'horizon.
    fond=teinte(plage(z,.008,.443),(.042,.095,.197),(.003,.010,.031))
    fond=teinte(plage(z,-.045,.08,1,0),fond,(.12,.169,.224))
    halo=op('ADD',plage(d,.04,.452,.085,0),plage(d,.007,.103,.16,0))
    fond=plus(fond,gain((.68,.81,1.),halo))
    # Quelques points fixes. Ils s'éteignent dans la brume et sous les nuages.
    stars=node('TexVoronoi','Étoiles')
    lien(stars,0,dir_)
    stars.inputs['Scale'].default_value=70
    densite=node('SeparateXYZ')
    lien(densite,0,stars.outputs['Color'])
    etoiles=fois(plage(stars.outputs['Distance'],.004,.055,1,0),
                  plage(densite.outputs[0],.30,.86,0,.75))
    fond=plus(fond,gain((.82,.90,1.),fois(etoiles,plage(z,.115,.29))))

    # Disque à diamètre apparent voisin de 0,65 degré. Mers et hauts plateaux.
    relief_lune=relief(dir_,417.,4,'Mers lunaires')
    disque=fois(plage(d,.00553,.00589,1,0),plage(relief_lune,.36,.57,1.42,4.85))
    fond=plus(fond,gain((1,.913,.771),disque))
    fond=plus(fond,gain((.94,.942,1.),plage(d,.005,.03,.167,0)))

    # Deux étages. Le plan projeté resserre les bancs à l'approche de la mer.
    inv=op('DIVIDE',1.,op('ADD',.143,op('MAXIMUM',z,.003)))
    plan=gain(dir_,inv)
    haut=derive(vec('MULTIPLY',plan,(.85,1.19,.48)),(8,3,0),(8.022,3.004,0),'Altitude • cirrus')
    bas=derive(plan,(7,11,4),(7.044,11.018,4),'Altitude • bancs')
    fibres=relief(haut,4.2,5.7,'Fibres d’altitude')
    voile=fois(plage(fibres,.388,.624,0,.47),plage(z,.044,.27))
    nuages=relief(bas,1.95,6.35,'Couche basse')
    creux=plage(d,.012,.207,.202,0,'Trouée')
    nuages=op('SUBTRACT',nuages,creux)
    couverture=fois(plage(nuages,.398,.556,0,.96),plage(z,.017,.088))
    tons=teinte(plage(nuages,.413,.634),(.041,.084,.148),(.008,.019,.045))
    bord=fois(plage(d,.047,.406,.26,0),plage(nuages,.398,.605,1,0))
    tons=plus(tons,gain((.78,.872,1.),bord))
    voile=fois(voile,plage(d,.01,.07))
    fond=teinte(voile,fond,(.063,.102,.162))
    ciel=teinte(couverture,fond,tons)
    # Même ciel dans le reflet. Le soleil bleu de la scène éclaire les pierres.
    path=node('LightPath')
    visible=op('MAXIMUM',path.outputs['Is Camera Ray'],path.outputs['Is Glossy Ray'])
    diffus=node('Background','Éclairement diffus')
    lien(diffus,0,(.034,.073,.151,1))
    bs=node('Background','Nuit')
    lien(bs,0,ciel)
    melange=node('MixShader')
    lien(melange,0,visible)
    lien(melange,1,diffus.outputs[0])
    lien(melange,2,bs.outputs[0])
    sortie=node('OutputWorld')
    lien(sortie,0,melange.outputs[0])
    niveaux={}
    hauteurs={}
    for n in g.nodes:
        x=max([niveaux[l.from_node]+1 for port in n.inputs for l in port.links]+[0])
        niveaux[n]=x
        y=hauteurs.get(x,0)
        n.location=(235*x,-y)
        hauteurs[x]=y+(475 if n.bl_idname in ('ShaderNodeTexNoise','ShaderNodeTexVoronoi') else 326)
    return w
