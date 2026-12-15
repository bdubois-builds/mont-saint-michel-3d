"""La Merveille, images de montage 1944 à 2087 (24 i/s, capteur 36 mm horizontal).
Les axes et les altitudes sont ceux de Traverse-Tournage. Les deux mouvements
sont reconstruits. Le travelling sous les ogives se déroule ici dans la salle
des Hôtes. Le dernier plan passe entre les deux files décalées du cloître.
"""
import json
from math import atan2, cos, sin, pi, radians, exp
from pathlib import Path

ANGLE = 2 * atan2(0.051106587052345276, 0.9986932277679443)
C, S = cos(ANGLE), sin(ANGLE)


def position(x, y, z, sol):
    return [-14 + C*x - S*y, 26.96 + S*x + C*y, sol + z]


def axe(azimut, hauteur):
    # Le -Z de l'objectif pointe vers le sujet et le Y monte vers la voûte.
    a = (ANGLE + azimut - pi/2)*.5
    b = (pi/2 + hauteur)*.5
    return [cos(a)*cos(b), cos(a)*sin(b), sin(a)*sin(b), sin(a)*cos(b)]


def vue(i):
    if 1944 <= i < 2016:
        t = (i-1944)/71
        u = t + .14*t*(1-t)*(2*t-1)
        x = 34.72 - 3.18*u
        y = .25 + .47*u
        z = 1.49 + .13*u
        oeil = position(x,y,z,69.36)
        q = axe(atan2(6.48-y,21.62-x), radians(10.13 + .88*u))
        focale = 18.35
        expo = .38 + .12*u
        nom = 'ogives'
    elif 2016 <= i < 2088:
        t = (i-2016)/71
        u = t + .23*t*t*(1-t)
        x = -7.82 - 3.03*u
        y = .32 + .574/(1+exp(-13.5*(u-.525))) - .190/(1+exp(-23*(u-.84)))
        z = 1.49 + .256*u
        oeil = position(x,y,z,78.36)
        q = axe(pi - .042*(1-u), radians(2.3 - 1.52*u))
        focale = 23.8
        expo = .30 - .19*u
        nom = 'large'
    else:
        raise ValueError(i)
    return dict(frame=i,eye=oeil,rotation=q,lens=focale,expo=expo,shift_y=0,shot=nom,near=.03)


if __name__ == '__main__':
    Path(__file__).with_suffix('.json').write_text(json.dumps(
        [vue(i) for i in range(1944,2088)],ensure_ascii=False,indent=1)+'\n')


def ogives(s):
    """Plan 81–84 s. Récupérer la trame de plomb sans affaiblir le jour indirect."""
    import bpy
    from mathutils import Vector
    fen = s.objects['Lancettes • vitraux, plombs et embrasures']
    m = fen.data.materials
    idx = m.find('Lumière du jour • verre')
    if idx >= 0:
        # Même maillage de carreaux que les chapelles et même énergie hors caméra.
        vitre = bpy.data.materials['Gros Piliers • jour des cinq chapelles'].copy()
        vitre.name = 'V19 • verre des ogives'
        # Les baies regardent une portion de ciel claire. Préserver les plombs
        # et la matière du verre malgré l'exposition destinée aux pierres.
        nt = vitre.node_tree
        jour = next(n for n in nt.nodes if n.label == 'Conserver le flux indirect')
        jour.inputs[1].default_value = .74 - jour.inputs[2].default_value
        bs = nt.nodes['Principled BSDF']
        bs.inputs['Transmission Weight'].default_value = .085
        m[idx] = vitre
    for l in s.objects:
        if l.type != 'LIGHT' or not l.name.startswith('Jour • embrasure'):
            continue
        p = fen.matrix_world.inverted() @ l.matrix_world.translation
        if abs(p.y-9.4)<.15 and 23<p.x<25.2 and 2.5<p.z<3.5:
            # Une paire d'embrasures au nord accroche les chapiteaux à droite.
            l.data.color = (1, .76, .494)
            l.data.energy = 176.
            l.data.spread = radians(60)
            rayon = Vector((.30,-1,-.185))
            l.rotation_euler = (fen.matrix_world.to_3x3() @ rayon).to_track_quat('-Z','Y').to_euler()


def large(s):
    """Plan 84–87 s. Retrouver le coucher de soleil face au triplet.

    Appeler une fois sur le monde d'origine. Le disque lumineux et son
    auréole s'alignent sur la lumière rasante, y compris dans la mer.
    """
    from mathutils import Vector
    if s.world.get('v19_triplet'):
        return
    sun = s.objects['Soleil du sud-ouest']
    direction = Vector((-C, -S, .056)).normalized()
    sun.rotation_euler = (-direction).to_track_quat('-Z','Y').to_euler()
    sun.data.angle = radians(.85)
    sun.data.color = (1., .511, .21)
    sun.data.energy = 4.6
    s.objects['Réverbération • nord'].data.energy = .34
    s.world = s.world.copy()
    w = s.world
    w['v19_triplet'] = True
    g = w.node_tree
    bg = g.nodes['Background']
    tex = g.nodes['Texture Coordinate']
    old = bg.inputs['Color'].links[0].from_socket
    def connecter(socket, value):
        if hasattr(value,'is_output'):
            g.links.new(value,socket)
        else:
            socket.default_value = value
    def vmath(op,a,b,x,y):
        node = g.nodes.new('ShaderNodeVectorMath')
        node.operation = op
        node.location = x,y
        connecter(node.inputs[0],a)
        connecter(node.inputs[3 if op=='SCALE' else 1],b)
        return node.outputs[1 if op=='DISTANCE' else 0]
    # L'éclairage diffus conserve le panorama Poly Haven.
    ciel = vmath('MULTIPLY',old,(1.37,.908,.712),-240,0)
    d = vmath('DISTANCE',tex.outputs['Generated'],direction,-910,-410)
    path = g.nodes.new('ShaderNodeLightPath')
    path.location = -680,-1300
    visible = g.nodes.new('ShaderNodeMath')
    visible.operation = 'MAXIMUM'
    visible.location = -420,-1230
    for i,key in enumerate(('Is Camera Ray','Is Glossy Ray')):
        connecter(visible.inputs[i],path.outputs[key])
    rayons = (0.,0.,0.)
    for j,(a,b,col) in enumerate((
            (0.,.47,(.48,.223,.086)),
            (.001,.146,(1.48,.725,.238)),
            (0.,.042,(5.8,3.1,.97)),
            (.0060,.0072,(39.,27.,11.)))):
        n = g.nodes.new('ShaderNodeMapRange')
        n.interpolation_type = 'SMOOTHSTEP'
        n.location = -670, -270-350*j
        for k,value in enumerate((d,a,b,1.,0.)):
            connecter(n.inputs[k], value)
        anneau = vmath('SCALE',col,n.outputs[0],-420,-270-250*j)
        rayons = vmath('ADD',rayons,anneau,-180+185*j,-310-200*j)
    rayon = vmath('SCALE',rayons,visible.outputs[0],570,-720)
    connecter(bg.inputs['Color'],vmath('ADD',ciel,rayon,790,-150))
    bg.inputs['Strength'].default_value = 3.4
    bg.location = 1010,-80
    g.nodes['World Output'].location = 1260,-80
