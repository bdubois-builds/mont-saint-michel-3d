"""Reprise des quatre couvertures du transept après les ateliers tour, bras et tourelle.

Les profils sont ajustés dans le repère du beffroi sur les premiers échos IGN.
Le ressaut, à 9,45 m au nord et 10 m au sud, sépare deux combles par bras.
La toiture de la nef, les percements de la tour et le cône restent indépendants.
"""
from pathlib import Path
from math import sin, cos
import sys
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'Construction'))
import bras_transept as bt

# Ordonnée positive dans l'axe de chaque bras, axe du faîtage, altitude, pentes O/E.
# La faible giration de l'axe est moyenne sur la longueur de chaque rampant.
BRAS = {
    1: (9.45, (-.49, 101.83, .918, .905), (-1.06, 98.84, 1.065, 1.032)),
    -1: (10.0, (.37, 102.64, 1.025, 1.077), (.415, 98.71, 1.045, 1.044)),
}
BAS = {k: v - 3.2 for k, v in bt.HAUT.items()}
EXT = {-1: (-5.72, 6.35), 1: (-6.58, 6.35)}
EPAISSEUR = .12


def z_pan(profil, u):
    axe, z, ouest, est = profil
    return z - abs(u-axe)*(ouest if u < axe else est)


def volume(b, s, contour, debut, fin, mat):
    """Prisme fermé. La section (u,z) est parcourue dans le sens trigonométrique."""
    a, c = [[b.P(u, s*w, z) for u, z in contour] for w in (debut, fin)]
    b.face(a, mat, (0, -s, 0))
    b.face(c, mat, (0, s, 0))
    for k, (u, z) in enumerate(contour):
        j = (k+1) % len(a)
        du, dz = contour[j][0]-u, contour[j][1]-z
        b.face([a[k], a[j], c[j], c[k]], mat, (dz, 0, -du))


def ruban(b, s, u0, z0, u1, z1, w0, w1, ep, mat):
    volume(b, s, [(u0, z0-ep), (u1, z1-ep), (u1, z1), (u0, z0)], w0, w1, mat)


def couverture(b, s, haut):
    seuil, proche, loin = BRAS[s]
    p = proche if haut else loin
    a, z, po, pe = p
    w0, w1 = ((5.36, seuil-.10) if haut else
              (seuil-.15, bt.PIGNONS[s]['int']+.15))
    gout = 96.66 if haut else 93.46
    limites = (-6.03 if s < 0 and haut else EXT[s][0], EXT[s][1])
    gauche = max(limites[0]+.3, a-(z-gout)/po)
    droite = min(limites[1]-.3, a+(z-gout)/pe)
    for d, rive, mur in ((-1, gauche, limites[0]), (1, droite, limites[1])):
        l, r = sorted((a, rive))
        zl, zr = z_pan(p, l), z_pan(p, r)
        ruban(b, s, l, zl, r, zr, w0, w1, EPAISSEUR, 'ardoise')
        # Solin plaqué contre le pied de la tour ou le pignon intermédiaire.
        ruban(b, s, l, zl+.21, r, zr+.21, w0+.063, w0+.096, .23, 'zinc')
        # Chéneau entre le bas de l'ardoise et la tablette de pierre.
        pair = sorted(((rive-d*.04, z_pan(p, rive)-.05), (mur-d*.22, gout-.13)))
        (x0,h0),(x1,h1) = pair
        ruban(b, s, x0, h0, x1, h1, w0, w1, .14, 'zinc')
    # Faîtière repliée, arêtes en prise dans les deux rampants.
    volume(b, s, [(a-.09,z-.105), (a+.09,z-.105), (a,z+.08)], w0, w1, 'zinc')


def pignon(b, s, haut):
    """Le pignon de raccord s'arrête sous le second toit. Le pignon terminal rejoint les baies."""
    seuil, proche, loin = BRAS[s]
    p = proche if haut else loin
    a, z, po, pe = p
    g = bt.PIGNONS[s]
    w0, w1 = (seuil-.34, seuil+.04) if haut else (g['int'], g['ext'])
    bornes = [-6.03 if haut and s<0 else EXT[s][0], EXT[s][1]]
    # Les ailes de pierre ferment le raccord derrière le couronnement.
    zmin = 96.38 if haut else 93.18
    x = sorted(set([bornes[0]-.16, bornes[1]+.16, a, a-(z-zmin)/po, a+(z-zmin)/pe,
                    loin[0], -4., -2., 0., 2., 4.]))
    if s > 0 and not haut:
        # Intersections des rampants avec la tête du mur, au-dessus des oculi.
        x = sorted(set(x + [a-(z-.405-96.30)/po, a+(z-.405-96.30)/pe]))
    x = [u for u in x if bornes[0]-.16 <= u <= bornes[1]+.16]
    def haut_mur(u):
        return max(zmin, z_pan(p,u))+.245
    def pied(u):
        if haut:
            return max(92.30, z_pan(loin,u)-.30)
        return 92.18 if s<0 else min(96.30, haut_mur(u)-.65)
    for l, r in zip(x,x[1:]):
        zl, zr = haut_mur(l), haut_mur(r)
        volume(b,s,[(l,pied(l)),(r,pied(r)),(r,zr),(l,zl)],w0,w1,'pierre')
        ruban(b,s,l,zl+.16,r,zr+.16,w0-.045,w1+.045,.17,'pierre')
    if not haut:
        # Le jour rectangulaire de la photo _033 se trouve au-dessus des oculi,
        # sur la face tournée vers le cloître.
        if s>0:
            b.prisme([(a-.13,w1-.035),(a+.13,w1-.035),(a+.13,w1+.015),(a-.13,w1+.015)],
                     z-1.02,z-.42,'jour')
        b.prisme([(a-.18,s*(w0-.025)),(a+.18,s*(w0-.025)),
                  (a+.18,s*(w1+.025)),(a-.18,s*(w1+.025))],z+.32,z+.54,'pierre')


def lucarne(b):
    """Petite façade sur le versant ouest du haut comble sud, contre la tourelle."""
    p = BRAS[-1][1]
    u=-4.17
    h=z_pan(p,u)
    w0,w1=8.04,9.04
    wm=(w0+w1)*.5
    zf,zt=h+.88,h+1.26
    b.face([b.P(u,-w0,h-.09),b.P(u,-w1,h-.09),b.P(u,-w1,zf),b.P(u,-wm,zt),
            b.P(u,-w0,zf)],'enduit',(-1,0,0))
    for w,d in ((w0,-1),(w1,1)):
        e=w+.055*d
        df=u+.94/p[2]
        dt=u+1.33/p[2]
        b.face([b.P(u-.08,-wm,zt+.055),b.P(u-.08,-e,zf),b.P(df,-e,zf),b.P(dt,-wm,zt+.055)],
               'ardoise',(0,-d,1))
        b.face([b.P(u,-w,h-.05),b.P(u,-w,zf),b.P(df,-w,zf)],'ardoise',(0,-d,0))
    b.prisme([(u-.026,-wm-.23),(u+.01,-wm-.23),(u+.01,-wm+.23),(u-.026,-wm+.23)],
             h+.16,zf-.11,'jour')


def corniches(b):
    traces,(k,a,c)=bt.traces()
    for nom, hz, path, ends, sauf, rem in traces:
        if nom.startswith('bras sud, ouest'):
            bt.corniche(b,path,BAS,ends,sauf,remonte=92.12)
        elif nom.startswith('bras nord, ouest'):
            coupe=(path[0][0],BRAS[1][0])
            bt.corniche(b,[path[0],coupe],BAS,remonte=92.0)
            bt.corniche(b,[coupe]+path[1:],hz,ends,sauf,remonte=rem)
        elif 'égout' in nom:
            s=1 if path[0][1]>0 else -1
            coupe=(path[0][0],s*BRAS[s][0])
            for segment in ([path[0],coupe],[coupe,path[-1]]):
                bas=abs((segment[0][1]+segment[1][1])/2)>BRAS[s][0]
                bt.corniche(b,segment,BAS if bas else hz,parapete=False,remonte=91.0 if bas else 93.4)
        else:
            bt.corniche(b,path,hz,ends,sauf,remonte=rem)
    bt.cul_de_lampe(b,k,a,c,bt.HAUT)


def retraits(ctr, ca, sa):
    """Rentrer dans le comble les extrados qui dépassent les nouveaux pans.

    On conserve les sommets, les UV et les joints existants. Sous le niveau
    du toit la transition est continue, monotone, et reste locale à chaque bras.
    La tourelle, les baies vitrées et les surfaces de circulation sont exclues.
    """
    import numpy as np
    bilan={}
    for nom in bt.INTERIEURS+('Abbatiale','Merveille'):
        ob=bpy.data.objects.get(nom)
        if not ob:
            continue
        p=bt.monde(ob)
        x,y,z=p.T
        u=(x-ctr.x)*ca+(y-ctr.y)*sa
        v=-(x-ctr.x)*sa+(y-ctr.y)*ca
        dz=np.zeros_like(z)
        for s,(seuil,_,profil) in BRAS.items():
            a,h,po,pe=profil
            ouest,est=EXT[s]
            w=s*v
            cote=np.maximum(93.17, h-.21-np.where(u<a,(a-u)*po,(u-a)*pe))
            debut=9.05 if nom.startswith(('Bras sud','Absidioles','Arcatures')) else seuil-.12
            # Dans le dernier mètre sous le pignon nord, limiter la transition
            # aux 31 cm sous l'extrados afin de préserver l'oculus oriental.
            marge=.65-.34*np.clip(v-(bt.PIGNONS[1]['int']-1),0.,1.)
            zone=((w>debut)&(w<bt.PIGNONS[s]['ext']+.02)&
                  (u>ouest+.025)&(u<est-.025)&(z>cote-marge))
            if not zone.any():
                continue
            # Éviter les points coplanaires, même au droit des têtes de mur.
            r=marge[zone]
            e=z[zone]-cote[zone]+r
            dz[zone]=e*e/(r+e)
        sel=dz>1e-7
        if not sel.any():
            continue
        if ob.data.users>1:
            ob.data=ob.data.copy()
        local=np.empty((len(p),3),np.float32)
        ob.data.vertices.foreach_get('co',local.ravel())
        local[sel]-=dz[sel,None]*np.asarray(ob.matrix_world.inverted().to_3x3())[:,2]
        ob.data.vertices.foreach_set('co',local.ravel())
        ob.data.update()
        bilan[nom]={'sommets':int(sel.sum()),'retrait_max_m':round(float(dz.max()),3)}
    return bilan


def appliquer():
    ob=bpy.data.objects.get(bt.NOM)
    if ob is None or ob.get('quatre_combles_ign'):
        return {}
    ctr,ang=bt.repere()
    ca,sa=cos(ang),sin(ang)
    def monde(u,v,z):
        return Vector((ctr.x+u*ca-v*sa,ctr.y+u*sa+v*ca,z))
    pl=bt.plans_tour()
    m=bt.Maille()
    b=bt.Bati(m,monde)
    bt.soubassement(m,monde,pl)
    corniches(b)
    bt.gargouille(b,(pl['Ouest'],pl['Sud']),(-1,-1),98.85)
    for s in (-1,1):
        for haut in (False,True):
            couverture(b,s,haut)
            pignon(b,s,haut)
    lucarne(b)
    ancien=ob.data
    me=bpy.data.meshes.new(bt.NOM)
    me.from_pydata(m.v,[],m.f)
    noms=['pierre','ardoise','zinc','enduit','mur','tour','jour']
    for mat in ancien.materials:
        me.materials.append(mat)
    me.materials.append(bpy.data.materials['L’atelier • noir'])
    me.polygons.foreach_set('material_index',[noms.index(k) for k in m.m])
    me.validate()
    me.update()
    uv=me.uv_layers.new(name='Assises')
    z=Vector((0,0,1))
    for face in me.polygons:
        n=face.normal
        u=n.cross(z)
        if u.length<.001:
            u=Vector((1,0,0))
        u.normalize()
        v=u.cross(n)
        mat=me.materials[face.material_index]
        a,b=mat.get('msm_motif_metres',(1.,1.))
        for i in face.loop_indices:
            co=me.vertices[me.loops[i].vertex_index].co
            uv.data[i].uv=(co.dot(u)/a,co.dot(v)/b)
    me.update()
    ob.data=me
    if ancien.users==0:
        bpy.data.meshes.remove(ancien)
    me.name=bt.NOM
    ob['quatre_combles_ign']=True
    return {'faitages_NGF':{'nord':[101.83,98.84],'sud':[102.64,98.71]},
            'retraits':retraits(ctr,ca,sa),'faces':len(me.polygons),'sommets':len(me.vertices)}
