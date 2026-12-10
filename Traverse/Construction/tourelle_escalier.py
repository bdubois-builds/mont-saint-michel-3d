"""Tourelle d’escalier de l’abbatiale (angle bas-côté sud / bras sud du transept), d’après le LiDAR, le scan et les photos.

Pilote : une seule partie, modélisée à partir des mesures, pour juger la méthode avant de l’étendre.

Ce qui était faux. La tourelle n’existait que dans le scan photogrammétrique (« Abbatiale », « Tribunes et
bâtiments monastiques ») : un cylindre lisse et flou, sans assises, sans retraite ni corniche, et un cône à
moitié coupé (la moitié nord-est avait disparu avec les reprises des toits du bras sud, PR #3).

Mesures (repère de la tour : u vers le chevet, v vers le nord, z NGF-IGN69) :
  * axe : LiDAR HD IGN (dalle 0367-6847) u=-5,99, v=-12,04 ; PR #3 u=-6,00, v=-12,00 (écart 4 cm) ;
  * fût haut : rayon 1,93 m (LiDAR, médiane des retours muraux 93-97 m : 1,84-1,99 ; scan : 1,75-2,0) ;
  * fût bas : rayon 2,33 m (LiDAR 88-91 m : 2,30-2,35 ; scan : 2,25-2,5) ; retraite entre 92,2 et 92,85 m
    (le scan passe de l’un à l’autre entre 92 et 93 m) ;
  * égout du cône : rayon 2,20 m à 98,50 m (LiDAR : 2,15-2,28 m dans la tranche 98,5-98,75) ;
  * cône : pente 2,25 (66°) relevée sur le scan entre r=0,25 et 1,5 m, coyau plus doux (≈1,5) jusqu’à l’égout ;
    pointe du cône 102,95 m (scan extrapolé ; LiDAR 102,8-102,9) ; épi jusqu’à 103,62 m (LiDAR : 103,58 m).
Ce que montrent les photos (Commons abbatiale-exterieur-fleche_064, _065, _074, _020, abbaye-exterieur-divers_020,
_056) : fût bas en grand appareil irrégulier et plus sombre ; retraite en glacis à deux assises sur une plinthe ;
fût haut en petit appareil régulier (≈0,27 m) ; corniche moulurée sous un égout débordant ; cône d’ardoise à
léger coyau ; épi doré ; une fente vitrée en losanges dans le fût bas, côté ouest ; un petit jour carré sous la
corniche, côté sud ; la balustrade du bas-côté et celle de la nef viennent mourir contre le fût (PR #3).

Ce que fait le script (rejouable ; après tour_croisee.py et bras_transept.py) :
  1. construit « Tourelle d’escalier • fût, corniche et cône » (collection de la tour) : assises appareillées
     avec joints creux, retraite, corniche, cône à rangs d’ardoise, épi, deux jours ;
  2. retire du scan les faces de l’ancienne tourelle (dans le volume de la nouvelle, plus 25 cm, hors des
     murs du bras et du bas-côté auxquels elle est engagée).
Usage : blender -b Traverse.blend --python-exit-code 1 -P tour_croisee.py -P bras_transept.py -P tourelle_escalier.py
(CIBLE=chemin de sortie, ENREGISTRER=0 pour ne pas enregistrer).
"""
import bpy, bmesh, math, os, random
import numpy as np
from mathutils import Vector
D=bpy.data
NOM='Tourelle d’escalier • fût, corniche et cône'

# --------------------------------------------------------------------------------------------- cotes
C_U,C_V=-6.00,-12.02          # axe (moyenne LiDAR / PR #3)
Z_PIED=80.00                  # caché derrière le promenoir et les bâtiments bas (dessus à 83,7 m)
R_BAS,R_HAUT=2.33,1.93
Z_PLINTHE0,Z_PLINTHE1=92.20,92.32   # bandeau-larmier au pied du glacis
Z_GLACIS=(92.32,92.58,92.85)        # deux assises en glacis
Z_FUT1=97.95                        # arase du fût haut, sous la corniche
Z_LIBRE=96.40                       # au-dessus : fût dégagé tout autour (toit du bras à l’égout 96,6 m)
Z_BC=89.60                          # au-dessous : fût engagé dans le mur du bas-côté
U_CLIP=-5.20                        # nu ouest du bras à -5,72/-6,03 ; parement intérieur à -4,6 m
U_CLIP_HAUT=-4.75                   # entre 94,3 et 96,4 m : en deçà du parement intérieur du bras (-4,6 m)
Z_EGOUT_BRAS=94.30                  # égout du toit du bras sud au sud de la tourelle (LiDAR : arase 94,1-94,5 m)
V_CLIP=-9.75                        # nu sud du bas-côté à -10,23 ; parement intérieur à -9,4 m
# corniche (r, z) de bas en haut, puis égout et cône (coyau, puis pente droite jusqu’à la pointe)
CORNICHE=[(R_HAUT,Z_FUT1),(1.945,97.99),(1.945,98.03),(1.975,98.05),(2.02,98.08),(2.06,98.13),(2.09,98.19),(2.105,98.25),(2.11,98.25),(2.11,98.37),(2.16,98.385),(2.16,98.44)]
EGOUT=(2.21,98.47)
CONE=[(2.21,98.53),(2.05,98.76),(1.85,99.06),(1.66,99.37),(1.50,99.61)]
Z_POINTE=102.95; PENTE=2.25
EPI_TOP=103.62
RANG_ARDOISE=.115             # pureau des ardoises sur le cône (ressaut de 6 mm à chaque rang)
# jours : (theta en degrés dans le repère de la tour, 0 = est, 90 = nord), z bas, nombre d’assises, largeur
FENTE_BAS=dict(theta=196.0,z0=None,n=3,l=.16,ass=None)    # fente vitrée du fût bas (calée sur les photos _064, _065, divers_020)
JOUR_HAUT=dict(theta=280.0,n=2,l=.20,z1=97.40)            # petit jour sous la corniche, côté sud (photos _064, divers_020)
JOINT=.010; CREUX=.012
MATS=dict(fut='Abbatiale  •  Granit de la façade occidentale',
          ardoise='Village  •  Ardoises bleu foncé',or_='Abbatiale · Or bruni',
          verre='Verre en losange • reflets ambrés et bleutés',noir='L’atelier • noir',plomb='Faîtages et solins • plomb patiné')
SCANS=('Abbatiale','Tribunes et bâtiments monastiques')
random.seed(1877)

def monde(o):
    v=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3)
    M=np.array(o.matrix_world); return (np.c_[v,np.ones(len(v))]@M.T)[:,:3]
def repere():
    P={c:monde(D.objects['Tour de la croisée • '+c]) for c in ('Sud','Nord','Ouest','Est')}
    est=P['Est'][:,:2].mean(0)-P['Ouest'][:,:2].mean(0)
    a=math.atan2(est[1],est[0]); ctr=sum(P[c][:,:2].mean(0) for c in P)/4
    return Vector((ctr[0],ctr[1],0)),a
def echelle(mat_name,defaut=.5):
    r=[]
    for o in D.objects:
        if o.type!='MESH' or not o.data.uv_layers or len(r)>3000 or o.name==NOM: continue
        idx=[i for i,s in enumerate(o.material_slots) if s.material and s.material.name==mat_name]
        if not idx: continue
        me=o.data; uv=me.uv_layers.active.data
        for p in me.polygons[:3000]:
            if p.material_index not in idx or p.loop_total<3: continue
            i,j=p.loop_start,p.loop_start+1
            dw=(me.vertices[me.loops[i].vertex_index].co-me.vertices[me.loops[j].vertex_index].co).length*o.matrix_world.to_scale().x
            if dw>.05: r.append((Vector(uv[i].uv)-Vector(uv[j].uv)).length/dw)
    return float(np.median(r)) if r else defaut

class Maille:
    """Sommets en coordonnées locales (u, v, z) ; UV fournis par sommet de face."""
    def __init__(s): s.v=[]; s.f=[]; s.m=[]; s.uv=[]
    def pt(s,p): s.v.append(Vector(p)); return len(s.v)-1
    def face(s,ids,mat,uvs,vers=None):
        if vers is not None:
            a,b,c=(s.v[i] for i in ids[:3]); n=(b-a).cross(c-a)
            if n.length>1e-12 and n.dot(Vector(vers))<0: ids=ids[::-1]; uvs=uvs[::-1]
        s.f.append(list(ids)); s.m.append(mat); s.uv.append(list(uvs))

def P(r,th,z): return (C_U+r*math.cos(th),C_V+r*math.sin(th),z)
def arc_libre(r,z):
    """Intervalle d’angles (radians) du parement visible, hors des murs auxquels la tourelle est engagée."""
    if z>=Z_LIBRE-1e-6: return None                       # tour complet
    uc=U_CLIP if z<Z_EGOUT_BRAS else U_CLIP_HAUT           # au-dessus de l’égout mesuré du bras, le fût passe derrière le toit
    c=(uc-C_U)/r; a_u=math.acos(max(-1,min(1,c)))      # u <= U_CLIP  <=>  theta in [a_u, 2pi-a_u]
    lo,hi=a_u,2*math.pi-a_u
    if z<Z_BC:
        s=(V_CLIP-C_V)/r
        if s<1: lo=max(lo,math.pi-math.asin(s))            # v <= V_CLIP : exclut le nord
    return lo,hi

def appareil(m,ech,mat,r,zs,kind,ouvertures):
    """Assises de pierre de taille entre les hauteurs zs (liste), joints creux, coupe-pierres décalés.
    ouvertures : liste de (theta0, theta1, z0, z1) laissés vides (jours)."""
    seg=math.radians(3.0); n_st=0
    for k in range(len(zs)-1):
        z0,z1=zs[k],zs[k+1]
        rg=arc_libre(r+.02,(z0+z1)/2) if (z1<=Z_LIBRE+1e-6) else None
        full=rg is None
        lo,hi=(0.0,2*math.pi) if full else rg
        # longueurs de pierres (en mètres d’arc)
        Lmin,Lmax=(.38,.95) if kind=='bas' else (.42,.78)
        if full:
            L=2*math.pi*r; cuts=[]; t=random.uniform(0,Lmax)
            while t<L-.25: cuts.append(t/r); t+=random.uniform(Lmin,Lmax)
            cuts.append(cuts[0]+2*math.pi); bornes=list(zip(cuts[:-1],cuts[1:]))
        else:
            t=lo; bornes=[]; first=True
            while t<hi-1e-6:
                l=random.uniform(Lmin,Lmax)*(random.uniform(.3,1) if first else 1)/r; first=False
                t1=min(hi,t+l)
                if hi-t1<.20/r: t1=hi
                bornes.append((t,t1)); t=t1
        # découpe aux jours qui traversent cette assise
        for (o0,o1,oz0,oz1) in ouvertures:
            if oz0-1e-6<=z0 and z1<=oz1+1e-6:
                nb=[]
                for a,b in bornes:
                    a_=a; b_=b
                    if b_<=o0 or a_>=o1: nb.append((a_,b_)); continue
                    if a_<o0: nb.append((a_,o0))
                    if b_>o1: nb.append((o1,b_))
                bornes=nb
            elif abs(z1-oz0)<1e-6 or abs(z0-oz1)<1e-6:      # linteau et appui : une pierre centrée sur le jour
                nb=[]; c=(o0+o1)/2; w=.32/r
                for a,b in bornes:
                    if b<=c-w or a>=c+w: nb.append((a,b)); continue
                    if a<c-w: nb.append((a,c-w))
                    nb.append((max(a,c-w),min(b,c+w)))
                    if b>c+w: nb.append((c+w,b))
                bornes=nb
        for a,b in bornes:
            if b-a<1e-4: continue
            dr=random.uniform(-1,1)*(.007 if kind=='bas' else .003)
            joint_g=not(not full and abs(a-lo)<1e-6); joint_d=not(not full and abs(b-hi)<1e-6)
            for (o0,o1,oz0,oz1) in ouvertures:      # pas de creux contre le tableau d’un jour : arête vive
                if oz0-1e-6<=z0 and z1<=oz1+1e-6:
                    if abs(b-o0)<1e-6: joint_d=False
                    if abs(a-o1)<1e-6: joint_g=False
            pierre(m,ech,mat,r+dr,a,b,z0,z1,joint_g,joint_d,seg); n_st+=1
    return n_st

def pierre(m,ech,mat,r,a,b,z0,z1,jg,jd,seg):
    """Une pierre : parement courbe, chanfrein de joint en creux sur les quatre côtés (sauf coupes contre les murs)."""
    ja=JOINT/r
    A=[a]+([a+ja] if jg else [])
    n=max(1,int(math.ceil((b-a)/seg)))
    inner=[a+(b-a)*i/n for i in range(n+1)]
    th=([a] if jg else [])+[(a+ja) if (i==0 and jg) else (b-ja) if (i==n and jd) else t for i,t in enumerate(inner)]+([b] if jd else [])
    Z=[z0,z0+JOINT,z1-JOINT,z1]
    def rr(i,j):
        edge=(i==0 and jg) or (i==len(th)-1 and jd) or j in (0,3)
        return r-CREUX if edge else r
    G=[[m.pt(P(rr(i,j),th[i],Z[j])) for j in range(4)] for i in range(len(th))]
    for i in range(len(th)-1):
        for j in range(3):
            uvs=[(th[i]*r*ech,Z[j]*ech),(th[i+1]*r*ech,Z[j]*ech),(th[i+1]*r*ech,Z[j+1]*ech),(th[i]*r*ech,Z[j+1]*ech)]
            tm=(th[i]+th[i+1])/2
            m.face([G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1]],mat,uvs,(math.cos(tm),math.sin(tm),0))

def revolution(m,ech,mat,prof,lo=0.0,hi=2*math.pi,n=120,pente=False,sens=1):
    """Surface de révolution d’un profil [(r,z)...] sur l’intervalle [lo,hi]. UV : arc x hauteur (ou longueur de pente)."""
    k=max(8,int(n*(hi-lo)/(2*math.pi))); ths=[lo+(hi-lo)*i/k for i in range(k+1)]
    s=[0.0]
    for (r0,z0),(r1,z1) in zip(prof,prof[1:]): s.append(s[-1]+math.hypot(r1-r0,z1-z0))
    G=[[m.pt(P(r,t,z)) for (r,z) in prof] for t in ths]
    for i in range(k):
        tm=(ths[i]+ths[i+1])/2
        for j in range(len(prof)-1):
            (r0,z0),(r1,z1)=prof[j],prof[j+1]
            if r0<1e-6 and r1<1e-6: continue
            nr,nz=(z1-z0),-(r1-r0)                                  # normale du profil (vers l’extérieur si le profil monte)
            vers=(nr*math.cos(tm)*sens,nr*math.sin(tm)*sens,nz*sens)
            rm=max(r0,r1,.05)
            uvs=[(ths[i]*rm*ech,(s[j] if pente else z0)*ech),(ths[i+1]*rm*ech,(s[j] if pente else z0)*ech),
                 (ths[i+1]*rm*ech,(s[j+1] if pente else z1)*ech),(ths[i]*rm*ech,(s[j+1] if pente else z1)*ech)]
            ids=[G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1]]
            if r0<1e-6: ids=[G[i][j],G[i+1][j+1],G[i][j+1]]; uvs=[uvs[0],uvs[2],uvs[3]]
            elif r1<1e-6: ids=[G[i][j],G[i+1][j],G[i][j+1]]; uvs=uvs[:2]+[uvs[3]]
            m.face(ids,mat,uvs,vers)

def jour(m,ech,r,t0,t1,z0,z1,prof=.42,vitre=True):
    """Tableaux du jour (ébrasement droit), vitrage en retrait de 12 cm, fond noir derrière."""
    rv=r-.12; rf=r-prof
    for (ta,tb,za,zb,vers) in [(t0,t0,z0,z1,'g'),(t1,t1,z0,z1,'d')]:
        pass
    cs=lambda t:(math.cos(t),math.sin(t),0)
    # tableaux gauche/droite (plans radiaux)
    for t,s in ((t0,1),(t1,-1)):
        ids=[m.pt(P(r,t,z0)),m.pt(P(rf,t,z0)),m.pt(P(rf,t,z1)),m.pt(P(r,t,z1))]
        m.face(ids,'fut',[(0,z0*ech),(prof*ech,z0*ech),(prof*ech,z1*ech),(0,z1*ech)],(-math.sin(t)*s,math.cos(t)*s,0))
    # appui (avec glacis vers l’extérieur) et linteau
    for z,s in ((z0,1),(z1,-1)):
        ids=[m.pt(P(r,t0,z)),m.pt(P(r,t1,z)),m.pt(P(rf,t1,z+(.04 if s>0 else 0))),m.pt(P(rf,t0,z+(.04 if s>0 else 0)))]
        m.face(ids,'fut',[(t0*r*ech,0),(t1*r*ech,0),(t1*r*ech,prof*ech),(t0*r*ech,prof*ech)],(0,0,s))
    tm=(t0+t1)/2
    if vitre:
        ids=[m.pt(P(rv,t0,z0+.02)),m.pt(P(rv,t1,z0+.02)),m.pt(P(rv,t1,z1)),m.pt(P(rv,t0,z1))]
        w=(t1-t0)*rv
        m.face(ids,'verre',[(0,0),(w*3,0),(w*3,(z1-z0)*3),(0,(z1-z0)*3)],cs(tm))
    ids=[m.pt(P(rf,t0,z0)),m.pt(P(rf,t1,z0)),m.pt(P(rf,t1,z1)),m.pt(P(rf,t0,z1))]
    m.face(ids,'noir',[(0,0),(1,0),(1,1),(0,1)],cs(tm))

def assises(z0,z1,h,var):
    zs=[z0]
    while zs[-1]<z1-1e-6:
        dz=h*random.uniform(1-var,1+var); 
        if z1-(zs[-1]+dz)<h*.55: dz=z1-zs[-1]
        zs.append(zs[-1]+dz)
    return zs

def construire():
    m=Maille(); ech={k:echelle(v,.5) for k,v in MATS.items()}
    # fût bas : assises irrégulières (0,26-0,42 m), jour en losanges
    zs_bas=assises(Z_PIED,Z_PLINTHE0,.33,.25)
    fb=FENTE_BAS; th=math.radians(fb['theta']); w=fb['l']/R_BAS
    # le jour du bas occupe trois assises à partir de la plus proche de 87,0 m
    k0=min(range(len(zs_bas)-fb['n']),key=lambda k:abs(zs_bas[k]-87.0))
    fz0,fz1=zs_bas[k0],zs_bas[k0+fb['n']]; FENTE_BAS['z0']=fz0; FENTE_BAS['z1']=fz1
    o_bas=[(th-w/2,th+w/2,fz0,fz1)]
    n1=appareil(m,ech['fut']*.8,'fut',R_BAS,zs_bas,'bas',o_bas)
    jour(m,ech['fut'],R_BAS,th-w/2,th+w/2,fz0,fz1,prof=.55)
    # plinthe-larmier et glacis (deux assises)
    lo,hi=arc_libre(R_BAS+.04,92.5)
    revolution(m,ech['fut'],'fut',[(R_BAS-CREUX,Z_PLINTHE0),(R_BAS+.035,Z_PLINTHE0+.01),(R_BAS+.035,Z_PLINTHE1-.03),(R_BAS+.02,Z_PLINTHE1)],lo,hi,180)
    g=Z_GLACIS; rm=(R_BAS+R_HAUT)/2+.01
    revolution(m,ech['fut'],'fut',[(R_BAS+.02,g[0]),(R_BAS+.005,g[0]+.03),(rm+.01,g[1]-.01),(rm-CREUX,g[1])],lo,hi,180,pente=True)
    revolution(m,ech['fut'],'fut',[(rm-CREUX,g[1]),(rm,g[1]+.015),(R_HAUT+.015,g[2]-.01),(R_HAUT-CREUX,g[2])],lo,hi,180,pente=True)
    # fût haut : petit appareil régulier, jour carré sous la corniche
    zs_h=assises(Z_GLACIS[2],Z_FUT1,.27,.06)
    jh=JOUR_HAUT; th2=math.radians(jh['theta']); w2=jh['l']/R_HAUT
    k1=min(range(len(zs_h)-jh['n']),key=lambda k:abs(zs_h[k+jh['n']]-jh['z1']))
    jz0,jz1=zs_h[k1],zs_h[k1+jh['n']]; JOUR_HAUT['z0']=jz0; JOUR_HAUT['z1']=jz1
    # au-dessous de Z_LIBRE l’assise est coupée au nu du bras ; au-dessus elle fait le tour
    zs_a=[z for z in zs_h if z<=Z_LIBRE]; zs_b=[z for z in zs_h if z>=zs_a[-1]]
    o_h=[(th2-w2/2,th2+w2/2,jz0,jz1)]
    n2=appareil(m,ech['fut'],'fut',R_HAUT,zs_a,'haut',o_h)+appareil(m,ech['fut'],'fut',R_HAUT,zs_b,'haut',o_h)
    jour(m,ech['fut'],R_HAUT,th2-w2/2,th2+w2/2,jz0,jz1,prof=.40,vitre=False)
    # corniche moulurée et égout
    revolution(m,ech['fut'],'fut',CORNICHE,n=160)
    revolution(m,ech['ardoise'],'ardoise',[CORNICHE[-1],EGOUT,CONE[0]],n=160)
    # cône : coyau puis pente droite, rangs d’ardoises (ressaut de 6 mm tous les 11,5 cm de pente)
    prof=list(CONE); r=CONE[-1][0]
    while r>.10:
        r2=max(.10,r-RANG_ARDOISE/math.sqrt(1+PENTE**2)); z2=Z_POINTE-PENTE*r2
        prof.append((r2,z2)); r=r2
    rangs=[]
    for (r0,z0),(r1,z1) in zip(prof,prof[1:]):
        rangs+= [(r0+.006,z0),(r1,z1)] if r1<r0 else []
    rangs=[prof[0]]+rangs[1:]
    revolution(m,ech['ardoise'],'ardoise',rangs,n=160,pente=True)
    # épi : bague de plomb, tige, bouton et fleuron dorés, croix
    revolution(m,1,'plomb',[(.11,Z_POINTE-PENTE*.11),(.10,Z_POINTE-.06),(.075,Z_POINTE+.04),(.05,Z_POINTE+.10),(0,Z_POINTE+.10)],n=24)
    zt=Z_POINTE+.10
    revolution(m,1,'or_',[(.035,zt),(.035,zt+.10),(.075,zt+.13),(.095,zt+.19),(.075,zt+.25),(.03,zt+.28),(.026,EPI_TOP-.12),(.05,EPI_TOP-.08),(.03,EPI_TOP-.03),(0,EPI_TOP)],n=24)
    zc=EPI_TOP-.20
    for du,dv in ((1,0),(0,1)):
        e=.02; L=.16
        for s_ in (-1,1):   # bras de la croix : deux faces opposées, épaisseur 4 cm
            a=[m.pt((C_U-L*du+s_*e*dv,C_V-L*dv+s_*e*du,zc-e)),m.pt((C_U+L*du+s_*e*dv,C_V+L*dv+s_*e*du,zc-e)),
               m.pt((C_U+L*du+s_*e*dv,C_V+L*dv+s_*e*du,zc+e)),m.pt((C_U-L*du+s_*e*dv,C_V-L*dv+s_*e*du,zc+e))]
            m.face(a,'or_',[(0,0),(1,0),(1,1),(0,1)])
    return m,dict(pierres_bas=n1,pierres_haut=n2,assises_bas=len(zs_bas)-1,assises_haut=len(zs_h)-1,
                  fente=(round(fz0,2),round(fz1,2)),jour_haut=(round(jz0,2),round(jz1,2)),echelles={k:round(v,3) for k,v in ech.items()})

def R_env(z):
    """Rayon extérieur de la nouvelle tourelle à la hauteur z."""
    if z<Z_PLINTHE1: return R_BAS+.04
    if z<Z_GLACIS[2]: return R_BAS+.02
    if z<CORNICHE[-1][1]: return 2.16 if z>Z_FUT1 else R_HAUT
    if z<CONE[0][1]+.05: return EGOUT[0]
    return max(0.15,(Z_POINTE-z)/PENTE)+.05 if z<Z_POINTE else .15

def degager(C0,ang):
    """Retire du scan les faces de l’ancienne tourelle : centre à moins de R(z)+0,25 m de l’axe, hors des murs."""
    eu=Vector((math.cos(ang),math.sin(ang),0)); ev=Vector((-math.sin(ang),math.cos(ang),0)); out={}
    for nom in SCANS:
        o=D.objects.get(nom)
        if not o: continue
        M=o.matrix_world; Mn=M.to_3x3().inverted().transposed(); bm=bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
        av=len(bm.faces); kill=[]
        for f in bm.faces:
            c=M@f.calc_center_median(); L=c-C0; u,v,z=L.dot(eu),L.dot(ev),c.z
            if z<83.8 or z>EPI_TOP+.3: continue
            d=math.hypot(u-C_U,v-C_V)
            if d>R_env(z)+.25: continue
            if d<R_env(z)-.10: kill.append(f); continue             # dans la masse de la nouvelle tourelle
            if z<Z_LIBRE and u>-5.85: continue                       # parement du bras (nu à -5,72 / -6,03)
            if z<Z_BC and v>-10.45: continue                         # parement du bas-côté (nu à -10,23)
            n=(Mn@f.normal).normalized(); nu,nv=n.dot(eu),n.dot(ev)
            if z<Z_LIBRE+.6 and nu<-.8 and abs(u-(-6.03 if v>C_V else -5.72))<.30: continue   # parement ouest du bras, de part et d’autre
            if z<Z_BC+.4 and nv<-.8 and abs(v+10.23)<.30: continue                             # parement sud du bas-côté
            kill.append(f)
        bmesh.ops.delete(bm,geom=kill,context='FACES'); bm.to_mesh(o.data); bm.free(); o.data.update()
        out[nom]=dict(faces_avant=av,retirees=len(kill))
    return out

def main():
    if NOM in D.objects: D.objects.remove(D.objects[NOM],do_unlink=True)
    for me in [x for x in D.meshes if x.name==NOM and x.users==0]: D.meshes.remove(me)
    C0,ang=repere()
    W=lambda p: C0+Vector((math.cos(ang),math.sin(ang),0))*p[0]+Vector((-math.sin(ang),math.cos(ang),0))*p[1]+Vector((0,0,p[2]))
    m,stats=construire()
    cles=list(MATS.keys())
    me=D.meshes.new(NOM); me.from_pydata([W(p) for p in m.v],[],m.f); me.update()
    for k in cles: me.materials.append(D.materials.get(MATS[k]))
    me.polygons.foreach_set('material_index',[cles.index(k) for k in m.m])
    uvl=me.uv_layers.new(name='UVMap'); flat=[c for f in m.uv for c in f]
    uvl.data.foreach_set('uv',[x for c in flat for x in c])
    me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(28))   # courbes lissées, arêtes des joints et moulures vives
    ob=D.objects.new(NOM,me)
    dst=D.objects['Tour de la croisée • registre inférieur'].users_collection if 'Tour de la croisée • registre inférieur' in D.objects else D.objects['Abbatiale'].users_collection
    for col in dst: col.objects.link(ob)
    retire=degager(C0,ang)
    manquants=[MATS[k] for k in cles if D.materials.get(MATS[k]) is None]
    print('TOURELLE_ESCALIER',dict(faces=len(me.polygons),sommets=len(me.vertices),axe_monde=tuple(round(x,3) for x in W((C_U,C_V,0))[:2]),
          materiaux_manquants=manquants,retire=retire,**stats),flush=True)

main()
if __name__=='__main__' and os.getenv('ENREGISTRER','1')=='1':
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.getenv('CIBLE','Traverse.blend')),compress=True)
    print('Sauvegarde',os.getenv('CIBLE','Traverse.blend'))
