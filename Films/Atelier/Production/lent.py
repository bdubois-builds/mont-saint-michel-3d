"""Caméras et lumière de Sous le chœur. Les positions sont exprimées en mètres."""
from math import atan2, cos, radians, sin, tan
from mathutils import Vector

DURATIONS = (10, 13, 13, 14, 15, 19)
TITLES = ("Depuis la baie", "À hauteur de pavé", "Gravir le Grand Degré",
          "Passer le seuil", "Lever les yeux", "Sous le chœur")
ANGLE = atan2(.102, .994) + .162
C, S = cos(ANGLE), sin(ANGLE)
ORIGIN = (-14 + 13.43*C + 29.4*S, 26.96 + 13.43*S - 29.4*C)


def church(x, y, z, base=80.08):
    return Vector((ORIGIN[0]+x*C-y*S, ORIGIN[1]+x*S+y*C, base+z))


def stairs(x, y, z):
    return Vector((-28.026+x*C-y*S, -8.314+x*S+y*C, z))


def blend(a, b, t):
    return a + (b-a)*t


def ease(t):
    t = min(1., max(0., t))
    return t*t*(3.-2.*t)


def dolly(t, ramp=.15):
    """Constant travel between short, smoothly accelerated ends."""
    t = max(0., min(1., t))
    if t < ramp:
        return .5*t*t/(ramp*(1.-ramp))
    if t > 1.-ramp:
        return 1.-dolly(1.-t, ramp)
    return (t-ramp*.5)/(1.-ramp)


def daylight(scene):
    """Soleil bas sur la baie et la façade ouest, lumière diffuse du ciel intégré."""
    sun = scene.objects.get('Soleil du sud-ouest')
    if sun:
        sun.rotation_euler = Vector((.924, .337, -.334)).to_track_quat('-Z','Y').to_euler()
        sun.data.energy = 4.05
        sun.data.angle = radians(.68)
        sun.data.color = (1., .731, .458)
    fill = scene.objects.get('Réverbération • nord')
    if fill:
        fill.data.energy = .32
    inside = scene.objects.get('Soleil • lumière rasante')
    if inside:
        inside.data.energy = 28.8


def inlay(scene):
    """Dans la crypte, les tuiles usées sont plus proches des dalles en valeur."""
    import bpy
    for name, target, fraction in (
        ('Barbotine dorée', (.34, .296, .238, 1.), .53),
        ('Terre rouge estampée', (.229, .172, .121, 1.), .55),
    ):
        mat = bpy.data.materials.get(name)
        if not mat or not mat.use_nodes:
            continue
        nodes = mat.node_tree.nodes
        bsdf = next((n for n in nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if not bsdf or nodes.get('Patine du pavement • film'):
            continue
        base = bsdf.inputs['Base Color']
        links = mat.node_tree.links
        src = base.links[0].from_socket if base.is_linked else None
        mix = nodes.new('ShaderNodeMixRGB')
        mix.name = 'Patine du pavement • film'
        mix.label = 'Terre et barbotine usées'
        if src:
            links.new(src, mix.inputs[1])
        else:
            mix.inputs[1].default_value = base.default_value
        mix.inputs[0].default_value = fraction
        mix.inputs[2].default_value = target
        links.new(mix.outputs[0], base)
        # Les tuiles mates gardent un reflet doux à l'incidence rasante.
        if not bsdf.inputs['Roughness'].is_linked:
            bsdf.inputs['Roughness'].default_value = .59


def prepare(scene, shot):
    if not 1 <= shot <= 6:
        raise ValueError(shot)
    daylight(scene)
    inlay(scene)
    camera = scene.camera
    camera.animation_data_clear()
    camera.data.animation_data_clear()
    if scene.animation_data:
        scene.animation_data_clear()
    camera.rotation_mode = 'XYZ'
    camera.data.type = 'PERSP'
    camera.data.sensor_fit = 'HORIZONTAL'
    camera.data.sensor_width = 36.
    camera.data.shift_x = 0.
    camera.data.shift_y = 0.
    camera.data.clip_start = .065
    camera.data.clip_end = 4000.
    camera.data.dof.use_dof = False


def pose(shot, t):
    """Position, point visé, focale, exposition et décentrement vertical."""
    t = max(0., min(1., t))
    u = dolly(t)
    if shot == 1:
        # Dérive de marée. Le village suit le même mouvement apparent qu'une prise sur rail.
        eye = Vector((-375.+8.*u, -523.-5.*u, 10.7+.31*u))
        target = Vector((-13.2+.75*u, 4., 27.8+1.2*u))
        return eye, target, 63.5+2.7*ease(t), -.115, .106
    if shot == 2:
        eye = Vector((104.44+.72*u, -64.62+2.86*u, 10.88+.57*ease(t)))
        # Passer du dessus bombé des pavés à l'ouverture au bout de la rue.
        tilt = ease((t-.13)/.78)
        target = eye + Vector((1.04+.18*tilt, 4.82, -1.77+1.72*tilt))
        return eye, target, 25.2+1.3*tilt, .17, .008
    if shot == 3:
        eye = stairs(60.17-1.29*u, -10.78-.9*u, 66.40+.12*u)
        lift = ease((t-.09)/.83)
        target = stairs(53.20, -14.94, 67.10+4.45*lift)
        return eye, target, 21.5, 1.12, .040
    if shot == 4:
        x = -39.85+7.70*u
        # Axe de l'embrasure repris de la promenade testée par le visiteur.
        y = -.918*(1-ease((x+35.09)/4.8))
        eye = church(x, y, 1.62+.035*ease(t))
        target = church(x+14.7, y+0.27, 1.94+1.52*ease(t))
        return eye, target, 25.0-2.1*ease(t), .015+.34*ease((x+37.85)/4.9), .038
    if shot == 5:
        eye = church(-5.20+1.75*u, -.28+.16*u, 2.11+.11*u)
        tilt = ease((t-.075)/.84)
        # La colonnette nord s'inscrit dans le tiers gauche avant la coupe.
        target = church(10.20-.75*tilt, .28+.35*tilt, 1.20+11.6*tilt)
        return eye, target, 21.8-2.45*tilt, .14-.16*tilt, .032
    if shot == 6:
        # Le dernier arrêt laisse quatre secondes au carton final.
        v = dolly(min(1., t*19./15.))
        eye = church(7.39+.64*v, -3.54+.40*v, 1.405+.033*v, base=71.80)
        sweep = ease(min(1., t*19./12.))
        target = church(12.91+1.44*sweep, 2.27+.14*sweep, 2.69-.27*sweep, base=71.80)
        return eye, target, 20.4-1.25*sweep, .17+.065*sweep, .021
    raise ValueError(shot)


def configure(scene, shot, t):
    cam = scene.camera
    location, focus, lens, exposure, shift = pose(shot, t)
    cam.location = location
    cam.rotation_euler = (focus-location).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens
    cam.data.shift_x = 0.
    cam.data.shift_y = shift
    scene.view_settings.exposure = exposure
