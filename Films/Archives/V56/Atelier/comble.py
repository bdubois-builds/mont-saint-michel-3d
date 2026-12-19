"""Croupe à trois pans. Ardoises décalées et découpées au droit des arêtiers."""
from gardes import *
fin=-13.26
ux,dx,ht=-.416,-5.218,81.941
az=76.003
a,b,front=-5.119,4.274,-.475
def toit(plan,u,d):
    return az+(ht-az)*[ (front-d)/(front-dx),(u-a)/(ux-a),(b-u)/(b-ux)][plan]
def portee(plan,t):
    if plan==0:return a+(ux-a)*t,b+(ux-b)*t
    return fin,front+(dx-front)*t
def p(plan,x,t):
    # Absorber la différence de cote au dernier mètre, sans changer le reste du versant.
    u,z,d=[(x,az+(ht-az)*t,front+(dx-front)*t),(a+(ux-a)*t,az+(ht-az)*t,x),(b+(ux-b)*t,az+(ht-az)*t,x)][plan]
    return (u,z+surlongueur(u,d),d)
def surlongueur(u,d):
    if u<ux:h=.352+(.169-.352)*(u-a)/(ux-a)
    else:h=.092+.076*(u-b)/(ux-b)
    return max(0,min(1.,(fin+1.55-d)/1.55))*h
def lame(lot,plan,q,mat,prof,bat=0,saillie=0):
    t=max(c[1]for c in q);l=min(c[1]for c in q)
    x=np.array([p(plan,*c)for c in q])
    if np.cross(x[1]-x[0],x[-1]-x[0])[1]<0:x=x[::-1];q=q[::-1]
    delta=np.array([saillie+bat*(t-s)/(t-l)for _,s in q])
    low=x.copy();low[:,1]+=delta-prof
    x[:,1]+=delta
    lot.anneaux([low,x],mat)
def couverture(volige,ardoises,noue):
    for plan,lot in enumerate(ardoises):
        x,X=portee(plan,0);u,U=portee(plan,.9997)
        if plan==0:lame(volige,plan,[(x,0),(X,0),(U,.9997),(u,.9997)],'schiste5',.206,0,-.022)
        else:
            for g,h in [(fin,fin+1.55),(fin+1.55,-5.222)]:
                lame(volige,plan,[(g,0),(h,0),(h,.9997),(g,.9997)],'schiste5',.206,0,-.022)
            lame(volige,plan,[(-5.222,0),(X,0),(U,.9997),(-5.222,.9997)],'schiste5',.206,0,-.022)
        n=47
        for j in range(n):
            z=j/n;Z=(j+.999)/n
            if j==n-1:Z=.9995
            x,X=portee(plan,z);u,U=portee(plan,Z)
            # Les rives de chaque rang suivent les lignes vraies des intersections.
            e=R.uniform(.208,.225)
            w=R.uniform(0,.044)+(.094 if j%2 else 0)
            t=np.arange(u+.104+w,U-.118,e).tolist()
            seq=[(x,u)]+[(v,v) for v in t]+[(X,U)]
            for (h,H),(y,Y) in zip(seq,seq[1:]):
                t=.0022 if Y-H>.016 else .00028
                q=[(h+t,z),(y-t,z),(Y-t,Z),(H+t,Z)]
                lame(lot,plan,q,'schiste'+str(R.choices([1,2,3,4,5],[27,23,18,20,12])[0]),.047,R.uniform(.018,.027),R.uniform(-.004,.005))
    for e in [a,b]:
        for j in range(12):
            def v(t):return (e+(ux-e)*t,az+(ht-az)*t+.009,front+(dx-front)*t)
            noue.tube(v(j/12),v((j+1)/12+.001),.068,'solin',10)
            noue.tube(v(j/12),v(j/12+.004),.076,'zinc',10)
        for j in range(14):
            u=ux+(e-ux)*j/14;U=ux+(e-ux)*(j+1)/14
            z=ht+(az-ht)*j/14+surlongueur(u,fin);Z=ht+(az-ht)*(j+1)/14+surlongueur(U,fin)
            # Recouvrement amont au raccord V46, plus bas sur le dernier rang.
            s,f=sorted(((u,z),(U,Z)))
            q=[(s[0],s[1]-.423),(f[0],f[1]-.423),(f[0],f[1]+.032),(s[0],s[1]+.032)]
            noue.panneau(q,fin-.103,fin+.083,'solin',.006,.002)
    for d,D in coupe(fin,dx,.591):
        noue.tube((ux,ht-.024+surlongueur(ux,d),d-.003),(ux,ht-.024+surlongueur(ux,D),D+.003),.095,'solin',16)
        noue.tube((ux,ht-.024+surlongueur(ux,d),d-.008),(ux,ht-.024+surlongueur(ux,d),d+.024),.107,'zinc',16)
    for x,X in [(a-.454,a+.126),(b-.126,b+.456)]:
        volige.bloc(x,X,75.778,75.913,fin,-.186,'solin')
        for d,D in coupe(fin,front,.725):
            noue.bloc(x,X,75.87,75.938,d,d+.018,'zinc',.004)
        # Coyau sous le bord de rive.
        q=[(x,75.89),(X,75.89),(X,76.032 if x<0 else 75.973),(x,75.973 if x<0 else 76.032)]
        volige.panneau(q,fin,front,'schiste3')
    volige.bloc(a,b,75.71,75.897,fin,-.076,'solin')
    volige.bloc(a,b,75.889,76.017,front-.102,front+.047,'schiste2',.009)
def faitage(f,cap):
    profil(cap,ux,dx,[(81.819,.254),(82.104,.136),(82.31,.089),(82.644,.087),(82.726,.156),(82.77,.189),(82.856,.204),(82.911,.164),(82.977,.045)],'zinc',16)
    profil(cap,ux,dx,[(82.823,.21),(82.859,.237),(82.904,.235),(82.937,.181)],'solin',16)
    profil(f,ux,dx,[(82.917,.039),(83.364,.029),(83.447,.065),(83.491,.055),(83.571,.024),(84.224,.015),(84.313,.041),(84.426,.004)],'laiton',12)
    f.panneau([(ux,83.47),(ux+.169,83.889),(ux+.064,84.003),(ux,84.16),(ux-.113,83.95),(ux-.101,83.84)],dx-.021,dx+.02,'zinc',.014)
    f.tube((ux-.222,83.971,dx),(ux+.231,83.971,dx),.018,'laiton')
    for j in range(8):
        a=j*pi/4
        cap.tube((ux+.113*cos(a),82.719,dx+.113*sin(a)),(ux+.201*cos(a),82.825,dx+.201*sin(a)),.018,'zinc')
def pannes(lot,r,c):
    for u,U in ((-5.851,-5.518),(4.684,4.972)):
        for d,D in coupe(fin,-.214,.522):
            lot.bloc(u,U,75.721,76.473,d,D,'mortier')
            for z,Z in ((75.884,76.173),(76.173,76.475),(76.475,76.65)):
                e=.021 if z>76.45 else .005
                r.bloc(u-e,U+e,z+.002,Z,d+.005,D-.004,rive() if e>.01 else ton(),.011,.006)
    for x,X in [(-5.865,-5.198),(4.344,4.981)]:
        for z,Z in assises(68.332,75.977,.256):
            back=-2.267 if x<0 else -2.593
            for d,D in coupe(back,.02,.471):
                lot.bloc(x-.018,X,z+.002,Z-.002,d+.002,D-.002,ton(),.009,.011)
        lot.bloc(x+.092,X-.092,68.409,76.099,back,-.04,'mortier')
    # Petite souche latérale contre le rampant sud.
    for z,Z in assises(76.02,77.2,.203):
        c.bloc(-5.229,-4.455,z+.002,Z-.002,-3.436,-2.634,ton(),.011,.008)
    c.bloc(-5.287,-4.39,77.18,77.352,-3.492,-2.566,rive(),.026,.016)
    c.bloc(-5.17,-4.542,77.345,77.361,-3.368,-2.688,'bas',.005)

