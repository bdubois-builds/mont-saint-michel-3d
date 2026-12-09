"""Bras du transept et jonction des corniches avec la tour de croisée (deuxième version).

Ce qui n’allait pas dans la première version (PR #3). Elle posait sur chaque bras un toit, un pignon et une
balustrade « générique » à l’égout des murs scannés (94,3 m), sans rapport avec la nef : la corniche à modillons
et la balustrade ajourée de la nef (haut des murs, 96,1–97,45 m) et celle du bas-côté (88,4–89,75 m)
s’arrêtaient avant la tour, et l’angle nef–bras sud laissait voir un pan de mur beige.

Ce que montrent les photographies (abbatiale-exterieur-fleche_064, _065, _074, _001, _003, _020, _034 au sud-ouest ;
_021 et _033 depuis le cloître ; _081 et _082 au nord-est) :
  * en haut des murs de la nef, une table de modillons (un modillon sous chaque trumeau), une tablette moulurée,
    puis un parapet de 0,86 m percé d’arcatures en plein cintre (pas de 0,50 m) et couvert d’un chaperon ;
  * au sud, ce parapet tourne l’angle rentrant nef–bras par un pan coupé de trois arcatures porté par un
    cul-de-lampe à ressauts, longe le mur ouest du bras jusqu’à la tourelle d’escalier, reprend au-delà et
    court jusqu’au pignon, toujours à la même hauteur ; derrière, le pied de la tour (maçonnerie nue,
    gargouille à l’angle) et une petite lucarne d’ardoise sur le versant ouest du bras ;
  * la balustrade du bas-côté, plus bas, court de même jusqu’au pied de la tourelle ;
  * au nord, les balustrades de la nef viennent buter contre le mur ouest du bras nord.

Ce que fait le script (rejouable, limité à la nef, aux bras et au pied de la tour), après tour_croisee.py :
  1. construit « Bras du transept • couvertures, balustrades et pignons » : les corniches-balustrades de la nef
     (haute et basse, nord et sud) reprises au profil relevé sur le scan et prolongées sans interruption jusqu’aux
     bras et à la tour, le pan coupé et son cul-de-lampe, les balustrades des bras à la même hauteur jusqu’aux
     pignons, le mur des bras remonté jusqu’à la corniche, les toits des bras (égout derrière le parapet),
     les pignons, la lucarne, la gargouille et le pied de la tour ;
  2. retire du scan les parapets flous que remplacent ces balustrades (bande de 1,6 m autour de chaque corniche)
     et, comme avant, les faces des modèles intérieurs qui dépassent des toits ou traversent la tour.

Usage : blender -b Traverse.blend --python-exit-code 1 -P tour_croisee.py, puis -P bras_transept.py
(CIBLE=chemin de sortie, ENREGISTRER=0 pour ne pas enregistrer).
"""
import bpy, bmesh, math, os
import numpy as np
from mathutils import Vector
D=bpy.data
NOM='Bras du transept • couvertures, balustrades et pignons'

# ---------------------------------------------------------------------------------------------
# Cotes, dans le repère de la tour (u vers le chevet, v vers le nord, z NGF), relevées sur le scan
# par lancers de rayons (profils tous les 0,05 m) et recoupées sur les photographies.
UC=0.25           # axe des bras
Z_FAITE=99.90     # faîtage des bras, contre la tour
EP_TOIT=.12
V_TOUR=5.40       # nu nord et sud de la tour (5,44 m) moins un engravement de 4 cm
# Corniche-balustrade haute : arase de la nef à 97,45 m (scan, de u=-26 à -7), modillons sous 96,3 m.
HAUT=dict(mod0=96.10,tab0=96.32,tab1=96.47,par1=97.33,cop1=97.45)
# Corniche-balustrade du bas-côté : arase à 89,75 m, saillie des modillons vers 88,7 m.
BAS=dict(mod0=88.40,tab0=88.62,tab1=88.76,par1=89.62,cop1=89.74)
Z_EGOUT=HAUT['tab1']+.16   # égout des bras, derrière le parapet, au-dessus du chéneau
GOUT=5.35                  # demi-largeur du toit à l’égout
K=(Z_FAITE-Z_EGOUT)/GOUT   # pente : 0,61, soit 31°
# Murs (nu extérieur), relevés sur le scan
def v_nef_sud(u): return -6.006+.0415*(u+14.29)      # mur haut de la nef, côté sud (axe de la nef tourné de 2,4° sur la tour)
def v_nef_nord(u): return v_nef_sud(u)+10.85
def v_bc_sud(u): return -10.55+.040*(u+14.0)         # mur du bas-côté sud
def v_bc_nord(u): return v_bc_sud(u)+19.90
U_FACADE=-27.85                                       # nu est de la façade occidentale
U_BRAS_OUEST_N=-6.03   # bras sud, mur ouest entre la nef et la tourelle
U_BRAS_OUEST_S=-5.72   # bras sud, mur ouest au-delà de la tourelle
U_BRAS_NORD_OUEST=-6.58
U_BRAS_EST=6.35
TOURELLE=(-6.00,-12.00,1.92)   # tourelle d’escalier du bras sud (centre u, v, rayon), cône de 98,6 à 102,5 m
PAN_COUPE=1.20                 # jambes du pan coupé de l’angle sud
PIGNONS={-1:dict(ext=21.05,int=20.22,bas=92.40),
          +1:dict(ext=20.00,int=19.30,bas=96.40)}
SUR_RAMPANT=.55
# Balustrade : parapet de 0,26 m, saillant de 0,30 m sur le nu ; jours en plein cintre de 0,30 m au pas de 0,50 m.
PAR_IN,PAR_OUT=.04,.30
JOUR,PAS=.30,.50
MATS=dict(pierre='Abbatiale  •  Granit de la façade occidentale',ardoise='Village  •  Ardoises bleu foncé',
          zinc='Zinc • patine des toits',enduit='Enduit de chaux • voûtes',mur='Village  •  Moellons de granit')
INTERIEURS=('Bras sud • baies en plein cintre et oculus','Bras nord • quatre lancettes et trois oculi','Bras sud • baie occidentale',
            'Croisée • supports des bras du transept','Croisée • supports des bras du transept.001',
            'Arc triomphal • croisée et accès au transept','Arc oriental • accès au chœur gothique',
            'Absidioles • parement oriental','Absidioles • parement oriental.001','Arcatures du transept • ouest')
SCANS=('Abbatiale','Merveille','Flèche et clocher')

def monde(o):
    v=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3)
    M=np.array(o.matrix_world); return (np.c_[v,np.ones(len(v))]@M.T)[:,:3]

def plans_tour():
    """Nu des quatre murs de la tour, mesuré sur le beffroi comme dans tour_croisee.py (u ±6,34, v ±5,44)."""
    C0,a=repere(); ca,sa=math.cos(a),math.sin(a)
    def loc(w): return np.c_[(w[:,0]-C0.x)*ca+(w[:,1]-C0.y)*sa,-(w[:,0]-C0.x)*sa+(w[:,1]-C0.y)*ca,w[:,2]]
    L={c:loc(monde(D.objects['Tour de la croisée • '+c])) for c in ('Sud','Nord','Ouest','Est')}
    tr=lambda c:L[c][(L[c][:,2]>106.)&(L[c][:,2]<106.3)]
    return dict(Sud=float(tr('Sud')[:,1].min()),Nord=float(tr('Nord')[:,1].max()),Ouest=float(tr('Ouest')[:,0].min()),Est=float(tr('Est')[:,0].max()))

def echelle_tour():
    """Même échelle d’appareil que le registre inférieur (tour_croisee.echelle_uv), pour des assises continues."""
    o=D.objects['Tour de la croisée • Sud']; me=o.data; uv=me.uv_layers[0].data; r=[]
    for p in me.polygons[:4000]:
        if p.material_index or p.loop_total<3: continue
        i,j=p.loop_start,p.loop_start+1
        dw=(me.vertices[me.loops[i].vertex_index].co-me.vertices[me.loops[j].vertex_index].co).length
        if dw>.05: r.append((Vector(uv[i].uv)-Vector(uv[j].uv)).length/dw)
    return float(np.median(r)) if r else 1.0

def repere():
    P={c:monde(D.objects['Tour de la croisée • '+c]) for c in ('Sud','Nord','Ouest','Est')}
    est=P['Est'][:,:2].mean(0)-P['Ouest'][:,:2].mean(0)
    a=math.atan2(est[1],est[0]); ctr=sum(P[c][:,:2].mean(0) for c in P)/4
    return Vector((ctr[0],ctr[1],0)),a

class Maille:
    def __init__(s): s.v=[];s.f=[];s.m=[]
    def pt(s,p): s.v.append(Vector(p)); return len(s.v)-1
    def face(s,ids,mat,vers):
        a,b,c=(s.v[i] for i in ids[:3]); n=(b-a).cross(c-a)
        if n.length>1e-12 and n.dot(vers)<0: ids=ids[::-1]
        s.f.append(list(ids)); s.m.append(mat)

def echelle(mat_name):
    """UV par mètre utilisée ailleurs par ce matériau (médiane), pour un appareil à la même échelle."""
    r=[]
    for o in D.objects:
        if o.type!='MESH' or not o.data.uv_layers or len(r)>3000: continue
        idx=[i for i,s in enumerate(o.material_slots) if s.material and s.material.name==mat_name]
        if not idx: continue
        me=o.data; uv=me.uv_layers.active.data
        for p in me.polygons[:3000]:
            if p.material_index not in idx or p.loop_total<3: continue
            i,j=p.loop_start,p.loop_start+1
            dw=(me.vertices[me.loops[i].vertex_index].co-me.vertices[me.loops[j].vertex_index].co).length*o.matrix_world.to_scale().x
            if dw>.05: r.append((Vector(uv[i].uv)-Vector(uv[j].uv)).length/dw)
    return float(np.median(r)) if r else .5

Z_PIED={'Sud':93.60,'Nord':93.60,'Ouest':97.00}   # le mur de la tour descend sous les toits (transept : 94,3 m à l’égout ; nef : scan vers 97-102 m)
Z_VOUTE_NEF=99.30  # dessus du berceau de bois de la nef (99,27 m) : au-dessus, rien n’est vu de l’intérieur
def soubassement(m,W,PL):
    """Le registre inférieur s’arrêtait à 98,40 m : au-dessus des toits, sous lui, restaient un vide et des morceaux
    de murs intérieurs. Le mur de la tour est prolongé jusque sous les couvertures, au même nu et avec le même appareil."""
    U0,U1,V0,V1=PL['Ouest'],PL['Est'],PL['Sud'],PL['Nord']; ep=.25; z1=98.40
    def dirn(du,dv,dz): return W(du,dv,dz)-W(0,0,0)
    def mur(pts_ext,pts_int,vers):
        e=[m.pt(W(*p)) for p in pts_ext]; i=[m.pt(W(*p)) for p in pts_int]
        m.face(e,'tour',dirn(*vers)); m.face(i[::-1],'tour',dirn(*[-x for x in vers]))
        for k in range(4):
            j=(k+1)%4; c=(Vector(pts_ext[k])+Vector(pts_ext[j]))/2-sum((Vector(p) for p in pts_ext),Vector())/4
            m.face([e[k],e[j],i[j],i[k]],'tour',dirn(*c))
    for v,sg,c in ((V0,-1,'Sud'),(V1,1,'Nord')):
        z0=Z_PIED[c]
        mur([(U0,v,z0),(U1,v,z0),(U1,v,z1),(U0,v,z1)],[(U0+ep,v-sg*ep,z0),(U1-ep,v-sg*ep,z0),(U1-ep,v-sg*ep,z1),(U0+ep,v-sg*ep,z1)],(0,sg,0))
    z0=Z_PIED['Ouest']
    mur([(U0,V0,z0),(U0,V1,z0),(U0,V1,z1),(U0,V0,z1)],[(U0+ep,V0+ep,z0),(U0+ep,V1-ep,z0),(U0+ep,V1-ep,z1),(U0+ep,V0+ep,z1)],(-1,0,0))


def z_toit(d): return Z_FAITE-K*abs(d)

class Bati:
    """Construit dans le repère de la tour : P(u,v,z) -> sommet, dirn(du,dv,dz) -> direction monde."""
    def __init__(s,m,W): s.m=m; s.W=W
    def P(s,u,v,z): return s.m.pt(s.W(u,v,z))
    def dirn(s,du,dv,dz): return s.W(du,dv,dz)-s.W(0,0,0)
    def face(s,ids,mat,vers): s.m.face(ids,mat,s.dirn(*vers))
    def prisme(s,poly,z0,z1,mat):
        """Prisme vertical sur un polygone convexe (u,v)."""
        b=[s.P(u,v,z0) for u,v in poly]; h=[s.P(u,v,z1) for u,v in poly]
        cu=sum(p[0] for p in poly)/len(poly); cv=sum(p[1] for p in poly)/len(poly)
        s.face(b[::-1],mat,(0,0,-1)); s.face(h,mat,(0,0,1))
        for k in range(len(poly)):
            l=(k+1)%len(poly); mu=(poly[k][0]+poly[l][0])/2-cu; mv=(poly[k][1]+poly[l][1])/2-cv
            s.face([b[k],b[l],h[l],h[k]],mat,(mu,mv,0))

# ------------------------------ tracés ------------------------------------------------------
def normales(path):
    ns=[]
    for a,b in zip(path,path[1:]):
        du,dv=b[0]-a[0],b[1]-a[1]; L=math.hypot(du,dv); ns.append((dv/L,-du/L))   # à droite du sens de parcours = vers l’extérieur
    return ns
def decale(path,o):
    ns=normales(path); out=[]
    for i,p in enumerate(path):
        if i==0: n=ns[0]; f=1.
        elif i==len(path)-1: n=ns[-1]; f=1.
        else:
            a,b=ns[i-1],ns[i]; n=(a[0]+b[0],a[1]+b[1]); f=1./(1+a[0]*b[0]+a[1]*b[1])
        out.append((p[0]+o*n[0]*f,p[1]+o*n[1]*f))
    return out

def balayage(B,path,section,mat):
    """Extrude une section fermée [(o,z)] le long du tracé, onglets aux angles, bouts fermés."""
    ar=sum(section[k][0]*section[(k+1)%len(section)][1]-section[(k+1)%len(section)][0]*section[k][1] for k in range(len(section)))
    sg=1 if ar>0 else -1
    ns=normales(path)
    pts=[[None]*len(section) for _ in path]
    for k,(o,z) in enumerate(section):
        for i,q in enumerate(decale(path,o)): pts[i][k]=B.P(q[0],q[1],z)
    for j in range(len(path)-1):
        n=ns[j]
        for k in range(len(section)):
            l=(k+1)%len(section); (o1,z1),(o2,z2)=section[k],section[l]
            no,nz=sg*(z2-z1),-sg*(o2-o1)
            B.face([pts[j][k],pts[j+1][k],pts[j+1][l],pts[j][l]],mat,(no*n[0],no*n[1],nz))
    d0=(path[0][0]-path[1][0],path[0][1]-path[1][1]); d1=(path[-1][0]-path[-2][0],path[-1][1]-path[-2][1])
    B.face(pts[0],mat,(d0[0],d0[1],0)); B.face(pts[-1],mat,(d1[0],d1[1],0))

def jours(L,e0,e1):
    """Centres des arcatures d’un segment (abscisse le long de l’axe), trumeaux d’au moins 0,18 m."""
    av=L-e0-e1; n=int((av-.20)//PAS)+1 if av>JOUR+.20 else 0
    n=max(0,min(n,int((av-.18)/PAS+1e-9)))
    if n<=0: return []
    t0=e0+(av-n*PAS)/2+PAS/2
    return [t0+k*PAS for k in range(n)]

def parapet(B,path,Hz,mat,ends=('mur','mur')):
    """Parapet ajouré : faces intérieure et extérieure, tableaux des jours, onglets aux angles."""
    ns=normales(path); zb,zh=Hz['tab1'],Hz['par1']; zs=zb+.13; zn=zb+.49; r=JOUR/2
    res=[]
    for j in range(len(path)-1):
        a,b=path[j],path[j+1]; L=math.hypot(b[0]-a[0],b[1]-a[1]); tu=((b[0]-a[0])/L,(b[1]-a[1])/L); n=ns[j]
        e0=.24 if j>0 else (.12 if ends[0]=='mur' else .06); e1=.24 if j<len(path)-2 else (.12 if ends[1]=='mur' else .06)
        cs=jours(L,e0,e1); res.append((j,L,cs))
        def X(o,t): return (a[0]+tu[0]*t+n[0]*o, a[1]+tu[1]*t+n[1]*o)
        for o,sens in ((PAR_IN,-1),(PAR_OUT,1)):
            Q0=decale(path,o)[j]; Q1=decale(path,o)[j+1]
            vers=(sens*n[0],sens*n[1],0)
            def V(t,z):
                if t is None: return None
                q=X(o,t); return B.P(q[0],q[1],z)
            if not cs:
                B.face([B.P(Q0[0],Q0[1],zb),B.P(Q1[0],Q1[1],zb),B.P(Q1[0],Q1[1],zh),B.P(Q0[0],Q0[1],zh)],mat,vers); continue
            bornes=[cs[0]-PAS/2]+[(cs[k]+cs[k+1])/2 for k in range(len(cs)-1)]+[cs[-1]+PAS/2]
            # bouts pleins jusqu’aux onglets
            qa=X(o,bornes[0]); qb=X(o,bornes[-1])
            B.face([B.P(Q0[0],Q0[1],zb),B.P(qa[0],qa[1],zb),B.P(qa[0],qa[1],zh),B.P(Q0[0],Q0[1],zh)],mat,vers)
            B.face([B.P(qb[0],qb[1],zb),B.P(Q1[0],Q1[1],zb),B.P(Q1[0],Q1[1],zh),B.P(qb[0],qb[1],zh)],mat,vers)
            for k,c in enumerate(cs):
                w0,w1=bornes[k],bornes[k+1]
                trou=[(c-r,zs),(c+r,zs),(c+r,zn)]+[(c+r*math.cos(math.pi*q/8),zn+r*math.sin(math.pi*q/8)) for q in range(1,8)]+[(c-r,zn)]
                zc=(zs+zn)/2
                def proj(p):
                    dx,dz=p[0]-c,p[1]-zc; t=[]
                    if dx>1e-9:t.append((w1-c)/dx)
                    if dx<-1e-9:t.append((w0-c)/dx)
                    if dz>1e-9:t.append((zh-zc)/dz)
                    if dz<-1e-9:t.append((zb-zc)/dz)
                    kk=min(t); return (c+dx*kk,zc+dz*kk)
                ext=[proj(p) for p in trou]; corners=[(w1,zb),(w1,zh),(w0,zh),(w0,zb)]
                for i in range(len(trou)):
                    l=(i+1)%len(trou); ei,ej=ext[i],ext[l]
                    ids=[V(*trou[i]),V(*trou[l]),V(*ext[l]),V(*ext[i])]
                    if abs(ei[0]-ej[0])>1e-6 and abs(ei[1]-ej[1])>1e-6:
                        for cc in corners:
                            if (abs(ei[0]-cc[0])<1e-6 or abs(ei[1]-cc[1])<1e-6) and (abs(ej[0]-cc[0])<1e-6 or abs(ej[1]-cc[1])<1e-6):
                                ids=[V(*trou[i]),V(*trou[l]),V(*ext[l]),V(*cc),V(*ext[i])]; break
                    B.face(ids,mat,vers)
        # tableaux
        for c in cs:
            trou=[(c-r,zs),(c+r,zs),(c+r,zn)]+[(c+r*math.cos(math.pi*q/8),zn+r*math.sin(math.pi*q/8)) for q in range(1,8)]+[(c-r,zn)]
            for i in range(len(trou)):
                l=(i+1)%len(trou); pi,pj=trou[i],trou[l]
                mx=(pi[0]+pj[0])/2-c; mz=(pi[1]+pj[1])/2-(zn if (pi[1]+pj[1])/2>zn else zs+.01)
                qi0,qi1=X(PAR_IN,pi[0]),X(PAR_OUT,pi[0]); qj0,qj1=X(PAR_IN,pj[0]),X(PAR_OUT,pj[0])
                B.face([B.P(qi0[0],qi0[1],pi[1]),B.P(qi1[0],qi1[1],pi[1]),B.P(qj1[0],qj1[1],pj[1]),B.P(qj0[0],qj0[1],pj[1])],mat,(-mx*tu[0],-mx*tu[1],-mz))
    return res

def modillons(B,path,Hz,mat,jrs,sauf=()):
    """Un modillon sous chaque trumeau : profil en quart-de-rond, 0,16 m de large."""
    m0,t0=Hz['mod0'],Hz['tab0']; prof=[(-.03,m0),(.05,m0),(.12,m0+.04),(.18,m0+.10),(.22,m0+.16),(.24,t0),(-.03,t0)]
    ns=normales(path); n_=0
    for (j,L,cs) in jrs:
        if j in sauf: continue
        a,b=path[j],path[j+1]; tu=((b[0]-a[0])/L,(b[1]-a[1])/L); n=ns[j]
        ts=[c-PAS/2 for c in cs]+([cs[-1]+PAS/2] if cs else [])
        if not cs: ts=[L/2]
        for t in ts:
            if t<.10 or t>L-.10: continue
            def Q(o,tt,z): return B.P(a[0]+tu[0]*tt+n[0]*o,a[1]+tu[1]*tt+n[1]*o,z)
            g=[Q(o,t-.08,z) for o,z in prof]; d=[Q(o,t+.08,z) for o,z in prof]
            B.face(g,mat,(-tu[0],-tu[1],0)); B.face(d,mat,(tu[0],tu[1],0))
            for k in range(len(prof)):
                l=(k+1)%len(prof); (o1,z1),(o2,z2)=prof[k],prof[l]; no,nz=-(z2-z1),(o2-o1)
                B.face([g[k],g[l],d[l],d[k]],mat,(no*n[0],no*n[1],nz))
            n_+=1
    return n_

def corniche(B,path,Hz,ends=('mur','mur'),sauf=(),remonte=None,parapete=True):
    """Corniche-balustrade complète sur un tracé (nu du mur = tracé, extérieur à droite).
    parapete=False : corniche d’égout seule (modillons et tablette, sans parapet), pour les murs est des bras."""
    t0,t1,p1,c1,m0=Hz['tab0'],Hz['tab1'],Hz['par1'],Hz['cop1'],Hz['mod0']
    if remonte is not None:   # mur remonté sous la corniche, là où le scan s’arrête (bras)
        balayage(B,path,[(-.60,remonte),(.015,remonte),(.015,m0-.30),(-.60,m0-.30)],'pierre')
    balayage(B,path,[(-.45,m0-.35),(.01,m0-.35),(.01,t0),(-.45,t0)],'pierre')                         # fond de corniche
    balayage(B,path,[(-.95,t0),(.24,t0),(.30,t0+.04),(.34,t0+.09),(.34,t1),(-.95,t1)],'pierre')       # tablette moulurée
    if parapete:
        jr=parapet(B,path,Hz,'pierre',ends)
        balayage(B,path,[(0.,p1),(.34,p1),(.34,p1+.05),(.32,c1),(.02,c1),(0.,p1+.05)],'pierre')          # chaperon
    else:
        jr=parapet(Bati(Maille(),B.W),path,Hz,'pierre',ends)   # même rythme des modillons, parapet jeté
    nm=modillons(B,path,Hz,'pierre',jr,sauf)
    return dict(jours=sum(len(c) for _,_,c in jr) if parapete else 0,modillons=nm,longueur=round(sum(L for _,L,_ in jr),2))

def cul_de_lampe(B,K,A,Bp,Hz):
    """Cul-de-lampe à ressauts sous le pan coupé : cinq assises triangulaires qui rentrent vers l’angle."""
    n=normales([A,Bp])[0]
    def inter(P0,d,Q0,e):  # intersection de deux droites
        den=d[0]*e[1]-d[1]*e[0]; t=((Q0[0]-P0[0])*e[1]-(Q0[1]-P0[1])*e[0])/den; return (P0[0]+d[0]*t,P0[1]+d[1]*t)
    dAB=(Bp[0]-A[0],Bp[1]-A[1]); dKA=(A[0]-K[0],A[1]-K[1]); dKB=(Bp[0]-K[0],Bp[1]-K[1])
    z=Hz['tab0']; hs=[Hz['tab0']-Hz['mod0'],.26,.26,.26,.26]; os_=[.24,0.,-.24,-.48,-.72]
    for h,o in zip(hs,os_):
        P0=(A[0]+n[0]*o,A[1]+n[1]*o); X=inter(P0,dAB,K,dKA); Y=inter(P0,dAB,K,dKB)
        B.prisme([K,X,Y] if (X[0]-K[0])*(Y[1]-K[1])-(X[1]-K[1])*(Y[0]-K[0])>0 else [K,Y,X],z-h,z,'pierre'); z-=h
    return len(hs)

def lucarne(B,dc,w0,w1,sg):
    """Petite lucarne d’ardoise à façade blanche, sur le versant ouest du bras sud (photos _064, _065, _074)."""
    u=UC+dc; zr=z_toit(dc); zf=zr+1.05; zt=zf+.42; wm=(w0+w1)/2
    df=UC-(Z_FAITE-zf)/K; dt=UC-(Z_FAITE-zt)/K     # où l’égout et le faîtage de la lucarne rejoignent le versant
    V=lambda w:sg*w
    B.face([B.P(u,V(w0),zr-.05),B.P(u,V(w1),zr-.05),B.P(u,V(w1),zf),B.P(u,V(wm),zt),B.P(u,V(w0),zf)],'enduit',(-1,0,0))
    for wa,sd in ((w0,-1),(w1,1)):
        e=wa+.08*sd
        B.face([B.P(u-.10,V(wm),zt+.05),B.P(u-.10,V(e),zf-.04),B.P(df,V(e),zf-.04),B.P(dt,V(wm),zt+.05)],'ardoise',(0,sg*sd,1))
        B.face([B.P(u,V(wa),zr-.05),B.P(u,V(wa),zf),B.P(df,V(wa),zf)],'ardoise',(0,sg*sd,0))
    B.prisme([(u-.06,V(w0+.12)),(u-.06,V(w1-.12)),(u+.02,V(w1-.12)),(u+.02,V(w0+.12))],zr+.22,zr+.30,'pierre')
    B.prisme([(u-.03,V(w0+.22)),(u-.03,V(w1-.22)),(u+.01,V(w1-.22)),(u+.01,V(w0+.22))],zr+.30,zf-.12,'ardoise')

def gargouille(B,c,dirc,z):
    """Gargouille à l’angle de la tour, dans la diagonale."""
    du,dv=dirc; L=math.hypot(du,dv); du,dv=du/L,dv/L; pu,pv=-dv,du
    def anneau(t,lw,lz,zz): 
        q=(c[0]+du*t,c[1]+dv*t); return [B.P(q[0]+pu*lw,q[1]+pv*lw,zz-lz),B.P(q[0]-pu*lw,q[1]-pv*lw,zz-lz),B.P(q[0]-pu*lw,q[1]-pv*lw,zz+lz),B.P(q[0]+pu*lw,q[1]+pv*lw,zz+lz)]
    r=[anneau(-.3,.16,.17,z),anneau(.4,.14,.15,z),anneau(1.05,.09,.10,z+.06)]
    vs=[(0,0,-1),(-pu,-pv,0),(0,0,1),(pu,pv,0)]
    for a,b in zip(r,r[1:]):
        for k in range(4):
            l=(k+1)%4; B.face([a[k],a[l],b[l],b[k]],'pierre',vs[k])
    B.face(r[-1],'pierre',(du,dv,0))

def toits_pignons(B,sg):
    """Toit à deux pans d’un bras (égout derrière le parapet) et pignon de pierre."""
    G=PIGNONS[sg]; w0,w1=V_TOUR,G['int']+.15
    def P(d,w,z): return B.P(UC+d,sg*w,z)
    def dn(dd,dw,dz): return (dd,sg*dw,dz)
    for s in (-1,1):
        e=s*GOUT
        a=[P(0,w0,Z_FAITE),P(0,w1,Z_FAITE),P(e,w1,z_toit(e)),P(e,w0,z_toit(e))]
        b=[P(0,w0,Z_FAITE-EP_TOIT),P(0,w1,Z_FAITE-EP_TOIT),P(e,w1,z_toit(e)-EP_TOIT),P(e,w0,z_toit(e)-EP_TOIT)]
        B.face(a,'ardoise',dn(s*K,0,1)); B.face(b,'ardoise',dn(-s*K,0,-1))
        B.face([a[2],a[3],b[3],b[2]],'ardoise',dn(s,0,0)); B.face([a[0],a[3],b[3],b[0]],'ardoise',dn(0,-1,0)); B.face([a[1],a[2],b[2],b[1]],'ardoise',dn(0,1,0))
        # solin de zinc contre la tour
        a=[P(0,w0+.04,Z_FAITE+.02),P(e,w0+.04,z_toit(e)+.02),P(e,w0+.04,z_toit(e)+.30),P(0,w0+.04,Z_FAITE+.30)]
        B.face(a,'zinc',dn(0,1,0))
    f=[P(-.10,w0,Z_FAITE-.02),P(.10,w0,Z_FAITE-.02),P(0,w0,Z_FAITE+.09),P(-.10,w1,Z_FAITE-.02),P(.10,w1,Z_FAITE-.02),P(0,w1,Z_FAITE+.09)]
    B.face([f[0],f[3],f[5],f[2]],'zinc',dn(-1,0,1)); B.face([f[1],f[2],f[5],f[4]],'zinc',dn(1,0,1))
    # pignon : de l’arase du scan jusqu’aux rampants, chaperons ; il dépasse les parapets des deux bras
    dO=U_BRAS_OUEST_S-UC-.36 if sg<0 else U_BRAS_NORD_OUEST-UC-.36; dE=U_BRAS_EST-UC+.36
    ext,int_,bas=G['ext'],G['int'],G['bas']
    zt=lambda d:z_toit(d)+SUR_RAMPANT-.18
    prof=[dO,-GOUT,-4.,-2.,0.,2.,4.,GOUT,dE]; zb=lambda d:min(bas,zt(d)-.75)
    for w,sens in ((ext,1),(int_,-1)):
        bord=[P(d,w,zb(d)) for d in prof]; haut=[P(d,w,zt(d)) for d in prof]
        for i in range(len(prof)-1): B.face([bord[i],bord[i+1],haut[i+1],haut[i]],'pierre',dn(0,sens,0))
    for i in range(len(prof)-1):
        d0,d1=prof[i],prof[i+1]
        B.face([P(d0,int_,zb(d0)),P(d1,int_,zb(d1)),P(d1,ext,zb(d1)),P(d0,ext,zb(d0))],'pierre',dn(0,0,-1))
    for d in (prof[0],prof[-1]):
        B.face([P(d,int_,zb(d)),P(d,ext,zb(d)),P(d,ext,zt(d)),P(d,int_,zt(d))],'pierre',dn(1 if d>0 else -1,0,0))
    for s,de in ((-1,dO),(1,dE)):
        n=24; ds=[de*i/n for i in range(n+1)]
        for i in range(n):
            a_,b_=ds[i],ds[i+1]
            lo=[P(a_,int_-.06,zt(a_)),P(b_,int_-.06,zt(b_)),P(b_,ext+.06,zt(b_)),P(a_,ext+.06,zt(a_))]
            hi=[P(a_,int_-.06,zt(a_)+.18),P(b_,int_-.06,zt(b_)+.18),P(b_,ext+.06,zt(b_)+.18),P(a_,ext+.06,zt(a_)+.18)]
            B.face(hi,'pierre',dn(s*K,0,1)); B.face(lo,'pierre',dn(-s*K,0,-1))
            B.face([lo[2],lo[3],hi[3],hi[2]],'pierre',dn(0,1,0)); B.face([lo[0],lo[1],hi[1],hi[0]],'pierre',dn(0,-1,0))
        # sommier : la balustrade du bras vient buter contre lui
        d0,d1=sorted((de,de-s*.60))
        p=[(UC+d0,sg*(int_-.40)),(UC+d1,sg*(int_-.40)),(UC+d1,sg*(ext+.04)),(UC+d0,sg*(ext+.04))]
        B.prisme(p,HAUT['mod0']-.30,(HAUT['cop1']+.20) if s<0 else (HAUT['tab1']+.30),'pierre')   # ouest : au-dessus du chaperon ; est : sous l’égout
    p=[(UC-.28,sg*(int_-.04)),(UC+.28,sg*(int_-.04)),(UC+.28,sg*(ext+.04)),(UC-.28,sg*(ext+.04))]
    B.prisme(p,zt(0)+.12,zt(0)+.62,'pierre')

# ------------------------------ tracés des corniches -----------------------------------------
def traces():
    tu,tv,tr=TOURELLE
    def v_tour(u,o_max=.36,sens=1):   # ordonnée où le tracé (décalé de o_max vers l’ouest) entre dans la tourelle
        return tv+sens*math.sqrt(max(0,tr**2-(u-tu)**2))
    Kc=(U_BRAS_OUEST_N,v_nef_sud(U_BRAS_OUEST_N))
    A=(Kc[0]-PAN_COUPE,v_nef_sud(Kc[0]-PAN_COUPE)); Bc=(Kc[0],Kc[1]-PAN_COUPE)
    vN=tv+math.sqrt(tr**2-(U_BRAS_OUEST_N-.34-tu)**2)+.05    # bout du parapet, engagé de 5 cm dans la tourelle
    vS=tv-math.sqrt(tr**2-(U_BRAS_OUEST_S-.34-tu)**2)-.05
    gS=-PIGNONS[-1]['int']+.0; gN=PIGNONS[1]['int']
    cN=(U_BRAS_NORD_OUEST,v_nef_nord(U_BRAS_NORD_OUEST))
    T=[
     ('nef sud, haut, angle et bras sud jusqu’à la tourelle',HAUT,[(U_FACADE,v_nef_sud(U_FACADE)),A,Bc,(U_BRAS_OUEST_N,vN)],('mur','tourelle'),(1,),None),
     ('bras sud, ouest, de la tourelle au pignon',HAUT,[(U_BRAS_OUEST_S,vS),(U_BRAS_OUEST_S,gS)],('tourelle','mur'),(),93.90),
     ('bras sud, est, corniche d’égout du pignon au chœur',HAUT,[(U_BRAS_EST,gS),(U_BRAS_EST,-6.90)],('mur','mur'),(),None),
     ('bras nord, ouest, et nef nord, haut',HAUT,[(U_BRAS_NORD_OUEST,gN),cN,(U_FACADE,v_nef_nord(U_FACADE))],('mur','mur'),(),None),
     ('bras nord, est, corniche d’égout du chœur au pignon',HAUT,[(U_BRAS_EST,6.90),(U_BRAS_EST,gN)],('mur','mur'),(),None),
     ('bas-côté sud, jusqu’à la tourelle',BAS,[(U_FACADE,v_bc_sud(U_FACADE)),(-7.00,v_bc_sud(-7.00))],('mur','tourelle'),(),None),
     ('bas-côté nord, depuis le bras nord',BAS,[(U_BRAS_NORD_OUEST-.02,v_bc_nord(U_BRAS_NORD_OUEST)),(U_FACADE,v_bc_nord(U_FACADE))],('mur','mur'),(),None),
    ]
    return T,(Kc,A,Bc)

def bandes(T):
    """Bandes de retrait du scan autour de chaque corniche : segments, décalage [-0,9 ; +0,7], hauteur."""
    out=[]
    for nom,Hz,path,ends,sauf,rem in T:
        for a,b in zip(path,path[1:]):
            out.append((a,b,Hz['mod0']-.10,Hz['cop1']+.25))
    return out

def hors_oeuvre(u,v,z):
    """Vrai si le point est dehors : dans l’angle rentrant nef–bras (au-dessus du toit du bas-côté) ou devant les murs des bras."""
    if v<0:
        uw=U_BRAS_OUEST_N if v>-12 else U_BRAS_OUEST_S
        if u<uw-.03 and v<v_nef_sud(u)-.03 and z>89.8+max(0.,v+9.64)*.65: return True
    else:
        if u<U_BRAS_NORD_OUEST-.03 and v>v_nef_nord(u)+.03 and z>89.8+max(0.,9.64-v)*.65: return True
    return False

def degager(C0,ang,PL,BANDES):
    ca,sa=math.cos(ang),math.sin(ang); eu=Vector((ca,sa,0)); ev=Vector((-sa,ca,0))
    U0,U1,V0,V1=PL['Ouest'],PL['Est'],PL['Sud'],PL['Nord']
    def sous_face(d): return z_toit(d)-EP_TOIT-.02
    def emprise(u,v):
        d=u-UC; w=abs(v); sg=1 if v>0 else -1
        return abs(d)<=6.40 and (V1 if v>0 else -V0)<w<=PIGNONS[sg]['ext']+.30
    def bande(u,v,z):
        for a,b,z0,z1 in BANDES:
            if not (z0<z<z1): continue
            du,dv=b[0]-a[0],b[1]-a[1]; L=math.hypot(du,dv); tu=(du/L,dv/L); n=(dv/L,-du/L)
            t=(u-a[0])*tu[0]+(v-a[1])*tu[1]; o=(u-a[0])*n[0]+(v-a[1])*n[1]
            if -.3<t<L+.3 and -.90<o<.70: return True
        return False
    def zone(u,v,z,scan):
        if emprise(u,v) and z>sous_face(u-UC)+.005: return 'toit'
        if (U0-.05<=u<=U1+.05 if not scan else U0+.45<=u<=U1-.45) and (V1-.40<v<V1+1.2 or V0-1.2<v<V0+.40) and max(sous_face(u-UC)+.005,Z_PIED['Sud']+.05)<z<104.95: return 'tour'
        if not scan and V0-.05<=v<=V1+.05 and U0-1.2<u<U0+.40 and Z_VOUTE_NEF<z<104.95: return 'tour'
        if not scan and U0-1.2<u<UC-6.2 and (V1+.76<v<V1+4.5 or V0-4.5<v<V0-.76) and z>96.7: return 'angle'
        if scan and bande(u,v,z): return 'corniches'
        if not scan and hors_oeuvre(u,v,z): return 'hors œuvre'
        return None
    plans=[]
    for s in (-1,1):
        n=(eu*(s*K)+Vector((0,0,1))).normalized(); p0=C0+eu*UC+Vector((0,0,Z_FAITE-EP_TOIT-.02))
        plans.append((p0,n))
    out={}
    for name in INTERIEURS+SCANS:
        o=D.objects.get(name)
        if not o: continue
        scan=name in SCANS
        M=o.matrix_world; Mi=M.inverted(); Mn=M.to_3x3().transposed()   # normale monde -> objet
        bm=bmesh.new(); bm.from_mesh(o.data); n0=len(bm.faces)
        def lu(p): q=p-C0; return q.dot(eu),q.dot(ev),p.z
        def cand(f):
            for v in f.verts:
                u,vv,z=lu(M@v.co)
                if emprise(u,vv) and z>sous_face(u-UC)-.01: return True
            return False
        tri=[f for f in bm.faces if cand(f) and len(f.verts)>4]
        if tri: bmesh.ops.triangulate(bm,faces=tri)
        for co,no in plans:
            geom=[f for f in bm.faces if cand(f)]
            if not geom: break
            g=list({e for f in geom for e in f.edges})+list({v for f in geom for v in f.verts})+geom
            bmesh.ops.bisect_plane(bm,geom=g,plane_co=Mi@co,plane_no=(Mn@no).normalized(),dist=1e-4)
        if not scan:      # coupe les grandes faces des intérieurs au nu des murs, pour que « hors œuvre » ne garde que le dedans
            th=math.atan(.0415)
            nn=Vector((-math.sin(th),math.cos(th),0)); nn=eu*nn.x+ev*nn.y
            coupes=[(C0+eu*(U_BRAS_OUEST_N-.03),eu),(C0+eu*(U_BRAS_NORD_OUEST-.03),eu),
                    (C0+eu*(-14.29)+ev*(-6.006-.03),nn),(C0+eu*(-14.29)+ev*(-6.006+10.85+.03),nn)]+[(C0+Vector((0,0,zc)),Vector((0,0,1))) for zc in (90.4,91.2,92.0)]
            for co,no in coupes:
                geom=[f for f in bm.faces if any(lu(M@v.co)[0]<-5.3 and lu(M@v.co)[2]>89.5 for v in f.verts)]
                if not geom: continue
                g=list({e for f in geom for e in f.edges})+list({v for f in geom for v in f.verts})+geom
                bmesh.ops.bisect_plane(bm,geom=g,plane_co=Mi@co,plane_no=(Mn@no).normalized(),dist=1e-4)
        kill=[];par={}
        for f in bm.faces:
            u,vv,z=lu(M@f.calc_center_median())
            zz=zone(u,vv,z,scan)
            if zz: kill.append(f); par[zz]=par.get(zz,0)+1
        bmesh.ops.delete(bm,geom=kill,context='FACES')
        bm.to_mesh(o.data); bm.free(); o.data.update()
        if kill: out[name]=dict(faces_avant=n0,retirees=len(kill),faces_apres=len(o.data.polygons),zones=par)
    return out

def construire():
    bpy.context.view_layer.update()
    C0,ang=repere(); ca,sa=math.cos(ang),math.sin(ang)
    W=lambda u,v,z:Vector((C0.x+u*ca-v*sa,C0.y+u*sa+v*ca,z))
    avant=dict(objets=len(D.objects),maillages=len(D.meshes),materiaux=len(D.materials))
    PL=plans_tour()
    m=Maille(); B=Bati(m,W)
    for sg in (-1,1): toits_pignons(B,sg)
    soubassement(m,W,PL)
    T,(Kc,A,Bc)=traces(); stats={}
    for nom,Hz,path,ends,sauf,rem in T:
        stats[nom]=corniche(B,path,Hz,ends,sauf,rem,parapete='égout' not in nom)
    stats['cul-de-lampe (assises)']=cul_de_lampe(B,Kc,A,Bc,HAUT)
    lucarne(B,-4.05-UC+.0,8.05,9.05,-1); stats['lucarne']=1
    gargouille(B,(PL['Ouest'],PL['Sud']),(-1,-1),98.85); stats['gargouille']=1
    old=D.objects.get(NOM)
    if old: me_old=old.data; D.objects.remove(old,do_unlink=True); D.meshes.remove(me_old)
    me=D.meshes.new(NOM); me.from_pydata([tuple(v) for v in m.v],[],m.f)
    MATS['tour']=D.objects['Tour de la croisée • registre inférieur'].data.materials[0].name
    cles=list(MATS); idx={k:i for i,k in enumerate(cles)}
    for k in cles:
        mt=D.materials.get(MATS[k])
        if mt is None: raise RuntimeError('matériau absent : '+MATS[k])
        me.materials.append(mt)
    me.polygons.foreach_set('material_index',[idx[x] for x in m.m])
    ech={k:(echelle_tour() if k=='tour' else echelle(MATS[k])) for k in cles}
    uvl=me.uv_layers.new(name='Assises')
    for p in me.polygons:
        n=p.normal; t1=n.cross(Vector((0,0,1)))
        if t1.length<1e-3: t1=Vector((1,0,0))
        t1.normalize(); t2=t1.cross(n) if abs(n.z)>.7 else Vector((0,0,1))
        e=ech[cles[p.material_index]]
        for li in p.loop_indices:
            co=me.vertices[me.loops[li].vertex_index].co
            uvl.data[li].uv=(co.dot(t1)*e,co.dot(t2)*e)
    me.validate(); me.update()
    ob=D.objects.new(NOM,me)
    for col in D.objects['Tour de la croisée • registre inférieur'].users_collection: col.objects.link(ob)
    retire=degager(C0,ang,PL,bandes(T))
    apres=dict(objets=len(D.objects),maillages=len(D.meshes),materiaux=len(D.materials))
    print('BRAS_TRANSEPT',dict(faces=len(me.polygons),sommets=len(me.vertices),pente_deg=round(math.degrees(math.atan(K)),1),
          corniches=stats,echelles={k:round(v,3) for k,v in ech.items()},avant=avant,apres=apres,retire=retire),flush=True)
    return ob

if __name__ in ('__main__','__fix__'):
    construire()
if __name__=='__main__' and os.getenv('ENREGISTRER','1')=='1':
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.getenv('CIBLE','Traverse.blend')),compress=True)
    print('Sauvegarde',os.getenv('CIBLE','Traverse.blend'))
