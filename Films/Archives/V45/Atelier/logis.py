"""Jonction du Châtelet et de la Merveille, coordonnées IGN69.
Le repère u suit la façade vers la tour polygonale. d est positif côté barbacane.
Les maillages remplacés sont conservés, modificateurs non appliqués.
"""
from maille import *
from math import sin,cos,pi,sqrt
import numpy as np
from random import Random
from shapely.geometry import box,Polygon
from shapely import constrained_delaunay_triangles as triangles

COL="V45 • Du Châtelet à la Merveille"
LOGIS='Merveille • logis et contreforts à l’est'
RETOUR='V44 • 10 · Raccord au logis ouest'
CAP='V44 • 04 · Tablettes et chaperons'
SCAN='Merveille'
TESTS=(LOGIS,CAP,SCAN)
C=1/sqrt(1+.22**2)
U=(-.22*C,C,0);D=(C,.22*C,0)
def xy(u,d):return 44+(d-.22*u)*C,21+(u+.22*d)*C
def pt(u,d,h):return (*xy(u,d),h)
def ud(x,y):return (y-21-.22*(x-44))*C,(x-44+.22*(y-21))*C
def caler(scene):
    # La V44 a déjà masqué le dessus du massif. Sélectionner l'îlot brut en
    # entier, y compris ses six sommets masqués. Tour et jours restent en place.
    ancien=scene.objects[RETOUR];ancien.hide_render=True;ancien.hide_viewport=True
    result={}
    def selection(c):
        return (abs(c.x-40.35)<.002 and abs(c.y-22.852)<.002) or (43.05<c.x<45 and 20.9<c.y<27.32 and c.z>53)
    result[LOGIS]=masquer(scene.objects[LOGIS],selection)
    for n in (CAP,SCAN):
        o=scene.objects[n]
        assert not o.library and not o.data.library and o.data.users==1 and MASQUE not in o.modifiers
        v=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',v)
        m=np.array(o.matrix_world);x,y,z=(v.reshape(-1,3)@m[:3,:3].T+m[:3,3]).T
        u,d=ud(x,y)
        if n==CAP:
            # Les sept anciennes couvertines du retour. Ne toucher ni à l'arc,
            # ni à la dernière pierre du tambour.
            k=(np.abs(z-72.17)<.0002)|(np.abs(z-72.331)<.0002)
            k&=(x<44.06)&(y<21.12)&(y>=18.)
            assert int(k.sum())==168,k.sum()
        else:
            # Déposer les lambeaux de l'ancien fond de cour sous la reprise
            # et le fragment du couronnement qui traversait le solin sud.
            k=(u>-3.65)&(u<5.32)&(d>-5.25)&(d<-1.46)&(z<62.78)
            k|=(u>-4.15)&(u<4.68)&(d>np.where(u< -1.51,-5.877,-6.638-.103*u))&(d<-3.82)&(z<68.2)
            k|=(u>4.18)&(u<6.72)&(d>-5.991)&(d<-3.52)&(z<67.35)
            k|=(u>-3.834)&(u<-.2)&(d>-2.02)&(d<.01)&(z>61.84)&(z<73.2)
        ids=np.flatnonzero(k).tolist()
        g=o.vertex_groups.new(name=MASQUE);g.add(ids,1.,'REPLACE')
        mod=o.modifiers.new(MASQUE,'MASK');mod.vertex_group=MASQUE;mod.invert_vertex_group=True
        result[n]=len(ids)
    return result

def bloc(ob,l,r,a,b,h,H,m=M_MOELLON):
    ob.boite(xy(l,a),tuple((r-l)*i for i in U[:2]),tuple((b-a)*i for i in D[:2]),h,H,m)
def tranche(ob,v,h,H,m):
    ob.prisme([pt(u,d,h) for u,d in v],[pt(u,d,H)for u,d in v],m)
def plan(ob,P,d,mat):
    for q in triangles(P).geoms:
        ob.face([pt(x,d,z)for x,z in list(q.exterior.coords)[:-1]],mat,vers=D if d>-.8 else tuple(-i for i in D))
def profil(ob,l,r,v,m):
    ob.prisme(*[[pt(x,d,h)for d,h in v]for x in (l,r)],m)
def sol(u,d):
    return 61.128+.0061*(u-1.3)**2+.018*max(0,-d-2.45)+.135*max(0,u-4.)+.086*max(0,-2.52-u)
def construire(collection):
    objets=[Maille('V45 • %02d · %s'%(i+1,n)) for i,n in enumerate([
        'Soubassement et palier','Parement à cinq jours','Contrefort à retraits','Larmiers et cordons',
        'Piédroits et traverses','Fonds et grilles','Chemin de ronde','Merlons et embrasures',
        'Chaperon rampant','Assises côté barbacane','Dalles du fond de cour','Solins et caniveau','Retour de la Merveille'])]
    base,mur,pilier,cord,jamb,ver,chemin,mer,cap,pier,dalles,fer,raccord=objets
    rng=Random(4521)
    # Le soubassement s'arrête sur la rive du degré, sous le nouveau dallage.
    bloc(base,-4.02,8.43,-6.34,-1.694,42,61.101)
    bloc(base,-3.16,6.92,-1.72,-.08,42,53.675)
    profil(base,-.913,6.91,[(-.096,53.474),(.312,53.474),(-.007,55.81),(-.096,55.81)],M_MOELLON)
    # Façades percées. Chaque jour comporte ses deux tableaux et un ébrasement.
    # Les deux baies gauches, la traverse et les petits jours suivent la vue 028.
    jours=[(1.092,58.42,.343,1.269),(1.295,62.71,.82,2.42),(1.295,66.95,.838,1.528),
           (4.645,63.19,.42,1.57),(4.645,66.95,.441,1.48)]
    for h,H,d in [(53.65,62.17,-.016),(62.17,71.31,-.133)]:
        l=-3.10;r=6.92
        fond=box(l,h,r,H);trous=[]
        for j,(u,z,b,a)in enumerate(jours):
            if not h<z<H:continue
            q=box(u-b/2,z,u+b/2,z+a);fond=fond.difference(q)
            x,y,X,Y=q.bounds;trous.append((x,y,X,Y))
            def baie(p,t):
                return [pt(k,p,v) for k,v in [(x+t,y+t),(X-t,y+t),(X-t,Y-t),(x+t,Y-t)]]
            for p1,t1,p2,t2 in [(d,0,d-.215,.061),(d-.215,.061,d-.365,.061),(d-.365,.061,d-.698,.026)]:
                P=baie(p1,t1);Q=baie(p2,t2)
                for i in range(4):
                    f=[P[i-1],P[i],Q[i],Q[i-1]]
                    jamb.face(f,M_TAILLE,vers=np.subtract(pt(u,d-.42,z+a/2),f[0]))
            # Profondeur réelle et fonds sombres derrière l'embrasure.
            bloc(ver,x+.012,X-.012,d-.67,d-.59,y+.018,Y-.018,M_NOIR)
            if j==1:
                bloc(jamb,x-.041,X+.041,d-.42,d+.017,y+1.327,y+1.456,M_TAILLE)
            for x1 in np.arange(x+.134,X-.08,.153):
                bloc(ver,x1,x1+.017,d-.318,d-.287,y+.017,Y-.017,M_FER)
            for zz in np.arange(y+.36,Y-.16,.371):
                bloc(ver,x-.01,X+.01,d-.314,d-.291,zz,zz+.018,M_FER)
            for xx in (x,X):
                count=round(a/.32)
                for e in range(count):
                    t=rng.uniform(.135,.253)
                    L,R=(xx-t,xx+.014) if xx==x else (xx-.014,xx+t)
                    bloc(jamb,L,R,d-.108,d+.04,y+e*a/count+.003,y+(e+1)*a/count-.003,M_TAILLE)
            bloc(jamb,x-.169,X+.169,d-.101,d+.077,y-.144,y+.005,M_PT)
            bloc(jamb,x-.216,X+.216,d-.136,d+.033,Y-.004,Y+.229,M_TAILLE)
        plan(mur,fond,d,M_MOELLON)
        plan(mur,box(l,h,r,H),-1.724,M_MOELLON)
        for x,t in [(l,-1),(r,1)]:
            mur.face([pt(x,v,w)for v,w in [(d,h),(-1.724,h),(-1.724,H),(d,H)]],M_MOELLON,vers=tuple(t*s for s in U))
        # Assises décalées, tailleur de pierre. Éviter les tranches aux ébrasements.
        z=h
        while z<H-.01:
            Y=min(H,z+rng.uniform(.261,.354));x=-.72-rng.uniform(0,.395)
            while x<6.79:
                X=min(6.807,x+rng.uniform(.423,.772))
                P=box(x+.005,z+.005,X-.005,Y-.005)
                for i,j,k,t in trous:P=P.difference(box(i-.169,j-.124,k+.169,t+.187))
                for q in getattr(P,'geoms',[P]):
                    if q.area<.011:continue
                    t=rng.uniform(.006,.024)
                    J=list(q.exterior.coords)
                    for (i,j),(k,w) in zip(J,J[1:]):
                        pier.face([pt(i,d-.007,j),pt(k,d-.007,w),pt(k,d+t,w),pt(i,d+t,j)],M_PT,loin=pt(q.centroid.x,d,q.centroid.y))
                    plan(pier,q,d+t,M_PT)
                x=X
            z=Y

    # Contrefort unique, vertical à chaque étage. Deux ressauts sous le
    # parapet, fruit au pied et atténuation du saillant en tête.
    def cadre(w,r,h):
        return [pt(3.296+a*w,d,h)for a,d in [(-1,-.196),(1,-.196),(1,r),(-1,r)]]
    etages=[(42,.874,1.04),(53.21,.874,1.04),(55.69,.84,.937),(59.25,.829,.92),(61.86,.8,.65),(62.16,.796,.571),(65.43,.789,.548),(65.75,.749,.438),(69.37,.747,.417),(70.22,.704,.39),(71.29,.692,.39)]
    for (a,w,f),(b,t,g)in zip(etages,etages[1:]):
        pilier.prisme(cadre(w,f,a),cadre(t,g,b),M_MOELLON,fonds=False)
        n=round((b-a)/.312)
        for i in range(n):
            z=a+(b-a)*i/n;Z=a+(b-a)*(i+1)/n
            if Z<53:continue
            mid=(i+.5)/n;dep=f+(g-f)*mid;W=w+(t-w)*mid
            cuts=[-W,-.31,.326,W] if i%2 else [-W,.012,W]
            for x,X in zip(cuts,cuts[1:]):
                def rive(h):
                    r=f+(g-f)*(h-a)/(b-a)
                    return [pt(3.296+p,q+r,h)for p,q in [(x+.005,-.112),(X-.005,-.112),(X-.005,.024),(x+.005,.024)]]
                pier.prisme(rive(z+.005),rive(Z-.005),M_TAILLE)
    for h,r,t,w in [(56.1,.921,.07,.85),(56.22,.943,.064,.85),(56.36,.957,.081,.85),(62.05,.576,.112,.83),(65.5,.561,.102,.806),(69.43,.42,.107,.754)]:
        pilier.prisme(cadre(w+.029,r+.095,h),cadre(w,r+.042,h+t),M_TAILLE)
    for h,d in [(56.18,.004),(62.091,.018),(70.697,-.093)]:
        for l,r in [(-.87,2.53),(4.05,6.882)]:
            profil(cord,l,r,[(d-.213,h-.081),(d+.028,h-.081),(d+.112,h-.007),(d+.116,h+.066),(d-.066,h+.139),(d-.213,h+.139)],M_PT)
    # Chemin de ronde, de la toiture V44 à la tour conservée.
    # À gauche, le plancher se glisse sous le dallage de la tourelle.
    bloc(chemin,-3.171,6.911,-1.751,-.065,71.237,71.312)
    tranche(chemin,[(-3.131,-1.201),(-.304,-1.206),(-.146,.07),(-.904,.714),(-2.91,.77)],69.95,71.303,M_MOELLON)
    for i in range(17):
        a=-3.15+i*.566;b=a+.56
        bloc(chemin,a,b,-1.124,-.289,71.293,71.338+rng.uniform(-.005,.005),M_TAILLE)
    bloc(chemin,-3.18,6.573,-1.735,-1.114,71.26,71.99)
    bloc(fer,-3.128,6.396,-1.133,-1.004,71.321,71.373,M_PLOMB)
    # Chaperon côté cour, pente mesurée sur les deux lignes de vol.
    for i in range(15):
        l=-3.258+i*.646
        profil(cap,l,l+.64,[(-1.929,71.948),(-1.048,71.948),(-1.048,72.089),(-1.929,72.483)],M_PT)
        profil(cap,l-.002,l+.64,[(-1.972,72.476),(-1.026,72.055),(-1.026,72.095),(-1.972,72.516)],M_TAILLE)
    # Tracé polygonal du parapet. Les pierres du nez rejoignent les deux
    # retours obliques et le parapet de la tourelle occidentale.
    contour=[(-.392,.009),(1.523,.009),(2.755,.454),(3.817,.421),(5.252,.022),(6.996,.03)]
    def largeur(x):return float(np.interp(x,*zip(*contour)))
    haut=[(-.472,.003),(.784,1.887),(2.654,3.158),(3.251,3.963),(5.076,5.781),(5.862,6.794)]
    for (l,d),(r,e)in zip(contour,contour[1:]):
        def pr(a,b,t,T,z,Z,o,m):
            tranche(o,[(a,largeur(a)+t),(b,largeur(b)+t),(b,largeur(b)+T),(a,largeur(a)+T)],z,Z,m)
        pr(l,r,-.46,.011,71.222,72.151,mer,M_MOELLON)
        pr(l,r,-.512,.041,71.093,71.284,cord,M_TAILLE)
        pr(l,r,-.52,.087,71.209,71.317,cord,M_PT)
        for a,b in haut:
            x=max(l,a);y=min(r,b)
            if y<=x:continue
            pr(x,y,-.416,.012,72.115,72.683,mer,M_MOELLON)
            n=max(1,round((y-x)/.479))
            for j in range(n):
                X=x+(y-x)*j/n;Y=X+(y-x)/n
                pr(X+.002,Y-.002,-.449,.026,72.67,72.792,cap,M_TAILLE)
        for a,b in [(.003,.784),(1.887,2.654),(3.158,3.251),(3.963,5.076),(5.781,5.862),(6.794,7)]:
            x=max(l,a);y=min(r,b)
            if y>x:pr(x-.006,y+.006,-.476,.024,72.123,72.246,cap,M_PT)
    # Le saillant du contrefort porte le redan du chemin.
    tranche(chemin,[(1.55,-.18),(5.234,-.19),(3.812,.415),(2.759,.453)],71.18,71.339,M_PT)
    # Consoles de granit sous les changements de direction du couronnement.
    for x in (1.82,2.225,2.55,4.095,4.41,4.782):
        k=largeur(x)-.012
        profil(cord,x-.135,x+.135,[(-.167,70.288),(-.103,70.288),(k,71.013),(k,71.117),(-.167,71.117)],M_TAILLE)
    # Le plancher arrière rejoint les ressauts du relevé ouest. Calepinage
    # interprété, sans nouvelle circulation à travers le mur de défense.
    for j in range(10):
        d=-6.32+j*.468;e=d+.461
        x=-4.003
        while x<8.15:
            X=min(x+rng.uniform(.62,.965),8.394)
            if X>7.96:X=8.394
            P=[(x,d),(X,e-.461),(X,e),(x,e)]
            def alt(u,v):return sol(min(6.65,u),v)+rngdelta
            rngdelta=rng.uniform(-.003,.003)
            dalles.prisme([pt(u,v,61.076)for u,v in P],[pt(u,v,alt(u,v))for u,v in P],M_PAVE)
            x=X+.008
    for i in range(18):
        l=-3.87+i*.506;r=l+.502
        P=[(l,-2.015),(r,-2.015),(r,-1.694),(l,-1.694)]
        dalles.prisme([pt(x,y,61.072) for x,y in P],[pt(x,y,sol(x,y)+.033)for x,y in P],M_TAILLE)
    for i in range(3):
        h=sol(.698,-1.993)+.043
        bloc(fer,.551,.923,-2.002+i*.076,-1.972+i*.076,h-.014,h,M_FER)
    # Retour sous le rampant de la Merveille, adossé à la tour conservée.
    profil(raccord,5.588,8.205,[(-6.221,60.95),(-3.321,60.95),(-3.321,65.829),(-6.221,65.829)],M_MOELLON)
    for j in range(8):
        a=5.582+.333*j
        def arete(x):
            z=66.024+(x-5.582)*.916
            return [pt(x,d,h)for d,h in [(-6.247,65.813),(-3.323,65.813),(-3.323,z),(-6.247,z)]]
        raccord.prisme(arete(a),arete(a+.333),M_LAUZE,fonds=False)
    # Degré occidental, montée moyenne de 49 cm par mètre. L'IGN restitue la
    # pente et le palier. Le nombre de marches reste une hypothèse.
    def bord(u):return -5.151-.104*u
    def dessus(u):return 66.472+.493*min(2.75,u)
    def zone(l,r,d,e,a,b,ma,m):
        P=[(l,bord(l)+d),(r,bord(r)+d),(r,bord(r)+e),(l,bord(l)+e)]
        ma.prisme([pt(x,y,a(x))for x,y in P],[pt(x,y,b(x))for x,y in P],m)
    # Fût du garde-corps rampant et assise de fond, sans doublage du relevé.
    zone(-4.295,2.755,-.295,.0,lambda u:60.85,lambda u:dessus(u)-.127,raccord,M_MOELLON)
    zone(2.753,4.63,-.31,-.028,lambda u:61.063,lambda u:dessus(u)-.105,raccord,M_MOELLON)
    for j in range(16):
        x=-4.288+.556*j
        zone(x,x+.552,-.329,.033,lambda u:dessus(u)-.14,lambda u:dessus(u),cap,M_TAILLE)
    for j in range(19):
        u=-4.281+j*.358;H=65.677+.493*(u+.179)
        zone(u,u+.359,-1.98,-.259,lambda x:60.891,lambda x:H-.053,raccord,M_MOELLON)
        zone(u-.025,u+.355,-1.98,-.273,lambda x:H-.065,lambda x:H,dalles,M_TAILLE)
    zone(2.51,4.718,-1.691,-.27,lambda u:61.024,lambda u:66.971,raccord,M_PAVE)
    zone(4.713,6.112,-1.05,-.045,lambda u:60.964,lambda u:67.896,raccord,M_MOELLON)
    # Appui continu sur la rive ouest du degré, à la limite du scan.
    zone(-2.157,2.684,-1.906,-1.386,lambda u:61.082,lambda u:dessus(u)-.173,raccord,M_MOELLON)
    zone(2.671,4.586,-1.838,-1.305,lambda u:61.084,lambda u:67.559,raccord,M_MOELLON)
    for a in range(12):
        t=-2.21+.555*a
        zone(t,t+.55,-1.85,-1.356,lambda u:dessus(u)-.375,lambda u:dessus(u)-.068,cap,M_TAILLE)
    # Laisser une largeur constante au chemin de ronde à l'approche du toit.
    bloc(chemin,-3.947,-3.064,-1.755,-.761,61.08,71.321)
    bloc(chemin,-3.965,-3.17,-1.758,-1.116,71.271,71.993)
    profil(cap,-3.987,-3.264,[(-1.946,71.951),(-1.037,71.951),(-1.037,72.085),(-1.946,72.508)],M_TAILLE)
    # Les prismes consécutifs partagent parfois une face de fermeture interne.
    # Retirer les deux faces opposées, y compris les UV de leurs boucles.
    for ma in objets:
        communs={};sup=set()
        for i,f in enumerate(ma.f):
            cle=tuple(sorted(ma.v[k] for k in f))
            if cle in communs:sup.update((communs.pop(cle),i))
            else:communs[cle]=i
        if sup:
            faces=[];verts=[];uv=[];mats=[]
            for i,f in enumerate(ma.f):
                if i in sup:continue
                faces.append(list(range(len(verts),len(verts)+len(f))))
                verts.extend(ma.v[k] for k in f);uv.extend(ma.uv[k] for k in f);mats.append(ma.m[i])
            ma.v,ma.f,ma.uv,ma.m=verts,faces,uv,mats
    resultats=[]
    for ma in objets:
        ob=ma.objet(collection)
        if ma in (pier,cord,cap,pilier,jamb,mer,chemin):
            for j,mat in enumerate(ob.data.materials):
                if mat.name in (M_TAILLE,M_PT,M_COURONNE):
                    ob.data.materials[j]=bpy.data.materials['Châtelet  •  Assises et encorbellement']
            a=ob.data.attributes.new('MSM • assise','FLOAT','FACE')
            a.data.foreach_set('value',np.array([.995+.093*sin(53.3*f.center.z+3.1*f.center.x+f.center.y*2.3) for f in ob.data.polygons],'f'))
        ob['releve']='IGN LiDAR HD · bandes 21 et 22 · IGN69'
        ob['interpretation']='Niveaux et profils du relevé. Baies d’après la vue 028. Calepinage, embrasures et finitions interprétés. Voir Mont-V45.pdf.'
        resultats.append(dict(nom=ob.name,sommets=len(ma.v),faces=len(ma.f)))
    return resultats
