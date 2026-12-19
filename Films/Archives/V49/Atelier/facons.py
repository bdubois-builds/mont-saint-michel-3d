"""Façonnés, relief des solins et raccords maçonnés des trois combles."""
from ecaille import *
from mathutils import Vector
M_PLOMB='Faîtages et solins • plomb patiné'
def ligne(m,a,b,r,t,mat=M_PLOMB,n=9):
    p=Vector(a);v=Vector(b);w=(v-p).normalized()
    i=w.orthogonal().normalized();j=w.cross(i)
    def section(o,d):return [o+d*(i*cos(k*2*pi/n)+j*sin(k*2*pi/n))for k in range(n)]
    m.prisme(section(p,r),section(v,t),mat)
def liaison(m,f,i,j,A,B):
    # Bande de métal pliée sur la ligne exacte d'intersection des deux versants.
    vx,vy=B[0]-A[0],B[1]-A[1];L=hypot(vx,vy);tx,ty=-vy/L,vx/L
    a,b=f.plans[i],f.plans[j]
    def point(t,d,z):
        x=A[0]+vx*t+tx*d;y=A[1]+vy*t+ty*d
        return f(x,y,min(plan(a,x,y),plan(b,x,y))+z)
    def bande(l,r,k):
        for sign in (-1,1):
            def profil(t):
                return [point(t,sign*d,z)for d,z in [(0,.046+k),(.025,.052+k),(.12,.021+k),(.12,.003+k),(0,.014+k)]]
            m.prisme(profil(l),profil(r),M_PLOMB)
    bande(0,1,0)
    n=max(2,round(L/1.12))
    for b0 in range(1,n):
        p=b0/n;bande(p-.015/L,p+.015/L,.014)
    ligne(m,point(0,0,.04),point(1,0,.04),.024,.024)
    # Crête découpée visible sur le retour du cloître. Rythme interprété.
    if f is C:
        for t in np.linspace(.044,.946,36):
            m.prisme([point(t+h,-.011,z)for h,z in [(-.011,.042),(-.006,.092),(0,.118),(.006,.092),(.011,.042)]],
                     [point(t+h,.011,z)for h,z in [(-.011,.042),(-.006,.092),(0,.118),(.006,.092),(.011,.042)]],M_FER)
def solin(m,f,p,q,eq,d=.103):
    # Relevé contre le bâti. Le pied est couvert par la bavette.
    x,y=p;X,Y=q
    h=hypot(Y-y,X-x)
    def bord(t):
        return [f(x+(X-x)*t+(Y-y)*u/h,y+(Y-y)*t-(X-x)*u/h,
            plan(eq,x+(X-x)*t+(Y-y)*u/h,y+(Y-y)*t-(X-x)*u/h)+v)
            for u,v in [(-.009,-.018),(-.009,.153),(.012,.153),(.012,.043)]]
    m.prisme(bord(0),bord(1),M_PLOMB)
    def bav(t):
        def pt(u,v):
            r=x+(X-x)*t+(Y-y)*u/h;s=y+(Y-y)*t-(X-x)*u/h
            return f(r,s,plan(eq,r,s)+v)
        return [pt(.007,.042),pt(d,.022),pt(d,.005),pt(.007,.018)]
    m.prisme(bav(0),bav(1),M_PLOMB)
def bandeau(m,f,a,b,eq,p=0.056):
    x,y=a;X,Y=b;L=hypot(Y-y,X-x);u=(Y-y)/L;v=(x-X)/L
    def P(t,r,h):
        U=x+t*(X-x);V=y+t*(Y-y)
        return f(U+r*u,V+r*v,plan(eq,U,V)+h)
    def bague(t):
        return [P(t,r,z)for r,z in [(-.025,-.038),(.013,-.028),(.013,-.128),(-.018,-.145),(-.035,-.112)]]
    m.prisme(bague(0),bague(1),M_PLOMB)
    def gout(t,a,b):
        return [P(t,p+r*cos(q*pi/8),-.075-r*sin(q*pi/8))for r,q in [(a,kk)for kk in range(9)]+[(b,kk)for kk in range(8,-1,-1)]]
    # Gouttière creuse et lèvres roulées.
    for k in range(8):
        def section(t,a,b):
            w=gout(t,a,b);return [w[k],w[k+1],w[16-k],w[17-k]]
        m.prisme(section(0,.058,.05),section(1,.058,.05),M_PLOMB,False)
    for r in (p-.055,p+.055):ligne(m,P(0,r,-.075),P(1,r,-.075),.009,.009)
    for t in np.linspace(.04,.96,max(2,round(L/.62))):
        for k in range(8):
            m.prisme(section_brace(gout(t-.011/L,.066,.057),k),section_brace(gout(t+.011/L,.066,.057),k),M_FER,False)
def section_brace(w,k):return [w[k],w[k+1],w[16-k],w[17-k]]
def massif(m,f,P,bas,haut,mat=M_PAVE):
    def pts(h):return [f(x,y,h(x,y)if callable(h)else h)for x,y in P]
    m.prisme(pts(bas),pts(haut),mat)
def chatiere(m):
    # Petite ouverture abritée sur la pente extérieure, voir M19 et M40.
    def p(x,y,z):
        return C(2.61+x,y,plan(C.plans[1],2.61+x,y)+z)
    m.prisme([p(u,.892,h)for u,h in [(-.206,.018),(.206,.018),(.206,.164),(-.206,.164)]],
             [p(u,.926,h)for u,h in [(-.206,.018),(.206,.018),(.206,.164),(-.206,.164)]],M_NOIR)
    for t in (-.19,-.125,-.063,0,.063,.125,.19):
        ligne(m,p(t,.94,.018),p(t,.94,.169),.007,.007,M_FER,6)
    for t in [-.214,.2]:
        def joue(x):return [p(x,.553,0),p(x,.95,0),p(x,.95,.192),p(x,.553,.036)]
        m.prisme(joue(t),joue(t+.014),M_PLOMB)
    def jupe(h):return [p(u,y,z+h)for u,y,z in [(-.224,.542,.026),(.224,.542,.026),(.243,.988,.189),(-.243,.988,.189)]]
    m.prisme(jupe(0),jupe(.026),M_PLOMB)
    ligne(m,p(-.243,.988,.192),p(.243,.988,.192),.015,.015,M_PLOMB)
def appuis(f,m,metal):
    for j in f.joints:liaison(metal,f,*j)
    if f is C:
        chatiere(metal)
        # Sous le mur à redents, les assises portent le chaperon conservé.
        for k in range(12):
            h=81.61+.263*k
            v=-2.215
            while v<.014:
                V=min(.044,v+(.44 if k%2 and v< -2.2 else .697))
                if V>-.16:V=.044
                if h+.26>plan(C.plans[0],4.46,v)-.085:
                    massif(m,C,rect(4.449,4.637,v+.002,V-.002),h,h+.259,M_TAILLE)
                v=V
        for i,sgn in enumerate([-1,1]):
            e=f.plans[i]
            a,b=sorted((sgn*2.26,sgn*2.466))
            massif(m,C,rect(.19,4.78,a,b),81.245,lambda x,y:plan(e,x,y)-.064)
            # Retombée derrière les joues de rive, sous le premier rang.
            x,y=sorted((sgn*2.403,sgn*2.631))
            niveau=82.646 if i==0 else 82.573
            if i==1:massif(m,C,rect(.21,4.58,x,y),82.24,niveau-.104)
            else:massif(m,C,rect(.21,4.58,x,y),82.246,niveau-.105)
            for k in range(9):
                l=.194+.489*k
                massif(m,C,rect(l,l+.485,x-.043,y+.044),niveau-.122,niveau+.043,M_TAILLE)
            for u,v in [(.236,1),(4.449 if i==0 else 4.564,-1)]:
                lo,hi=sorted((.045,sgn*2.29))
                if v<0:lo,hi=hi,lo
                solin(metal,C,(u,lo),(u,hi),e)
            # Panne de liaison contre le pignon à redents.
            lo,hi=sorted((.04545,sgn*2.312))
            massif(m,C,rect(4.491,4.773,lo,hi),81.265,lambda x,y:plan(e,x,y)-.059)
    if f is R:
        for i,sgn in enumerate([-1,1]):
            e=f.plans[i]
            k,b=sorted((.02379,sgn*(5.784 if i==0 else 5.882)))
            solin(metal,R,(1.834,k),(1.834,b),e,.139)
            solin(metal,R,(36.011,b),(36.011,k),e,.139)
            # Lit de plomb suivant la rupture de pente relevée autour de 85,10 m.
            # Les deux chéneaux sont à la même cote malgré la dissymétrie du grand toit.
            depart=5.727 if i==0 else 5.831
            fin=6.197
            def profil(x):
                return [R(x,sgn*y,z)for y,z in [(depart,84.843),(fin,84.843),(fin,85.067),(depart,85.067)]]
            m.prisme(profil(1.785),profil(36.054),M_PAVE)
            def zinc(x,h):
                return [R(x,sgn*y,z+h)for y,z in [(depart,85.061),(fin,85.061),(fin,85.094),(depart,85.094)]]
            metal.prisme(zinc(1.792,0),zinc(36.041,0),M_PLOMB)
            def bav(x):
                return [R(x,sgn*y,z)for y,z in [(6.113,85.085),(6.18,85.085),(6.18,85.285),(6.154,85.285),(6.154,85.158)]]
            metal.prisme(bav(1.8),bav(36.04),M_PLOMB)
            for x in np.linspace(2.14,35.601,34):
                metal.prisme(zinc(x,.019),zinc(x+.027,.019),M_PLOMB)
            if i==0:
                # Trois lits côté comble et chaperon légèrement bombé côté sud.
                # Dos noyé dans le parement existant. Les joints suivent les travées.
                for k in range(3):
                    z=85.09+.248*k;l=1.813
                    while l<36.021:
                        h=min(36.056,l+(.425 if k%2 and l<1.9 else .731))
                        if 36.056-h<.19:h=36.056
                        massif(m,R,rect(l+.003,h-.003,-6.282,-6.169-.009*sin(l*15+k)),z,z+.244,M_TAILLE)
                        l=h
                for j in range(49):
                    x=1.806+(36.051-1.806)*j/49
                    def pierre(u):
                        return [R(u,v,h+.005*sin(12.2*j))for v,h in [(-6.456,85.823),(-6.139,85.823),(-6.139,85.972),(-6.166,85.998),(-6.303,86.011),(-6.428,85.992),(-6.456,85.972)]]
                    m.prisme(pierre(x+.002),pierre(x+.697),M_TAILLE)
            # Chaperon rampant du mur de la Croix, sur le lit de mortier d'origine.
            for j in range(17):
                d=6.41/17
                def profil(v):
                    y=-.01+sgn*v;h=93.345-8.596*v/6.41
                    return [R(x,y,h+z)for x,z in [(36.014,-.044),(37.027,-.044),(37.027,.064),(36.99,.099),(36.052,.099),(36.014,.064)]]
                m.prisme(profil(j*d+.0018),profil((j+1)*d-.0018),M_TAILLE)

    if f is S:
        # Raccord sans déplacement du linteau des baies jumelles et du porche.
        for i,P in enumerate(S.pans):
            for k,v in enumerate(P):
                u=P[k-1];a=S.plans[i]
                if abs(u[1]-13.075)<.01 and abs(v[1]-13.075)<.01:
                    solin(metal,S,(v[0],13.136),(u[0],13.136),a)
                elif abs(u[0]+6.195)<.01 and abs(v[0]+6.195)<.01:
                    solin(metal,S,(-6.138,u[1]),(-6.138,v[1]),a)
                elif min(u[1],v[1])>19.5 or min(u[0],v[0])>2.69:
                    bandeau(metal,S,u,v,a)
        # Retour nord en pente. Les allèges existantes et les deux petites pièces restent en place.
        for lo,hi,i in [(13.115,13.45,0),(13.45,18.28,2),(18.28,19.543,1)]:
            def bas(x,y):return 26.478 if hi<18.4 else 26.562-(y-17.9)*.408
            massif(m,S,rect(2.456,2.634,lo,hi),bas,lambda x,y:S.z(x,y)-.081)
        for lo,hi in [(13.094,16.162),(16.162,19.69)]:
            massif(m,S,rect(-6.134,-5.973,lo,hi),26.39 if hi<17 else 26.155,lambda x,y:S.z(x,y)-.045)
        massif(m,S,rect(-6.117,2.612,17.787,17.923),26.455,lambda x,y:S.z(x,y)-.079)
        massif(m,S,[(-6.106,19.475),(2.62,19.426),(2.62,19.545),(-6.106,19.65)],
                lambda x,y:26.134 if x<.035 else 25.881,lambda x,y:plan(S.plans[1],x,y)-.054)

