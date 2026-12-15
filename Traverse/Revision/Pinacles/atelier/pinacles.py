"""Relevé de 2022 et lecture des profils. La silhouette d'ensemble est mesurée,
le détail de chaque taille est restitué. Les hauteurs sont celles du projet."""
import csv
from pathlib import Path
from math import pi, radians, cos
import bpy, bmesh
from mathutils import Vector as V
from taille import Z, Taille, patine, eventail, vect

DOS=Path(__file__).resolve().parent.parent/'mesures'
TERRASSE='Chevet • pinacles et corbeaux des chapelles'
ESCALIER='Escalier de dentelle'
ARC='Arcs-boutants • '

def lire(nom):
    with (DOS/(nom+'.csv')).open() as h:
        return list(csv.DictReader(h))

def siège(k):
    if k[0]=='R':return TERRASSE
    if k[1:3]=='03':return ESCALIER
    return ARC+k[1:3]

def supprimer(o,tranches):
    """Ne retirer que des volumes complets de la copie de travail."""
    bm=bmesh.new()
    bm.from_mesh(o.data)
    bm.verts.ensure_lookup_table()
    ids={i for a,b in tranches for i in range(a,b)}
    vs=[bm.verts[i] for i in ids]
    assert all(e.other_vert(v).index in ids for v in vs for e in v.link_edges),o.name
    # Reprojeter les seules faces raccourcies dans le repère métrique de la pierre.
    uv=bm.loops.layers.uv.active
    bm.normal_update()
    if o.name in (TERRASSE,ESCALIER):
        centre=91.856 if o.name==TERRASSE else 102.315
        for f in bm.faces:
            if not any(abs((o.matrix_world@v.co).z-centre)<.035 for v in f.verts):continue
            n=o.matrix_world.to_3x3()@f.normal
            u=Z.cross(n).normalized() if abs(n.z)<.999 else V((1,0,0))
            v=n.cross(u).normalized()
            for l in f.loops:
                p=o.matrix_world@l.vert.co
                l[uv].uv=(p.dot(u),p.dot(v))
    n=len(bm.faces)
    bmesh.ops.delete(bm,geom=vs,context='VERTS')
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    return n-len(o.data.polygons)

def anciennes(lignes,s):
    tranches={}
    secondaires={}
    for ligne in lignes:
        k=ligne['id']
        nom=siège(k)
        ab=s.objects[nom]
        j=int(ligne['premier_sommet'])
        v=ab.matrix_world@ab.data.vertices[j].co
        assert (v.xy-V((float(ligne['x_modele']),float(ligne['y_modele'])))).length<1.18
        if k[0]=='R':
            # Unité de 448 sommets. Console, fût et joint du garde-corps restent en place.
            ij=(j-440+56,j+8)
            # Ajuster la tête du dé sans bouger le lit portant le garde-corps.
            m=ab.matrix_world
            for u in range(j-440+36,j-440+40):
                v=ab.data.vertices[u]
                p=m@v.co
                assert abs(p.z-92.82)<.002
                p.z=91.856
                v.co=m.inverted()@p
        elif k=='E03':
            # Réduire le dernier lit de la souche octogonale sous le nouveau cordon.
            assert j==9504 and len(ab.data.vertices)==14320
            ij=(j-24,14320)
            m=ab.matrix_world
            for v in list(ab.data.vertices)[9416:9480]:
                p=m@v.co
                if p.z>102.28:
                    p.z=102.28+(p.z-102.28)*.028
                    v.co=m.inverted()@p
        else:
            ij=(j,j+2000)
        spans=tranches.setdefault(nom,[])
        spans.append(ij)
        if k[0]=='E' and k!='E03':
            # Les pointes secondaires viennent par groupes de cinq.
            extra=[]
            for start in (j+2000,j+2352,j+2704):
                extra.append(start)
            # Les baguettes des piles ont été recoupées à la fusion. Localiser
            # les deux dernières pointes par la cote de leur fleuron.
            for start in range(j+3056,len(ab.data.vertices)-351):
                v=ab.matrix_world@ab.data.vertices[start].co
                if abs(v.z-95.154)<.001:
                    extra.extend((start,start+352))
                    break
            assert len(extra)==5
            secondaires[k]=[]
            for start,h in zip(extra,[103.14,96.29,100.15,96.29,100.15]):
                q=[ab.matrix_world@ab.data.vertices[i].co for i in range(start,start+32)]
                assert abs(max(p.z for p in q)-h)<.001
                c=sum(q[:4],V())*.25
                a=q[0]-c
                from math import atan2
                secondaires[k].append((V((c.x,c.y,0)),atan2(a.y,a.x),h))
                spans.append((start,start+352))
    retraits={nom:supprimer(s.objects[nom],plages) for nom,plages in tranches.items()}
    return retraits,secondaires

def lits(g,p,a,profil,n,mat,taille):
    # Léger retrait des joints d'assise, arêtes adoucies sur les lits.
    sections=[profil[0]]
    for (z0,r0),(z1,r1) in zip(profil,profil[1:]):
        count=max(1,round((z1-z0)/taille))
        for i in range(1,count):
            z=z0+(z1-z0)*i/count
            r=r0+(r1-r0)*i/count
            sections.extend([(z-.008,r+.001),(z-.002,r-.008),(z+.003,r-.008),(z+.008,r-.001)])
        sections.append((z1,r1))
    g.fût(p,a,sections,n,mat,.026)

def rayon(profil,z):
    for (h,r),(k,q) in zip(profil,profil[1:]):
        if h<=z<=k:return r+(q-r)*(z-h)/(k-h)
    raise ValueError(z)

def crosse(g,p,a,n,profil,rangs,s,mat=1):
    # Le départ de la feuille mord l'arête. On conserve une arête vive
    # entre deux crochets, sans moulure rapportée tout le long de la flèche.
    for j,z in enumerate(rangs):
        for i,d in enumerate(eventail(a,n)):
            g.feuille(p+d*(rayon(profil,z)*.954)+Z*z,d,s*(1-.034*j+.01*((i+j)%3)),True,mat)

def contrefiche(g,p,a,h):
    # Dais latéraux aux niveaux 96,29 / 100,15 et chaperon à 103,14.
    s=.244 if h>102 else (.168 if h<98 else .18)
    g.fût(p,a,[(-2.63+h,s*.96),(h-1.31,s),(h-1.275,s*1.1),
                  (h-1.24,s*1.1),(h-1.15,s),(h-.147,.031)],4,0,.055)
    for d in eventail(a):
        for f in (.27,.65):
            g.feuille(p+d*((s*(1-f)+.031*f)*.92)+Z*(h-1.15+f),d,.074,False)
        u=p+d*(s*.92)
        g.fût(u,a,[(h-1.73,.042),(h-1.115,.041),(h-1.066,.065),
                    (h-1.024,.061),(h-.964,.027)],4,1,.08)
    g.fleuron(p,a,h,.205)

def nord(g,p,a,k):
    # Les deux culées au nord portent un deuxième épi plus élevé.
    axe=a+pi/2
    v=vect(axe)
    q=p+v*(.928 if k=='E09' else .984)+Z.cross(v)*(.008 if k=='E09' else .044)
    H=105.304 if k=='E09' else 105.365
    profil=[(101.49,.568),(102.05,.506),(102.57,.433),(103.21,.319),
            (104.04,.191),(H-.274,.061)]
    lits(g,q,axe,profil,4,0,.415)
    crosse(g,q,axe,4,profil,[102.76,103.72],.151)
    if k=='E10':
        # Ce lit présente un profil dissymétrique sur le relevé. L'épaulement
        # saillant se lit surtout sur le front et sur la joue gauche.
        for i,d in enumerate(eventail(axe)):
            g.feuille(q+d*.091+Z*104.736,d,[.143,.121,.086,.045][i],True)
        g.fût(q,axe,[(104.998,.075),(105.09,.105),(105.163,.128),
                     (105.212,.126),(105.274,.074)],8,0,0)
        g.fleuron(q,axe,H,.319)
    else:
        crosse(g,q,axe,4,profil,[104.73],.151)
        g.fleuron(q,axe,H,.373)

def tour(g,p,a,H):
    # Couronne pentagonale de l'escalier de Dentelle. La largeur du fût et
    # celle de la pyramide ne sont pas proportionnelles à la souche octogonale.
    g.fût(p,a,[(102.24,1.423),(102.31,1.418),(102.34,1.45),(102.409,1.45),
               (102.46,1.315),(102.515,1.286)],5,1)
    profil=[(102.462,1.26),(104.66,1.26),(105.04,1.225),(105.74,1.09),
            (106.84,.894),(107.75,.759),(109.12,.536),(110.2,.383),
            (111.91,.137),(112.146,.116)]
    lits(g,p,a,profil,5,0,.433)
    crosse(g,p,a,5,profil,[107.84,109.04,110.24],.254,3)
    g.fleuron(p,a,H,.877,5,3)
    for row in lire('couronne'):
        angle=radians(float(row['angle_deg']))
        d=vect(angle)
        r=float(row['rayon_haut_m'])
        h=float(row['z_max'])
        if row['type']=='angle':
            q=p+d*r
            g.fût(q,angle,[(102.38,.133),(102.52,.156),(102.59,.122),
                           (104.61,.121),(104.76,.154),(104.82,.172),
                           (105.74,.128),(106.33,.094),(h-.278,.134),
                           (h-.184,.169),(h-.126,.168),(h,.058)],5,0,.062)
            for c in (-1,1):
                g.fût(q+Z.cross(d)*(.105*c)-d*.055,angle,
                      [(102.44,.072),(104.59,.065),(104.76,.071),(105.85,.046)],7,2,0)
            for z in (105.12,105.70,106.22):
                g.feuille(q+d*.084+Z*z,d,.118,True,3)
        else:
            # Les demi-gâbles convergent au fleuron, chaque face contient
            # deux petites baies aveugles. Les nervures restent engagées.
            g.flanc(p,d,104.62,.705,2.26,1.021,True)
            g.fût(p+d*r,angle,[(106.42,.113),(106.74,.106),
                                (h-.22,.157),(h-.132,.157),(h,.068)],5,3)
            g.fût(p+d*1.007,angle,[(102.42,.072),(102.55,.095),(102.65,.072),
                                    (104.6,.069),(104.72,.091)],8,0,0)

# Section au départ du corps, rayon principal, ressaut au pied du gâble,
# hauteur des angles sculptés, niveaux des crochets sous la pointe et échelle.
FAMILLES={
    'I':(105.91,.354,2.52,1.61,[1.34,.724],.132,.373),
    'A':(102.03,.366,2.77,1.67,[1.36,.755],.138,.375),
    'M':(101.75,.55,2.98,1.99,[1.92,1.205],.164,.405),
    'E':(101.76,.744,3.97,2.71,[2.84,1.903,1.13],.19,.49),
    'R':(91.807,.491,3.91,2.27,[3.17,2.72,2.105,1.314],.15,.416),
}

def cretes(g,p,a,h,k):
    """Deux têtes basses. Les sections sont irrégulières et non interchangeables."""
    long=k=='R10'
    u=vect(a)
    v=Z.cross(u)
    c=p-u*(.083 if long else .063)
    # La coupe passe progressivement du dé oblong à deux lames croisées.
    def forme(base,profil):
        def tour(z,l,w):
            return [base+Z*z+u*(l*x)+v*(w*y) for x,y in [
                (.98,-.64),(1,-.47),(1,.47),(.98,.64),(.70,1),(-.70,1),
                (-.98,.64),(-1,.47),(-1,-.47),(-.98,-.64),(-.70,-1),(.70,-1)]]
        g.bloc([tour(*xyz) for xyz in profil],0)
    taille=.713 if long else .526
    forme(p,[(91.799,.49,.35),(91.858,taille,.356),(91.94,taille,.352),
             (91.985,taille-.025,.334),(92.38,taille-.035,.334),
             (92.39,taille-.047,.327),(92.40,taille-.035,.334),
             (92.68,taille-.048,.334),(92.91,taille-.099,.302),
             (93.18,taille-.192,.145),(93.48,taille-.27,.089)])
    dx=.582 if long else .398
    forme(c,[(92.65,dx,.234),(93.13,dx-.04,.145),(93.64,dx-.052,.078),
             (94.113,dx-.025,.074),(94.174,dx-.045,.061)])
    forme(c,[(92.54,.286,.348),(92.94,.241,.383),(93.17,.152,.381),
             (93.76,.085,.366),(94.057,.102,.319),(94.133,.061,.283)])
    for i,d in enumerate(eventail(a)):
        r=dx if i%2==0 else .347
        t=h if i==0 else h-(.259 if long and i%2 else .025+i*.005)
        q=c+d*r
        g.fût(q,a,[(92.69,.115),(92.84,.138),(93.04,.103),(93.77,.081),
                   (t-.249,.088),(t-.187,.133),(t-.123,.124),(t,.073)],4,0,.1)
        for z in (93.14,93.59,t-.206):
            g.feuille(q+d*.055+Z*z,d,.091,True)
    for d in eventail(a+pi/4):
        g.flanc(c,d,92.716,.229,1.06,.195,False)

def pyramide(g,p,a,h,fam,k):
    z0,r,dz,ep,rangs,feuille,b=FAMILLES[fam]
    base=h-dz
    zt=h-ep
    rs={'A':.294,'I':.284,'E':.432,'M':.308,'R':.31}[fam]
    debut={'I':.110,'A':.107,'E':.116,'M':.106,'R':.104}[fam]
    if fam=='R':
        # Reprise sur le socle à pans alignés avec le couronnement du relevé.
        g.fût(p,a,[(91.801,.49),(91.82,.546),(91.907,.512),(91.964,.477)],4,0)
    elif fam in ('E','M','A'):
        g.fût(p,a,[(z0,.92*r),(z0+.12,1.084*r),(z0+.21,1.084*r),
                    (z0+.266,r)],4,0)
    # Logement de la pente sur le dernier lit du fût.
    profil=[(z0,r),(base,r),(base+.14,r*.981),(zt,rs)]
    profil.extend([(h-.635,debut),(h-b*.757,.083 if fam=='E' else .065)])
    lits(g,p,a,profil,4,0,.417)
    crosse(g,p,a,4,profil,[h-z for z in rangs],feuille)
    g.fleuron(p,a,h,b)
    w=r*(.615 if fam in ('E','M') else .69)
    for i,d in enumerate(eventail(a)):
        # Les petits pinacles aux angles descendent jusqu'au fût. Ils
        # ne reproduisent pas en miniature toutes les crosses de la flèche.
        q=p+d*(r*{'E':.679,'M':.66}.get(fam,.899))
        t=zt+(.073 if fam in ('M','I') else .055)
        f=r*(.15 if fam in ('E','M') else .182)
        g.fût(q,a,[(base-.125,f*1.18),(base-.061,f*1.25),(base+.045,f),
                   (t-.306,f*.94),(t-.237,f*1.17),(t-.165,f*1.21),
                   (t-.118,f*1.01),(t,f*.57)],4,0,.085)
        for z in (base+.32*(t-base),base+.635*(t-base),t-.168):
            g.feuille(q+d*f*.76+Z*z,d,f*.949,False)
        if z0<base-.31:
            g.fût(p+d*r*.931,a,[(z0,.124*r),(base-.12,.129*r),(base+.057,.167*r)],7,2,0)
        # Accolades sur les quatre faces. Le sommet du gâble est engagé
        # dans le noyau, ses joues se détachent sur la pente.
        haut=(t-base)*.871
        g.flanc(p,vect(a+(i+.5)*pi/2),base,w,haut,(.605 if fam in ('E','M') else .648)*r)

def appliquer():
    s=bpy.context.scene
    coll=bpy.data.collections.new('Chevet • pinacles sculptés')
    s.collection.children.link(coll)
    coll.color_tag='COLOR_03'
    lignes=lire('axes')
    ids={l['id']:l for l in lire('orientation')}
    mats=patine(s.objects[ARC+'01'].material_slots[0].material)
    retraits,secondaires=anciennes(lignes,s)
    infos=[]
    for ligne in lignes:
        k=ligne['id'];fam=ligne['groupe']
        conf=ids[k]
        x,y,h,a=[float(conf[j]) for j in ('x','y','z','angle_deg')]
        p=V((x,y,0))
        g=Taille()
        if fam=='T':tour(g,p,radians(a),h)
        elif fam=='C':cretes(g,p,radians(a),h,k)
        else:pyramide(g,p,radians(a),h,fam,k)
        for q,rot,top in secondaires.get(k,[]):
            if k in ('E09','E10') and top>103:nord(g,p,radians(a),k)
            else:contrefiche(g,q,rot,top)
        obj=g.enregistrer(coll,'Pinacle • '+k,mats)
        obj['Source']='Drones-Center 2022. Les profils sculptés sont interprétés.'
        obj['Siège']=siège(k)
        obj['Axe (m)']=[x,y]
        obj['Orientation (°)']=a
        obj['Sommet du relevé (m)']=h
        infos.append(dict(id=k,objet=obj.name,siege=siège(k),pierres=len(g.debuts),
                          faces=len(g.f),crochets=g.crochets,accessoires=len(secondaires.get(k,[]))))
    return dict(retraits=retraits,ouvrages=infos)
