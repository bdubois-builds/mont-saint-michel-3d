"""Caméra du film de 60 secondes. Les altitudes et les distances sont en mètres."""
import json
from functools import lru_cache
from math import atan2, cos, degrees, exp, pi, radians, sin, sqrt
from pathlib import Path

from mathutils import Quaternion, Vector

DURATIONS = (14, 6, 9, 8, 7, 9, 7)
TITLES = (
    "Le tour du Mont", "Du ciel aux remparts", "La Grande Rue",
    "Dans l’auberge", "Du fournil à la rue", "Le portail et la nef",
    "Les voûtes du chœur",
)
# Repère du chœur, identique à scripts/repere.py et scripts/espace.py.
CHURCH_ANGLE = atan2(.102, .994) + .162
U, V = cos(CHURCH_ANGLE), sin(CHURCH_ANGLE)
CHURCH_X = -14. + 13.43*U + 29.4*V
CHURCH_Y = 26.96 + 13.43*V - 29.4*U
CHURCH_Z = 80.08
WEST_DOOR_Y = -.918

def clamp(x, lo=0., hi=1.):
    return min(hi, max(lo, x))

def ease(x):
    x = clamp(x)
    return x*x*(3-2*x)

def mix(a, b, t):
    return a*(1-t) + b*t

def church(x, y, z):
    return Vector((CHURCH_X+x*U-y*V, CHURCH_Y+x*V+y*U, CHURCH_Z+z))

@lru_cache(maxsize=1)
def rails():
    source = Path(__file__).with_name("drone_rails.json")
    return {int(k): [Vector(p) for p in v] for k,v in json.loads(source.read_text()).items()}

def sample(line, t):
    """Interpolation cubique entre échantillons équidistants."""
    t = clamp(t)*(len(line)-1)
    i = min(int(t), len(line)-2)
    u = t-i
    a,b,c,d = (line[min(len(line)-1,max(0,j))] for j in (i-1,i,i+1,i+2))
    return b+.5*u*(c-a+u*(2*a-5*b+4*c-d+u*(3*b-3*c+d-a)))

def tangent(line, t, opening):
    return (sample(line,t+opening)-sample(line,t-opening)).normalized()

def orbit(t):
    # La distance varie pendant la boucle, l’azimut parcourt exactement 2 pi.
    phase = 2*pi*t
    a = radians(-47.) + phase
    r = 442.-31*sin(phase-.46)
    return Vector((8+r*cos(a), 2+r*sin(a), 116+42*sin(phase+.1)))

def configuration(shot, time):
    t = clamp(time)
    if shot == 1:
        pos = orbit(t)
        angle = 2*pi*t
        focus = Vector((2,9,58+5*sin(angle-.7)))
        focus.z += 3*cos(angle)
        lens = 32.5+2.5*sin(angle+.4)
        roll = -2.2-1.2*sin(angle)
        return pos,focus-pos,lens,roll,-.23
    if shot == 2:
        start = orbit(1.)
        end = Vector((123,-170,59))
        flight = .48*t+.52*ease(t)
        pos = start.lerp(end,flight)
        pos.z += 18*sin(pi*t)
        focus = Vector((3,9,58)).lerp(Vector((51,-110,13)),ease(t/.84))
        zoom = ease((t-.05)/.85)
        return pos,focus-pos,32.5+68*zoom, -2.+6*sin(pi*t),-.19
    if shot in (3,4,5):
        line = rails()[shot]
        # Les mouvements ralentissent vers le fond de l’auberge et quittent le fournil en accélérant.
        if shot == 3:
            u = t
            window=.035
        elif shot == 4:
            u = 1-(1-t)**1.47
            window=.085
        else:
            u = .60*t+.40*t*t
            window=.065
        pos = sample(line,u)
        front = tangent(line,u+.012,window)
        behind = tangent(line,u-.021,window)
        ahead = tangent(line,u+.027,window)
        bend = atan2(behind.x*ahead.y-behind.y*ahead.x,behind.x*ahead.x+behind.y*ahead.y)
        roll = clamp(-degrees(bend)*.31,-10.,10.)
        front.z += {3:.02,4:.025,5:.015}[shot]
        if shot == 4:
            # On termine la diagonale entre les tables en regardant dans la salle.
            hand = Vector((.897759,-.440487,.038))
            cross = Vector((-.440487,-.897759,0))
            front = front.lerp((hand-.37*cross).normalized(),ease((u-.63)/.31))
        if shot == 5:
            # Le début découvre la table de travail avant de tourner vers l’ouverture.
            hand = Vector((.999063,.04329,-.03))
            side = Vector((-.04329,.999063,0))
            front = (hand+.62*side).normalized().lerp(front,ease(u/.23))
        lens = (20.5-2.*sin(pi*t)) if shot==3 else (18.2 if shot==4 else 18.)
        exposure = {3:.12,4:mix(.11,1.13,ease((u-.38)/.24)),5:mix(1.15,.09,ease((u-.20)/.13))}[shot]
        return pos,front,lens,roll,exposure
    if shot == 6:
        x = mix(-59.8,-5.4,t+.065*sin(2*pi*t))
        y = WEST_DOOR_Y*(1-ease((x+35.)/6.))
        floor = -.108+.106*ease((x+54.)/21.)-.81*(1-ease((x+58.94)/3.54))+.53*ease((x+13.37)/1.92)
        pos = church(x, y, floor+1.48+.14*sin(2*pi*t))
        az = CHURCH_ANGLE+radians(1.2)*exp(-((x+32)/4.6)**2)
        pitch = radians(1.8+8.1*ease((x+36.)/14.)+3.6*ease((x+13.)/10.))
        dirn = Vector((cos(az)*cos(pitch),sin(az)*cos(pitch),sin(pitch)))
        return pos,dirn,24.-5.7*ease((x+37.)/23.),2.5*sin(2*pi*t),mix(-.12,.32,ease((x+40.)/7.))
    if shot == 7:
        nonlinear = .75*ease(t)+.25*t
        pos = church(mix(-5.4,-2.28,nonlinear),.045*sin(pi*t),mix(2.27,4.75,nonlinear))
        # L’inclinaison finale laisse entrer l’éventail d’ogives dans le champ.
        pitch = radians(13.+32.*ease((t-.03)/.90))
        az = CHURCH_ANGLE+radians(1.05)*sin(pi*t)
        dirn = Vector((cos(az)*cos(pitch),sin(az)*cos(pitch),sin(pitch)))
        return pos,dirn,18.8+5.4*ease(t),1.3*sin(pi*t),.20+.08*ease(t)
    raise ValueError(f"Plan drone inconnu : {shot}")

def prepare(scene, shot):
    """Conserve les textures de la maquette et accorde la lumière aux plans du vol."""
    if scene.animation_data: scene.animation_data_clear()
    cam = scene.camera
    if cam.animation_data: cam.animation_data_clear()
    if cam.data.animation_data: cam.data.animation_data_clear()
    cam.data.type = 'PERSP'
    cam.data.sensor_fit = 'HORIZONTAL'
    cam.data.sensor_width = 36.
    cam.data.clip_start = .024
    cam.data.clip_end = 70000.
    cam.data.shift_x = cam.data.shift_y = 0.
    cam.data.dof.use_dof = False
    sun = scene.objects.get('Soleil du sud-ouest')
    if sun:
        sun.rotation_euler = Vector((.88,.34,-.35)).to_track_quat('-Z','Y').to_euler()
        sun.data.energy = 4.3
        sun.data.color = (1.,.79,.555)
        sun.data.angle = .016
    diffuse = scene.objects.get('Réverbération • nord')
    if diffuse: diffuse.data.energy=.32
    windows = scene.objects.get('Soleil • lumière rasante')
    if windows: windows.data.energy=29.5

def configure(scene, shot, t):
    pos, direction, lens, roll, exposure = configuration(shot,t)
    cam = scene.camera
    cam.location = pos
    orientation = direction.to_track_quat('-Z','Y') @ Quaternion((0.,0.,1.),radians(roll))
    cam.rotation_mode='XYZ'
    cam.rotation_euler = orientation.to_euler()
    cam.data.lens = lens
    scene.view_settings.exposure = exposure
