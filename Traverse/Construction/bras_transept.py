"""Bras du transept de l’abbatiale : couvertures, corniches, balustrades et pignons, raccordés à la tour de croisée.

Ce qui était faux. Au-dessus des murs scannés (vers 94 m), les deux bras du transept n’étaient
représentés que par l’enveloppe extérieure des modèles intérieurs (« Bras sud • baies en plein cintre
et oculus », « Bras nord • quatre lancettes et trois oculi », « Croisée • supports des bras du
transept ») : des pans de mur beiges à sommet plat (pignon plat à 97,5 m au sud, 98,1 m au nord,
mur transversal à 99,0 m contre la tour, supports jusqu’à 101,6 m), sans toiture, accolés au pied
de la tour. Le scan n’apportait qu’un faîtage étroit et bosselé (98,4 à 98,8 m).
Les photographies (abbatiale-exterieur-fleche_064, _065, _074, _081, _082) montrent au contraire,
de chaque côté de la tour, un toit d’ardoise à deux pans, bordé à l’égout d’une corniche à modillons
et d’une balustrade ajourée, et fermé au bout du bras par un pignon de pierre à rampants couverts,
dont la pointe arrive sous le second rang de fenêtres de la tour.

Ce que fait le script (rejouable, limité à l’emprise des deux bras) :
  1. construit l’objet « Bras du transept • couvertures, balustrades et pignons » (collection Abbaye) ;
  2. recoupe le long des deux pans de toit, puis retire, dans l’emprise des bras et hors du prisme de
     la tour, les faces des objets intérieurs et du scan situées au-dessus de la sous-face du toit.
     Les parties vues de l’intérieur de l’église (voûtes, baies) sont sous le toit et restent intactes.

Usage, après tour_croisee.py : blender -b Traverse.blend --python-exit-code 1 -P bras_transept.py
(CIBLE=chemin de sortie, ENREGISTRER=0 pour ne pas enregistrer).
"""
import bpy, bmesh, math, os
import numpy as np
from mathutils import Vector
D=bpy.data
NOM='Bras du transept • couvertures, balustrades et pignons'

# Cotes, dans le repère de la tour (u vers le chevet, v vers le nord, z NGF), mesurées sur le modèle
# (scan et murs intérieurs) et calées sur les photographies.
UC=0.25          # axe des bras (murs extérieurs du scan à -5,6 et +6,4 au sud)
DEMI=6.00        # demi-largeur hors œuvre, au nu des murs
Z_EGOUT=94.30    # dessus de corniche (arase des murs scannés : 94,2 à 94,7 m)
Z_FAITE=99.90    # faîtage (le scan l’indique entre 98,8 et 99,3 m ; sous l’appui des fenêtres basses, 101,05 m)
GOUT=5.50        # demi-largeur du toit à l’égout, derrière la balustrade
EP_TOIT=.12
V_TOUR=5.40      # nu des murs de la tour (5,44 m) moins un engravement de 4 cm
PIGNONS={-1:dict(ext=21.05,int=20.22,bas=92.40),   # sud : nu du scan à 21,0-21,3 m sous 92,5 m
          +1:dict(ext=20.00,int=19.30,bas=96.60)}  # nord : au-dessus des lancettes et oculi (sommet vers 96 m)
SUR_RAMPANT=.55  # le pignon dépasse le toit de 0,55 m, chaperon compris 0,18 m
K=(Z_FAITE-(Z_EGOUT+.05))/GOUT  # pente : 1,01, soit 45°

MATS=dict(pierre='Village  •  Moellons de granit',ardoise='Village  •  Ardoises bleu foncé',zinc='Zinc • patine des toits')
INTERIEURS=('Bras sud • baies en plein cintre et oculus','Bras nord • quatre lancettes et trois oculi','Bras sud • baie occidentale',
            'Croisée • supports des bras du transept','Croisée • supports des bras du transept.001',
            'Arc triomphal • croisée et accès au transept','Arc oriental • accès au chœur gothique',
            'Absidioles • parement oriental','Absidioles • parement oriental.001','Arcatures du transept • ouest')
SCANS=('Abbatiale','Merveille','Flèche et clocher')   # scan photogrammétrique : retiré seulement sous les nouveaux toits et devant la tour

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

def z_toit(d):  # dessus du toit
    return Z_FAITE-K*abs(d)

def bras(m,sg,W):
    """Un bras ; sg=-1 sud, +1 nord. Repère local : d (=u-UC, vers le chevet), w (=|v|, vers le pignon), z."""
    G=PIGNONS[sg]
    def P(d,w,z): return m.pt(W(UC+d,sg*w,z))
    def dirn(dd,dw,dz): return W(dd,sg*dw,dz)-W(0,0,0)
    def quad(a,b,c,e,mat,vers): m.face([a,b,c,e],mat,dirn(*vers))
    def boite(d0,d1,w0,w1,z0,z1,mat):
        p=[P(d,w,z) for (d,w,z) in [(d0,w0,z0),(d1,w0,z0),(d1,w1,z0),(d0,w1,z0),(d0,w0,z1),(d1,w0,z1),(d1,w1,z1),(d0,w1,z1)]]
        for q,n in [((0,3,2,1),(0,0,-1)),((4,5,6,7),(0,0,1)),((0,1,5,4),(0,-1,0)),((1,2,6,5),(1,0,0)),((2,3,7,6),(0,1,0)),((3,0,4,7),(-1,0,0))]:
            m.face([p[i] for i in q],mat,dirn(*n))
    w0,w1=V_TOUR,G['int']+.15          # le toit s’engrave dans la tour et dans le pignon
    # 1. toit : deux pans épais, faîtage en zinc, chéneaux
    for s in (-1,1):
        e=s*GOUT
        a=[P(0,w0,Z_FAITE),P(0,w1,Z_FAITE),P(e,w1,z_toit(e)),P(e,w0,z_toit(e))]
        b=[P(0,w0,Z_FAITE-EP_TOIT),P(0,w1,Z_FAITE-EP_TOIT),P(e,w1,z_toit(e)-EP_TOIT),P(e,w0,z_toit(e)-EP_TOIT)]
        quad(*a,'ardoise',(s*K,0,1)); quad(*b,'ardoise',(-s*K,0,-1))
        m.face([a[2],a[3],b[3],b[2]],'ardoise',dirn(s,0,0))
        m.face([a[0],a[3],b[3],b[0]],'ardoise',dirn(0,-1,0)); m.face([a[1],a[2],b[2],b[1]],'ardoise',dirn(0,1,0))
        # chéneau : fond plat en zinc entre l’égout et la balustrade
        d_a,d_b=sorted((s*(GOUT-.15),s*(DEMI-.30)))
        boite(d_a,d_b,w0,G['int']+.1,Z_EGOUT-.04,Z_EGOUT+.02,'zinc')
    # faîtage : boudin triangulaire
    f=[P(-.10,w0,Z_FAITE-.02),P(.10,w0,Z_FAITE-.02),P(0,w0,Z_FAITE+.09),P(-.10,w1,Z_FAITE-.02),P(.10,w1,Z_FAITE-.02),P(0,w1,Z_FAITE+.09)]
    m.face([f[0],f[3],f[5],f[2]],'zinc',dirn(-1,0,1)); m.face([f[1],f[2],f[5],f[4]],'zinc',dirn(1,0,1))
    # solin de zinc contre la tour, le long des deux rampants
    for s in (-1,1):
        e=s*GOUT
        a=[P(0,w0+.04,Z_FAITE+.02),P(e,w0+.04,z_toit(e)+.02),P(e,w0+.04,z_toit(e)+.30),P(0,w0+.04,Z_FAITE+.30)]
        b=[P(0,w0+.08,Z_FAITE+.02),P(e,w0+.08,z_toit(e)+.02),P(e,w0+.08,z_toit(e)+.30),P(0,w0+.08,Z_FAITE+.30)]
        m.face(b,'zinc',dirn(0,1,0)); m.face([b[2],b[3],a[3],a[2]],'zinc',dirn(0,0,1))
    # 2. murs gouttereaux : bandeau d’arase, corniche à modillons, balustrade ajourée
    L0,L1=V_TOUR+.04,G['ext']-.02
    for s in (-1,1):
        nu=s*DEMI
        din,dout=sorted((s*(DEMI-.55),nu+s*.03))
        boite(din,dout,L0,L1,93.10,93.95,'pierre')                       # arase sur le scan
        c0,c1=sorted((s*(DEMI-.55),nu+s*.24))
        boite(c0,c1,L0,L1,93.95,Z_EGOUT,'pierre')                         # tablette de corniche
        w=L0+.35
        while w<L1-.3:                                                     # modillons
            m0,m1=sorted((nu+s*.02,nu+s*.20)); boite(m0,m1,w-.08,w+.08,93.70,93.95,'pierre'); w+=.60
        balustrade(m,s,L0,L1-.45,P,dirn)
    # 3. pignon : mur à rampants, chaperons, sommiers
    ext,int_,bas=G['ext'],G['int'],G['bas']
    zt=lambda d:z_toit(d)+SUR_RAMPANT-.18
    prof=[-DEMI-.05,-GOUT,-4.,-2.,0.,2.,4.,GOUT,DEMI+.05]
    zb=lambda d:min(bas,zt(d)-.75)
    for w,sens in ((ext,1),(int_,-1)):
        bord=[P(d,w,zb(d)) for d in prof]; haut=[P(d,w,zt(d)) for d in prof]
        for i in range(len(prof)-1): quad(bord[i],bord[i+1],haut[i+1],haut[i],'pierre',(0,sens,0))
    for i in range(len(prof)-1):
        d0,d1=prof[i],prof[i+1]
        quad(P(d0,int_,zt(d0)),P(d1,int_,zt(d1)),P(d1,ext,zt(d1)),P(d0,ext,zt(d0)),'pierre',(-(1 if d0+d1<0 else -1)*K*0,0,1))
        quad(P(d0,int_,zb(d0)),P(d1,int_,zb(d1)),P(d1,ext,zb(d1)),P(d0,ext,zb(d0)),'pierre',(0,0,-1))
    for d in (prof[0],prof[-1]):
        quad(P(d,int_,zb(d)),P(d,ext,zb(d)),P(d,ext,zt(d)),P(d,int_,zt(d)),'pierre',(1 if d>0 else -1,0,0))
    # chaperons : dalles de 0,18 m débordant de 6 cm, posées sur chaque rampant
    for s in (-1,1):
        n=24; ds=[s*(DEMI+.05)*i/n for i in range(n+1)]
        for i in range(n):
            a,b=ds[i],ds[i+1]
            lo=[P(a,int_-.06,zt(a)),P(b,int_-.06,zt(b)),P(b,ext+.06,zt(b)),P(a,ext+.06,zt(a))]
            hi=[P(a,int_-.06,zt(a)+.18),P(b,int_-.06,zt(b)+.18),P(b,ext+.06,zt(b)+.18),P(a,ext+.06,zt(a)+.18)]
            m.face(hi,'pierre',dirn(s*K,0,1)); m.face(lo,'pierre',dirn(-s*K,0,-1))
            m.face([lo[2],lo[3],hi[3],hi[2]],'pierre',dirn(0,1,0)); m.face([lo[0],lo[1],hi[1],hi[0]],'pierre',dirn(0,-1,0))
        e=ds[-1]; m.face([P(e,int_-.06,zt(e)),P(e,ext+.06,zt(e)),P(e,ext+.06,zt(e)+.18),P(e,int_-.06,zt(e)+.18)],'pierre',dirn(s,0,0))
        # sommier au pied du rampant, où vient mourir la balustrade
        d0,d1=sorted((s*(DEMI-.62),s*(DEMI+.26)))
        boite(d0,d1,int_-.50,ext+.06,Z_EGOUT,Z_EGOUT+1.05,'pierre')
    # pointe : dé de couronnement
    boite(-.28,.28,int_-.04,ext+.04,zt(0)+.12,zt(0)+.62,'pierre')

def balustrade(m,s,L0,L1,P,dirn):
    """Parapet ajouré d’arcatures en plein cintre (photos _065 et _074) : 0,90 m, 0,26 m d’épaisseur."""
    nu=s*DEMI; a_,b_=sorted((nu-s*.29,nu-s*.03))
    z0,zs,zn,zh=Z_EGOUT,Z_EGOUT+.18,Z_EGOUT+.52,Z_EGOUT+.80
    pas=.56; r=.15; n=max(1,int((L1-L0)//pas)); pas=(L1-L0)/n
    def Q(ids,mat,v): m.face(ids,mat,dirn(*v))
    for k in range(n):
        w0=L0+k*pas; w1=w0+pas; wc=(w0+w1)/2
        trou=[(wc-r,zs),(wc+r,zs),(wc+r,zn)]+[(wc+r*math.cos(math.pi*j/8),zn+r*math.sin(math.pi*j/8)) for j in range(1,8)]+[(wc-r,zn)]
        def proj(p):
            dx,dz=p[0]-wc,p[1]-(zs+zn)/2; t=[]
            if dx>1e-9:t.append((w1-wc)/dx)
            if dx<-1e-9:t.append((w0-wc)/dx)
            if dz>1e-9:t.append((zh-(zs+zn)/2)/dz)
            if dz<-1e-9:t.append((z0-(zs+zn)/2)/dz)
            k_=min(t); return (wc+dx*k_,(zs+zn)/2+dz*k_)
        ext=[proj(p) for p in trou]
        for dface in (a_,b_):
            sens=1 if dface>(a_+b_)/2 else -1
            ri=[P(dface,p[0],p[1]) for p in trou]; ro=[P(dface,p[0],p[1]) for p in ext]
            corners=[(w1,z0),(w1,zh),(w0,zh),(w0,z0)]
            for i in range(len(trou)):
                j=(i+1)%len(trou); ids=[ri[i],ri[j],ro[j],ro[i]]
                ei,ej=ext[i],ext[j]
                if abs(ei[0]-ej[0])>1e-6 and abs(ei[1]-ej[1])>1e-6:
                    for c in corners:
                        if (abs(ei[0]-c[0])<1e-6 or abs(ei[1]-c[1])<1e-6) and (abs(ej[0]-c[0])<1e-6 or abs(ej[1]-c[1])<1e-6):
                            ids=[ri[i],ri[j],ro[j],P(dface,c[0],c[1]),ro[i]]; break
                m.face(ids,'pierre',dirn(sens,0,0))
        # tableau de chaque jour
        for i in range(len(trou)):
            j=(i+1)%len(trou); pi,pj=trou[i],trou[j]
            c=((pi[0]+pj[0])/2-wc,((pi[1]+pj[1])/2)-zn if (pi[1]+pj[1])/2>zn else ((pi[1]+pj[1])/2)-zs-.01)
            Q([P(a_,pi[0],pi[1]),P(b_,pi[0],pi[1]),P(b_,pj[0],pj[1]),P(a_,pj[0],pj[1])],'pierre',(0,-c[0],-c[1]))
    # main courante
    d0,d1=sorted((nu-s*.33,nu+s*.02))
    lo=[P(d0,L0,zh),P(d1,L0,zh),P(d1,L1,zh),P(d0,L1,zh)]; hi=[P(d0,L0,zh+.10),P(d1,L0,zh+.10),P(d1,L1,zh+.10),P(d0,L1,zh+.10)]
    Q(hi,'pierre',(0,0,1)); Q(lo,'pierre',(0,0,-1)); Q([lo[0],lo[3],hi[3],hi[0]],'pierre',(-1,0,0)); Q([lo[1],lo[2],hi[2],hi[1]],'pierre',(1,0,0))
    Q([lo[0],lo[1],hi[1],hi[0]],'pierre',(0,-1,0)); Q([lo[3],lo[2],hi[2],hi[3]],'pierre',(0,1,0))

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

def degager(C0,ang,PL):
    """Recoupe selon les deux pans (sous-face moins 2 cm), puis retire :
    - dans l’emprise des bras, hors du prisme de la tour : les faces des murs intérieurs et du scan au-dessus de la sous-face du toit ;
    - devant et dans l’épaisseur des murs nord, sud et ouest de la tour, au-dessus de leur nouveau pied : les faces des murs intérieurs
      (et du scan au nord et au sud), qui traversaient le registre inférieur ou flottaient devant lui ;
    - à l’angle nef-transept (u < -6,05 m) : les restes de l’arc triomphal au-dessus de 95,5 m."""
    ca,sa=math.cos(ang),math.sin(ang); eu=Vector((ca,sa,0)); ev=Vector((-sa,ca,0))
    U0,U1,V0,V1=PL['Ouest'],PL['Est'],PL['Sud'],PL['Nord']
    def sous_face(d): return z_toit(d)-EP_TOIT-.02
    def emprise(u,v):
        d=u-UC; w=abs(v); sg=1 if v>0 else -1
        return abs(d)<=DEMI+.30 and V1+.0<w<=PIGNONS[sg]['ext']+.30 if v>0 else abs(d)<=DEMI+.30 and -V0<w<=PIGNONS[sg]['ext']+.30
    def zone(u,v,z,scan):
        if emprise(u,v) and z>sous_face(u-UC)+.005: return 'toit'
        if U0-.05<=u<=U1+.05 and (V1-.40<v<V1+1.2 or V0-1.2<v<V0+.40) and max(sous_face(u-UC)+.005,Z_PIED['Sud']+.05)<z<104.95:
            return 'tour'
        if not scan and V0-.05<=v<=V1+.05 and U0-1.2<u<U0+.40 and Z_VOUTE_NEF<z<104.95: return 'tour'
        if not scan and U0-1.2<u<UC-DEMI-.20 and (V1+.76<v<V1+4.5 or V0-4.5<v<V0-.76) and z>96.7: return 'angle'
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
        M=o.matrix_world; Mi=M.inverted(); Mn=M.to_3x3().transposed()   # normale monde -> objet : transposée de M (et non de M⁻¹)
        bm=bmesh.new(); bm.from_mesh(o.data); n0=len(bm.faces)
        def lu(p): q=p-C0; return q.dot(eu),q.dot(ev),p.z
        def cand(f):
            for v in f.verts:
                u,vv,z=lu(M@v.co)
                if emprise(u,vv) and z>sous_face(u-UC)-.01: return True
            return False
        # les n-gones concaves (murs percés d’arcs) ne se recoupent pas proprement : on triangule les seules faces concernées
        tri=[f for f in bm.faces if cand(f) and len(f.verts)>4]
        if tri: bmesh.ops.triangulate(bm,faces=tri)
        for co,no in plans:
            geom=[f for f in bm.faces if cand(f)]
            if not geom: break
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
    m=Maille()
    for sg in (-1,1): bras(m,sg,W)
    soubassement(m,W,PL)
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
        t1.normalize(); t2=t1.cross(n) if abs(n.z)>(.7 if cles[p.material_index]=='tour' else .3) else Vector((0,0,1))
        e=ech[cles[p.material_index]]
        for li in p.loop_indices:
            co=me.vertices[me.loops[li].vertex_index].co
            uvl.data[li].uv=(co.dot(t1)*e,co.dot(t2)*e)
    me.validate(); me.update()
    ob=D.objects.new(NOM,me)
    dst=D.objects['Tour de la croisée • registre inférieur'].users_collection
    for col in dst: col.objects.link(ob)
    retire=degager(C0,ang,PL)
    apres=dict(objets=len(D.objects),maillages=len(D.meshes),materiaux=len(D.materials))
    print('BRAS_TRANSEPT',dict(plans_tour={k:round(v,3) for k,v in PL.items()},faces=len(me.polygons),sommets=len(me.vertices),pente_deg=round(math.degrees(math.atan(K)),1),
          echelles={k:round(v,3) for k,v in ech.items()},avant=avant,apres=apres,retire=retire),flush=True)
    return ob

if __name__ in ('__main__','__fix__'):
    construire()
if __name__=='__main__' and os.getenv('ENREGISTRER','1')=='1':
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.getenv('CIBLE','Traverse.blend')),compress=True)
    print('Sauvegarde',os.getenv('CIBLE','Traverse.blend'))
