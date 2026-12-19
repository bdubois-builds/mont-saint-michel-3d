"""Logis Tiphaine • évocation intérieure d’après les vues du musée.

Documents visuels du fonds Traverse, par-zone/village/grande-rue/commons,
village-grande-rue_124, 125, 130, 131 (chambre) et 132 (mobilier du cabinet).
Références d’armures 127 à 129. Aucun pixel des photos n’est incorporé.
Dimensions, revers hors champ, lumière et liaison des salles interprétés.
"""
import random
from math import sin, cos, pi
import bpy
import bmesh
from mathutils import Vector


def construire(s, coll):
    rng = random.Random(1417)
    rand = rng.uniform
    parts = {}
    palette = {}
    geo = []
    colors = []

    def mat(name, tone, rough=.65, bump=.002, metal=0., grain=(1, 1, 1), scale=4., variation=.3):
        # All colours are specified in sRGB. Physical coordinates stay in metres.
        m = bpy.data.materials.new('Tiphaine • ' + name)
        m.use_nodes = True
        nt = m.node_tree
        bs = nt.nodes.get('Principled BSDF')
        bs.inputs['Roughness'].default_value = rough
        bs.inputs['Metallic'].default_value = metal
        col = tuple((int(tone[i:i+2], 16)/255)**2.2 for i in [0, 2, 4])
        m.diffuse_color = (*col, 1)
        def node(kind, x, y):
            n = nt.nodes.new('ShaderNode' + kind)
            n.location = x, y
            return n
        pos = node('NewGeometry', -1170, 0)
        coord = node('VectorMath', -970, 0)
        coord.operation = 'MULTIPLY'
        coord.inputs[1].default_value = grain
        nt.links.new(pos.outputs['Position'], coord.inputs[0])
        for fine in [False, True]:
            noise = node('TexNoise', -760, -360 if fine else 150)
            noise.inputs['Scale'].default_value = scale * (14 if fine else 1)
            noise.inputs['Detail'].default_value = 6
            noise.inputs['Roughness'].default_value = .71
            nt.links.new(coord.outputs[0], noise.inputs['Vector'])
            if fine:
                b = node('Bump', -310, -360)
                b.inputs['Strength'].default_value = .48
                b.inputs['Distance'].default_value = bump
                nt.links.new(noise.outputs[0], b.inputs['Height'])
                nt.links.new(b.outputs['Normal'], bs.inputs['Normal'])
            else:
                c = node('ValToRGB', -470, 120)
                for e, t in zip(c.color_ramp.elements, (-1, 1)):
                    e.position = .5 + .22*t
                    e.color = (*[v*(1 + variation*t) for v in col], 1)
                nt.links.new(noise.outputs[0], c.inputs['Fac'])
                nt.links.new(c.outputs[0], bs.inputs['Base Color'])
        palette[name] = m
        return name

    stone = [mat('Granit '+str(i), tone, .84, .009, grain=(1, 1, 1.7), variation=.51)
             for i, tone in enumerate(['A29279', 'B3A48E', 'A89986', '8A8074', 'A59883', 'BEAE99'])]
    joint = mat('Mortier', '766B5A', .91, .004)
    tiles = [mat('Dalle '+str(i), c, .56, .0035, variation=.37)
             for i, c in enumerate(['4C443D', '544B43', '675C50', '4F4843', '61584E'])]
    oak = mat('Chêne', '4E2F20', .39, .001, grain=(12, 12, 1), variation=.62)
    dark = mat('Boiserie', '301B13', .44, .0013, grain=(12, 12, 1), variation=.6)
    beam = mat('Charpente fumée', '543724', .65, .003, grain=(1, 2, 11), variation=.65)
    light = mat('Chêne ciré', '70432D', .38, .0011, grain=(9, 7, 1), variation=.48)
    iron = mat('Fer noir', '413C32', .51, .002, .69)
    steel = mat('Fer poli', '8C8981', .35, .001, .83, variation=.48)
    brass = mat('Bronze', 'B48944', .34, .001, .76)
    black = mat('Suie', '1E1816', .9)
    velvet = mat('Velours', 'AF3029', .92, .0006, scale=12)
    gold = mat('Brocart', 'EAC28B', .75, .0006, .09, scale=12)
    linen = mat('Lin', 'C9BDA7', .9, .0008, scale=12)
    tapestry = mat('Tenture', '914723', .9, .0008, scale=9)
    glaze = mat('Grès', '82643C', .26, .0009)

    def group(label, bevel=0):
        nonlocal geo, colors
        geo, colors = [], []
        parts[label] = (geo, colors, bevel)

    def shape(m, pts, faces):
        base = len(geo)
        geo.extend(pts)
        colors.extend((m, tuple(i+base for i in f)) for f in faces)

    def rings(m, sections, close=True):
        n = len(sections[0])
        p = [q for r in sections for q in r]
        f = [tuple(range(n)), tuple(range(len(p)-n, len(p)))] if close else []
        for j in range(0, len(p) - n, n):
            f.extend((j+i, j+(i+1)%n, j+(i+1)%n+n, j+i+n) for i in range(n))
        shape(m, p, f)

    def panel(m, points, a, b, side=False):
        rings(m, [[(y, x, z) if side else (x, y, z) for x, z in points] for y in (a, b)])

    def box(m, x, y, z, w, d, h, rough=0, turn=0):
        def v(i, j, k):
            u = i*w*.5 + (rand(-rough, rough) if rough else 0)
            t = j*d*.5 + (rand(-rough, rough) if rough else 0)
            return x+u*cos(turn)-t*sin(turn), y+u*sin(turn)+t*cos(turn), z+k*h*.5 + (rand(-rough,rough) if rough else 0)
        rings(m, [[v(i,j,k) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]] for k in [-1,1]])

    def rod(m, a, b, r=.01, n=8, taper=None):
        a, b = Vector(a), Vector(b)
        t = (b-a).normalized()
        u = t.orthogonal().normalized()
        v = t.cross(u)
        rings(m, [[p+(u*cos(2*pi*i/n)+v*sin(2*pi*i/n))*width for i in range(n)]
                  for p,width in [(a,r),(b,taper if taper is not None else r)]])

    def lathe(m, x, y, profile, ratio=1, n=24):
        rings(m, [[(x + r*cos(2*pi*j/n), y + ratio*r*sin(2*pi*j/n), z)
                   for j in range(n)] for z,r in profile])

    def ball(m, x, y, z, r, ratio=1, height=1):
        lathe(m, x, y, [(z+r*height*sin(i*.38),r*cos(i*.38)) for i in range(-4,5)], ratio, 14)

    # Masonry courses have varied lengths, staggered corners and small differences of relief.
    # a,b run along the wall, offset points into the wall, from the room.
    group('Maçonneries et joints', .012)
    def wall(a,b,offset,z0=0,z1=3.39,side=False,sign=1):
        def block(m, u, v, z, w, d, h, rough=0):
            if side:
                box(m, v, u, z, d, w, h, rough)
            else:
                box(m, u, v, z, w, d, h, rough)
        block(joint,(a+b)/2,offset+sign*.227,(z0+z1)/2,b-a,.4,z1-z0)
        rows = max(1,round((z1-z0)/.204))
        for j in range(rows):
            h = (z1-z0)/rows
            x = a
            while x < b-.005:
                width = rand(.25,.51)
                if b-x-width < .167:
                    width = b-x
                count = 2 if rng.random()<.17 and h>.165 else 1
                for layer in range(count):
                    block(rng.choice(stone), x+width/2, offset+sign*rand(.034,.067),
                          z0+h*(j+(layer+.5)/count),width-.019,.118,h/count-rand(.013,.025),.012)
                x += width
    def arch(c,r,spring,plane,side,d,outer,height):
        # True through-opening with radial voussoirs and a masonry spandrel.
        for i in range(19):
            a, b = pi*i/19, pi*(i+1)/19
            def polar(t,R):
                return (c+R*cos(t),spring+R*sin(t))
            R = r + outer + (.034 if i==9 else 0.)
            p, q = polar(a,R), polar(b,R)
            panel(rng.choice(stone), [polar(a+.005,r),polar(b-.005,r),q,p],
                  plane-.036, plane+d, side)
            panel(rng.choice(stone), [p,q,(q[0],height),(p[0],height)],
                  plane, plane+d, side)
        for sign in (-1,1):
            for j in range(7):
                w = outer
                x = c+sign*r
                z = spring*j/7
                panel(stone[(j+3)%6],[(x,z),(x+sign*w,z),(x+sign*w,z+spring/7-.004),(x,z+spring/7-.004)],
                      plane-.025,plane+d,side)
    wall(-3.04,3.04,-1.12,sign=-1)
    wall(-1.16,5.02,-2.9,side=True,sign=-1)
    wall(-2.94,1.55,4.95)
    wall(2.81,2.98,4.95)
    arch(2.18,.46,1.86,4.95,False,.43,.17,3.39)
    wall(-1.16,1.20,2.9,side=True)
    wall(1.20,2.12,2.9,0,.85,True)
    wall(1.20,2.12,2.9,2.00,3.39,True)
    wall(1.20,2.12,3.18,.85,2.,True)
    wall(2.12,2.49,2.9,side=True)
    wall(2.49,4.27,2.9,0,.93,True)
    wall(4.27,4.98,2.9,side=True)
    arch(3.38,.67,2.19,2.9,True,.50,.22,3.39)
    box(stone[5],3.07,3.38,.94,.62,1.65,.09)
    box(stone[4],3.1,1.66,.86,.58,.96,.09)
    # Pointed niche
    for k in [-1,1]:
        box(stone[2],3.,1.66+k*.39,1.21,.30,.15,.68)
        curve = [(1.66+k*.317*cos(i*pi/20),1.55+.425*(1-cos(i*pi/20))**.54) for i in range(11)]
        panel(stone[1],curve+[(1.66,2.01),(1.66+k*.463,2.01),(1.66+k*.463,1.55)],2.85,3.15,True)
    wall(-1.92,1.55,5.38,sign=-1)
    wall(2.81,2.96,5.38,sign=-1)
    wall(5.35,9.36,-1.85,side=True,sign=-1)
    wall(5.35,6.54,2.9,side=True)
    wall(8.16,9.35,2.9,side=True)
    wall(6.54,8.16,2.9,0,.97,True)
    arch(7.35,.62,2.12,2.9,True,.5,.19,3.39)
    box(stone[5],3.11,7.35,.97,.66,1.50,.095)
    box(joint,.52,9.4,1.69,4.84,.3,3.4)
    box(tapestry,.52,9.235,1.63,4.84,.034,3.26)
    group('Sols en dalles et planchers', .004)
    box(joint,0,4.07,-.115,6.37,10.82,.16)
    for j in range(-3,14):
        x = -3.02
        while x < 2.98:
            w = rand(.53,.92)
            box(rng.choice(tiles),x+w/2,.41*j+.174,-.034,w-.005,.406,.068)
            x += w
    for j in range(18):
        box(beam,-1.78+.27*j,7.5,-.031,.269,4.25,.062)
    box(stone[2],2.18,5.17,.002,1.02,.58,.026)
    group('Plafond et solives', .006)
    for j in range(-7,53):
        box(beam,0,j*.18,3.36,6.03,.179,.13)
    for j in range(-3,24):
        box(beam,0,.12+j*.39,3.22,6.03,.113,.175)
    for y in [1.03,4.44,8.27]:
        box(beam,0,y,3.034,6.09,.23,.243)
        for x in ([2.78,-2.78] if y<5 else [2.78,-1.73]):
            box(stone[2],x,y,2.84,.35,.26,.16)
            box(stone[0],x,y,2.735,.26,.24,.09)
    group('Croisées et porte de communication', .003)
    for c,r,h,sill in [(3.38,.67,2.19,.98),(7.35,.62,2.12,1.0)]:
        for k in [-1,1]:
            box(oak,3.36,c+k*(r-.12),sill+.74,.10,.24,1.48)
            box(oak,3.36,c+k*(r-.245),sill+.67,.05,.04,1.38)
        panel(beam,[(c-r,sill+1.34),(c+r,sill+1.34),(c+r,3.06),(c-r,3.06)],3.31,3.41,True)
        box(dark,3.34,c,sill+.68,.07,.05,1.39)
        for j in range(4):
            box(iron,3.35,c,sill+j*.335,.03,2*r,.023)
    for i in range(8):
        box(oak,1.785,5.38+.11*i,1.0,.07,.109,2.)
    for z in [.27,1.48]:
        box(iron,1.83,5.82,z,.031,.87,.056)
    ball(brass,1.87,6.12,.88,.046)


    # Brocade appliqués sit directly on the fabric. The same pattern, reduced,
    # is used on the stretched hanging in the second room.
    def lily(m,x,y,z,r,flat=False,side=False):
        def pos(u,v):
            if side:
                return (x,y+r*u,z+r*v)
            return (x+r*u,y+r*v,quilt(x+r*u,y+r*v)+.003) if flat else (x+r*u,y,z+r*v)
        half = [(0,1),(.24,.62),(.21,.37),(.06,-.22),(.18,.03),(.39,.39),
                (.63,.4),(.85,.18),(.82,-.12),(.61,-.31),(.56,-.10),(.42,-.06),
                (.27,-.22),(.19,-.36),(.39,-.36),(.39,-.49),(.18,-.49),
                (.32,-.67),(.55,-.58),(.45,-.78),(.23,-.82),(.10,-.64),(0,-1)]
        p = half + [(-u,v) for u,v in half[-2:0:-1]]
        shape(m,[pos(u,v) for u,v in p],[tuple(range(len(p)))])
    def quilt(x,y):
        u = (x-.06)/.772
        v = (y-3.466)/1.117
        fold = .004*sin(19*x+2*cos(6*y)) + .003*cos(15*y-3*sin(6*x))
        return .834 - .125*(u**16+v**18) - .018*(u*u + v*v) + fold

    group('Velours semé de lys')
    # Soft crown and turned-under edges. The appliqués follow the same surface.
    nx,ny=60,89
    cloth = []
    for j in range(ny+1):
        y = 3.466 + 1.117*(2*j/ny-1)
        for i in range(nx+1):
            x = .06+.772*(2*i/nx-1)
            cloth.append((x,y,quilt(x,y)))
    faces=[]
    for j in range(ny):
        for i in range(nx):
            f=j*(nx+1)+i
            faces.append((f,f+1,f+nx+2,f+nx+1))
    shape(velvet,cloth,faces)
    for strip in [cloth[:nx+1],cloth[-nx-1:],cloth[::nx+1],cloth[nx::nx+1]]:
        for p,q in zip(strip,strip[1:]):
            shape(velvet,[p,q,(q[0],q[1],.582),(p[0],p[1],.582)],[(0,1,2,3)])
            rod(gold,p,q,.005)
    for row in range(12):
        for col in range(8):
            x = -.586+col*.177+.083*(row%2)
            y = 2.44+row*.18
            lily(gold,x,y,.799,.091,True)
    for j in range(9):
        x = -.67+.184*j
        for y in (2.29,4.63):
            points = [(x-.092,2.75),(x+.092,2.75),(x+.092,2.55),(x,2.491),(x-.092,2.55)]
            panel(velvet,points,y,y+.015)
            lily(gold,x,y-.002,2.617,.101)
            lily(gold,x,y+.017,2.617,.101)
    for k in [-1,1]:
        x = .06 + k*.824
        for j in range(13):
            y = 2.38+.18*j
            lily(gold,x-.002,y,2.617,.101,side=True)
            lily(gold,x+.016,y,2.617,.101,side=True)
            panel(velvet,[(y-.09,2.75),(y+.09,2.75),(y+.09,2.55),(y,2.491),(y-.09,2.55)],x,x+.014,True)
    for j in range(13):
        for i in range(17):
            x = -1.79+i*.278+(j%2)*.139
            for m,z,r in [(dark,.18+j*.245,.042),(brass,.18+j*.245+.096,.012)]:
                lily(m,x,9.216,z,r)
    group('Baldaquin et chevet sculptés', .003)
    box(dark,.06,3.49,.408,1.61,2.33,.175)
    box(linen,.06,3.49,.595,1.512,2.246,.20)
    box(velvet,.06,3.466,.636,1.51,2.16,.114)
    box(velvet,.06,3.46,2.75,1.58,2.285,.031)
    # turnings and twisted columns
    for x in [-.735,.855]:
        box(dark,x,3.48,2.82,.102,2.47,.16)
        box(oak,x,3.48,.481,.102,2.4,.24)
        for y in [2.327,4.628]:
            lathe(oak,x,y,[(0,.079),(.025,.086),(.08,.055),(.15,.086),(.204,.054),
                            (.236,.071),(.29,.053),(.65,.051),(.7,.062),(.72,.036),
                            (2.48,.036),(2.52,.067),(2.544,.057),(2.57,.084),(2.72,.065)])
            for k in [-1,1]:
                sections = []
                for j in range(220):
                    a = j*2*pi/16
                    t = .713 + j*.0081
                    sections.append([(x+k*.031*cos(a)+.023*cos(i*pi/4),
                                      y+k*.031*sin(a)+.023*sin(i*pi/4), t) for i in range(8)])
                rings(oak,sections)
            for z in [.24,.653,2.546,2.69]:
                lathe(light,x,y,[(z-.008,.071),(z,.074),(z+.008,.071)])
    for y in [2.327,4.628]:
        box(oak,.06,y,2.811,1.78,.11,.156)
        box(light,.06,y,2.90,1.836,.151,.04)
        box(light,.06,y,2.72,1.8,.126,.026)
    def rosette(x,y,z,r,m=light):
        for j in range(7):
            a = j*2*pi/7
            ball(m,x+r*.584*sin(a),y,z+r*.584*cos(a),r*.29,.35)
        ball(brass,x,y-.01,z,r*.23,.5)
    def scroll(x,y,z,r,k):
        p = None
        for j in range(29):
            a = pi*j/16
            t = r*(1-j/39)
            q = (x+k*t*cos(a),y,z+t*sin(a))
            if p:
                rod(light,p,q,r*.11)
            p = q
        ball(oak,x,y,z,.28*r,.5)
    for j in range(9):
        rosette(-.67+j*.184,2.254,2.809,.073)
    for y,h in [(2.327,.644),(4.628,1.388)]:
        box(oak,.06,y,(h+.306)/2,1.56,.094,h-.306)
        for z in [.318,h]:
            box(light,.06,y,z,1.58,.128,.046)
            box(dark,.06,y,z-.031,1.56,.109,.018)
        for j in range(5):
            rosette(-.552+.306*j,y-.069,h-.17,.109)
    for k in [-1,1]:
        for j in range(3):
            scroll(.06 + k*(.129+.212*j),4.61,1.517-.039*j,.148-.023*j,k)
        for j in range(3):
            scroll(.06+k*(.171+.218*j),2.26,.478,.102,k)
    rosette(.06,4.604,1.593,.142)
    group('Oreillers et passementerie')
    ball(linen,.06,4.366,.797,.659,.321,.151)
    ball(velvet,.06,4.199,.824,.292,.484,.315)
    for j in range(9):
        x = -.67+j*.184
        for k in [-1,1]:
            rod(gold,(x+k*.09,2.286,2.55),(x,2.286,2.49),.005)
        rod(gold,(x,2.286,2.49),(x,2.286,2.454),.005,8,.013)

    # Linenfold panels and carved doors.
    group('Armoires, buffet et coffre', .003)
    def panelwood(x,y,z,w,h):
        box(oak,x,y,z,w,.074,h)
        for depth,frac,m in [(.045,.88,light),(.054,.83,dark),(.062,.76,oak)]:
            box(m,x,y-depth,z,w*frac,.012,h*frac)
        for j in range(5):
            u=x+w*(j-2)*.128
            rod(light,(u,y-.071,z-.288*h),(u,y-.071,z+.288*h),w*.035)
            for k in [-1,1]:
                rod(light,(u,y-.071,z+k*.208*h),(u+w*.041,y-.071,z+k*.312*h),w*.037,7,.004)
        for k in [-1,1]:
            box(light,x+k*w*.468,y-.05,z,.019,.028,h-.014)
            box(light,x,y-.05,z+k*h*.469,w,.028,.022)
        ball(brass,x+w*.366,y-.073,z,.019)
    def wardrobe(x,y,w,h,d,rows,cols,crest=False):
        box(dark,x,y+d/2,h/2+.04,w,d,h-.09)
        for z in [.071,h+.013,h-.052]:
            box(oak,x,y+d/2,z,w+.103,d+.13,.054)
        for z in [.106,h-.02,h-.09]:
            box(light,x,y+d/2,z,w+.041,d+.075,.013)
        for j in range(rows):
            for i in range(cols):
                width = (w-.063)/cols
                height = (h-.23)/rows
                a = x+(i-(cols-1)/2)*width
                b = .122+(j+.5)*height
                panelwood(a,y-.049,b,width-.02,height-.033)
                if j or rows==1:
                    rosette(a,y-.14,b,.142*min(1,width/.44))
        if crest:
            box(oak,x,y+.3,h+.317,w-.117,.067,.573)
            for k in [-1,1]:
                u = x+k*(w/2-.07)
                lathe(light,u,y+.29,[(h,.039),(h+.58,.039),(h+.596,.061),(h+.81,.006)])
                scroll(x+.215*k,y+.234,h+.359,.196,k)
            box(light,x,y+.28,h+.593,w,.13,.044)
            rosette(x,y+.213,h+.323,.133)
    wardrobe(-1.974,4.122,.956,2.083,.674,2,1)
    wardrobe(-.955,8.49,1.43,1.596,.636,2,2,True)
    wardrobe(1.768,8.422,1.777,2.13,.682,3,2)
    box(dark,2.486,3.471,.362,.647,1.375,.662)
    for z in [.082,.688]:
        box(oak,2.476,3.471,z,.71,1.426,.066)
    for j in range(17):
        u = 2.869+.075*j
        rod(oak,(2.159,u,.134),(2.159,u,.59),.028)
    for y in [2.99,3.98]:
        box(iron,2.474,y,.721,.665,.038,.013)
        box(iron,2.143,y,.537,.021,.038,.389)
        for z in [.404,.55,.682]:
            ball(brass,2.124,y,z,.013)
    box(iron,2.115,3.471,.574,.036,.137,.178)
    box(brass,2.086,3.471,.552,.037,.073,.076)
    for x,y,w,h in [(1.207,4.510,.532,1.099),(.326,8.381,.725,1.489)]:
        for k in [-1,1]:
            for j in [-1,1]:
                lathe(oak,x+k*w*.415,y+j*w*.382,
                      [(0,.039),(.055,.042),(.084,.025),(.305,.039),(.441,.039),
                       (.643,.028),(.698,.043),(.725,.027),(.735 if j<0 else h,.029)])
            rod(oak,(x+k*w*.415,y-w*.38,.71),(x+k*w*.415,y+w*.382,.71),.039)
            ball(light,x+k*w*.415,y+w*.382,h,.043)
        box(oak,x,y,.452,w,.9*w,.069)
        panelwood(x,y+.384*w,(h+.764)/2,w*.8,h-.812)
        box(light,x,y-.317*w,.291,w*.857,.056,.082)
    box(velvet,1.584,4.89,1.831,.217,.025,1.688)
    box(gold,1.48,4.869,1.831,.036,.022,1.688)
    rod(brass,(1.398,4.85,2.683),(1.702,4.85,2.683),.017)


    group('Heaumes, plastrons et gantelets')
    def armour(x,y,raised):
        h = raised
        box(dark,x,y,h/2,.56,.528,h)
        box(oak,x,y,h-.021,.59,.55,.053)
        def armourpiece(dx, dy, points, ratio=1., material=steel):
            lathe(material,x+dx,y+dy,[(z+h,r) for z,r in points],ratio)
        for k in [-1,1]:
            u = k*.091
            armourpiece(u,-.049,[(0,.068),(.035,.071),(.084,.062),(.106,.052)],1.82)
            armourpiece(u,0,[(.071,.062),(.119,.051),(.227,.049),(.367,.071),(.437,.059)],1.22)
            armourpiece(u,0,[(.505,.068),(.693,.083),(.856,.092)],1.13)
            ball(steel,x+u,y-.025,.472+h,.078,1.052,.97)
            armourpiece(u,0,[(.415,.072),(.428,.075),(.443,.071)],1.19,iron)
            armourpiece(u,0,[(.50,.071),(.522,.075),(.531,.071)],1.17,iron)
            rod(brass,(x+u,y-.081,.445+h),(x+u,y-.081,.498+h),.005)
        armourpiece(0,0,[(.748,.205),(.973,.171),(1.026,.159)],.76,velvet)
        for k in [-1,1]:
            for i in range(4):
                armourpiece(k*.124,-.039,[(.763+i*.046,.101-i*.005),
                               (.785+i*.046,.099-i*.005),(.836+i*.046,.096-i*.005)],1.26)
        armourpiece(0,0,[(.936,.196),(1.011,.174),(1.138,.205),
                          (1.248,.239),(1.339,.227),(1.428,.147),(1.449,.095)],.788)
        armourpiece(0,0,[(.981,.192),(1.028,.187)],.816,iron)
        box(brass,x,y-.162,1.004+h,.067,.018,.049)
        for k in [-1,1]:
            rod(brass,(x,y-.199,1.239+h),(x+k*.163,y-.122,1.337+h),.005)
            for i in range(4):
                z = 1.235+i*.045
                radius = .097-i*.005
                armourpiece(k*.219,0,[(z,radius),(z+.008,radius+.003),(z+.073,radius-.02)])
            u=k*.259
            armourpiece(u,0,[(1.041,.061),(1.191,.067),(1.267,.09)])
            ball(steel,x+u,y,1.052+h,.082)
            rod(steel,(x+u,y-.01,1.032+h),(x+k*.239,y-.129,.841+h),.069,16,.043)
            rod(brass,(x+k*.241,y-.109,.875+h),(x+k*.237,y-.122,.855+h),.059,16)
            ball(iron,x+k*.237,y-.145,.793+h,.055,1.064,1.158)
            for j in range(4):
                u = k*(.205+.019*j)
                rod(steel,(x+u,y-.186,.827+h),(x+u,y-.204,.777+h),.012)
                rod(steel,(x+u,y-.204,.777+h),(x+u,y-.181,.749+h),.011)
        armourpiece(0,0,[(1.36,.169),(1.425,.112),(1.462,.105)],.969)
        armourpiece(0,0,[(1.442,.099),(1.493,.109),(1.573,.113),(1.63,.098),
                          (1.677,.06),(1.707,.009)],1.144)
        armourpiece(0,-.035,[(1.448,.069),(1.504,.109),(1.552,.118),
                             (1.559,.117)],1.079)
        for k in [-1,1]:
            rod(black,(x+k*.007,y-.159,1.541+h),(x+k*.083,y-.127,1.537+h),.009)
            for j in range(3):
                rod(iron,(x+k*.012,y-.152,1.481+.015*j+h),
                    (x+k*.071,y-.131,1.491+.015*j+h),.004)
        rod(brass,(x,y-.154,1.481+h),(x,y-.157,1.564+h),.004)
    armour(-1.104,4.454,.092)
    armour(-2.419,3.183,.163)

    group('Cheminée, corbeaux et chenets',.008)
    box(stone[3],-2.536,1.674,.057,.806,2.476,.12)
    box(stone[2],-2.595,1.674,2.218,.834,2.714,.478)
    box(stone[0],-2.603,1.674,2.49,.918,2.831,.113)
    box(stone[4],-2.675,1.674,2.967,.631,2.527,.867)
    for y in [.572,2.782]:
        for j in range(7):
            box(stone[j%6],-2.747,y,.218+.21*j,.409,.285,.207)
        for j in range(4):
            w = .414 + j*.091
            box(stone[(j+2)%6],-2.971+w/2,y,1.639+.10*j,w,.32,.102)
    for y in [1.,2.168]:
        lathe(iron,-2.358,y,[(.116,.076),(.146,.063),(.18,.026),(.334,.022),
                            (.372,.044),(.413,.026),(.444,.057),(.475,.043)])
        rod(iron,(-2.36,y,.207),(-2.79,y,.207),.024)
        rod(iron,(-2.79,y,.207),(-2.79,y,.12),.023)
    for j in range(7):
        rod(iron,(-2.371-.061*j,.978,.214),(-2.371-.061*j,2.19,.214),.013)
    for x,y,z in [(-2.518,1.127,.295),(-2.641,1.012,.289),(-2.563,1.197,.398)]:
        rod(black,(x,y,z),(x+.026,y+.812,z-.004),.064,10,.057)

    group('Bois polychrome du foyer')
    # Small carved and painted figure, its silhouette legible in reference 125.
    red = mat('Polychromie ancienne','833927',.76,.0012,scale=7,variation=.67)
    ochre = mat('Bois peint','986545',.77,.0014,scale=6,variation=.46)
    x,y=-2.714,2.00
    lathe(oak,x,y,[(.12,.164),(.155,.177),(.17,.168),(.217,.149)],1.14)
    folds=[]
    for z,r in [(.21,.154),(.26,.144),(.51,.123),(.68,.116),(.817,.102),(.931,.136),(1.022,.149),(1.083,.077)]:
        ring=[]
        for j in range(96):
            a = j*pi/48
            w = r+.009*sin(11*a+5*z)+.004*sin(19*a-3*z)
            ring.append((x+w*.773*cos(a),y+w*sin(a),z+.009*sin(5*a)))
        folds.append(ring)
    rings(red,folds)
    for k in [-1,1]:
        rod(red,(x,y+k*.115,1.017),(x+.032,y+.157*k,.831),.064,12,.054)
        rod(red,(x+.032,y+.157*k,.831),(x+.117,y+k*.164,.817+k*.052),.059,12,.05)
        ball(ochre,x+.142,y+k*.164,.827+k*.052,.035,.897,1.24)
        ball(ochre,x+.079,y+k*.058,.231,.059,.614,.695)
    for i in range(3):
        for j in range(14):
            def sash(t):
                return (x+.095+.011*cos(pi*(t-.5)), y+.258*(t-.5),
                        .722+.213*t*t+.059*i)
            rod(brass if i==2 else red,sash(j/14),sash((j+1)/14),.006 if i==2 else .014)
    ball(oak,x,y,1.121,.102,.916,1.25)
    ball(ochre,x+.064,y,1.122,.076,.832,1.138)
    ball(ochre,x+.137,y,1.115,.012,.758,1.502)
    ball(light,x+.101,y,1.066,.045,1.268,1.467)
    for k in [-1,1]:
        rod(dark,(x+.135,y+.012*k,1.136),(x+.124,y+.042*k,1.138),.003)
        for j in range(3):
            ball(oak,x+.012*j,y+.078*k,1.11-.044*j,.025,.764,1.872)

    group('Grès, bronze et détail de la niche')
    def jug(m,x,y,z,r,h):
        lathe(m,x,y,[(z+t*h,r*v) for t,v in [(0,.66),(.08,.75),(.22,.874),(.47,1),
               (.665,.91),(.78,.624),(.92,.617),(.97,.69),(1,.698),(1,.544),
               (.956,.546),(.84,.562),(.719,.686),(.651,.815),(.374,.843)]])
        for t,v in [(.39,1),(.42,1),(.705,.849)]:
            lathe(brass,x,y,[(z+t*h,r*v),(z+(t+.015)*h,r*v)])
        for j in range(14):
            def p(t):
                return (x-r*(.718+.624*sin(pi*t/14)),y,z+h*(.704+.216*cos(pi*t/14)))
            rod(m,p(j),p(j+1),r*.095)
    jug(glaze,3.024,3.23,.991,.154,.284)
    jug(brass,1.649,8.706,2.171,.108,.453)
    lathe(stone[4],2.965,1.657,[(.912,.127),(.952,.131),(.97,.094),(1.031,.095),
          (1.086,.065),(1.164,.061),(1.213,.091),(1.255,.031)])
    ball(stone[3],2.953,1.66,1.186,.075)
    box(stone[1],2.912,1.66,1.202,.081,.149,.061)
    lathe(stone[2],2.957,1.657,[(1.22,.078),(1.256,.082),(1.268,.061)])

    # Writing table on the reverse side of the photographic field.
    group('Table du cabinet et livres',.0028)
    box(oak,-.79,6.731,.769,1.455,.798,.062)
    box(dark,-.79,6.731,.69,1.352,.703,.084)
    for x in [-1.365,-.213]:
        for y in [6.45,7.012]:
            lathe(oak,x,y,[(0,.067),(.044,.077),(.086,.054),(.164,.041),(.228,.054),
                           (.25,.067),(.26,.053),(.478,.039),(.567,.062),(.68,.053)])
        rod(beam,(x,6.454,.162),(x,7.01,.162),.041,10)
    rod(beam,(-1.365,6.73,.164),(-.213,6.73,.164),.033,10)
    for j in range(3):
        z=.806+.071*j
        x=-1.246+.037*j
        for m,h,a in [(linen,.052,.03),(dark,.012,0),(oak,.012,.063)]:
            box(m,x,6.646,z+a,.306,.401,h,turn=.179*j)
    for k in [-1,1]:
        box(linen,-.582+.134*k,6.657,.829,.267,.35,.05)
        for i in range(12):
            box(beam,-.582+.134*k,6.524+i*.022,.8544,rand(.119,.209),.002,.001)
    lathe(brass,-.386,7.,[(.799,.059),(.824,.045),(.845,.026),(.948,.014),(.971,.052),(.982,.05)])
    lathe(linen,-.386,7.,[(.982,.019),(1.093,.018)])
    rod(black,(-.386,7.,1.091),(-.386,7.,1.103),.002)
    # Low ropes as visible in the museum. Leave a continuous route along the right side.
    group('Bornes et corde du musée', .002)
    posts = [(-2.177,2.787),(-1.199,1.824),(1.108,1.857),(1.276,3.819)]
    for x,y in posts:
        box(dark,x,y,.364,.083,.083,.728)
        box(oak,x,y,.042,.191,.191,.083)
        box(brass,x,y,.729,.09,.09,.011)
    for (a,b),(c,d) in zip(posts,posts[1:]):
        def q(t):
            return (a+(c-a)*t,b+(d-b)*t,.656-.196*sin(pi*t))
        for j in range(32):
            rod(linen,q(j/32),q((j+1)/32),.016)

    objects = []
    for label,(points,facets,bevel) in parts.items():
        mesh = bpy.data.meshes.new('Tiphaine • '+label)
        slots = list(dict.fromkeys(m for m,f in facets))
        for m in slots:
            mesh.materials.append(palette[m])
        mesh.from_pydata(points,[],[f for m,f in facets])
        mesh.polygons.foreach_set('material_index',[slots.index(m) for m,f in facets])
        mesh.validate()
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        ob = bpy.data.objects.new(mesh.name,mesh)
        coll.objects.link(ob)
        objects.append(ob)
        if bevel:
            mod = ob.modifiers.new('Usure des arêtes','BEVEL')
            mod.width = bevel
            mod.segments = 2
            mod.limit_method = 'ANGLE'
            mod.angle_limit = .64
            mod.harden_normals = True

    def light(name,p,look,power,rgb,size,kind='AREA'):
        data = bpy.data.lights.new('Tiphaine • '+name,kind)
        data.energy = power
        data.color = rgb
        if kind=='AREA':
            data.shape = 'DISK'
            data.size = size
        else:
            data.shadow_soft_size = size
        ob = bpy.data.objects.new(data.name,data)
        coll.objects.link(ob)
        ob.location = p
        ob.rotation_euler = (Vector(look)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    light('Niche',(3.009,1.5,1.006),(3.,1.65,1.4),6,(1.,.64,.246),.071,'POINT')
    light('Cimaise',(1.11,1.97,2.954),(-1.587,4.19,1.068),61,(1.,.645,.366),.68)
    light('Foyer',(-1.503,1.942,2.72),(-2.43,1.396,1.357),22,(1.,.557,.263),.561)
    light('Jour sur chambre',(3.273,3.387,1.714),(-.588,4.121,1.081),163,(.565,.748,1.),.837)
    light('Jour sur cabinet',(3.273,7.348,1.648),(-.612,8.352,1.094),77,(.565,.748,1.),.837)
    light('Buffet',(-.27,7.61,2.849),(-.55,8.67,1.38),53,(1.,.637,.356),.898)
    light('Livres',(-1.09,6.367,2.624),(-.608,6.732,.806),28,(1.,.648,.401),.726)

    light('Éclairage de la croisée',(2.471,1.803,2.79),(2.919,2.106,1.546),21,(1.,.738,.339),.358)
    light('Reflet sur les torsades',(-.27,-.636,2.243),(.104,3.401,1.543),47,(.721,.799,1.),1.788)
    light('Reflet sur les boiseries',(.79,5.967,1.974),(.51,8.54,1.439),31,(.723,.79,1.),1.488)

    def view(idx,title,p,target,mm,ev=0.,az=-19,alt=17):
        return dict(id='T%02d'%idx,titre=title,eye=list(p),look=list(target),mm=mm,ev=ev,az=az,alt=alt)
    return dict(
        statut="Intérieurs du musée interprétés. Distribution, cotes et objets hors champ hypothétiques.",
        sources=["village-grande-rue_%d.jpg"%i for i in (124,125,127,128,129,130,131,132)],
        parcours=[[x,y,1.58] for x,y in [
            (.34,-.62),(1.17,.76),(1.69,1.62),(1.69,2.6),(1.715,3.65),(1.776,4.062),
            (1.795,4.289),(1.864,4.401),(2.106,4.596),(2.186,4.74),(2.307,5.85),
            (2.247,6.634),(1.579,7.476),(.646,7.492)]],
        objets=len(objects),faces=sum(len(o.data.polygons) for o in objects),
        vues=[
            view(1,"La chambre de Tiphaine",(.341,-.922,1.443),(-.086,3.937,1.51),20,.66),
            view(2,"Le foyer et les armures",(-.022,.193,1.427),(-1.274,3.396,1.34),18,.69),
            view(3,"La croisée et la niche",(.454,1.09,1.536),(2.203,3.476,1.393),16,.62),
            view(4,"Le cabinet aux boiseries",(.731,5.577,1.388),(.422,8.48,1.343),18,.18),
        ])

