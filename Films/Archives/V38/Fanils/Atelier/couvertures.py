"""Couvertures à rangs décalés, croupe du pavillon et raccord à la courtine."""
from ouvrage import *
def tuiles(C,P,poly,pas=.183,L=.315):
    # Découpe chaque ardoise aux arêtiers. Repère u horizontal et v vers le faîte.
    def clip(q,j,h,w):
        t=[]
        for a,b in zip(q[-1:]+q[:-1],q):
            A=w*(a[j]-h)>=0;B=w*(b[j]-h)>=0
            if A!=B:
                f=(h-a[j])/(b[j]-a[j])
                t.append((a[0]+f*(b[0]-a[0]),a[1]+f*(b[1]-a[1])))
            if B:t.append(b)
        return t
    C.plan(P,poly,'schiste',.008,.47)
    V=max(y for x,y in poly);N=round(V/pas)
    x0=min(x for x,y in poly);X=max(x for x,y in poly)
    for k in range(N):
        h=V*k/N
        q=clip(clip(poly,1,h,1),1,V*(k+1)/N+.012,-1)
        u=x0-(.5 if k%2 else 0)*L
        while u<X:
            l=C.r.uniform(.91,1.078)*L
            t=clip(clip(q,0,u+.0017,1),0,u+l-.0017,-1)
            if len(t)>2:
                a0=sum(a[0]*b[1]-b[0]*a[1]for a,b in zip(t,t[1:]+t[:1]))
                if abs(a0)>.00015:
                    C.prisme(P,t if a0>0 else t[::-1],'schiste',-C.r.uniform(.008,.021),.012,C.r.uniform(.54,1.28))
                    C.recensement['ardoises']+=1
            u+=l
def toit(C):
    C.groupe('Ardoises de la croupe')
    # Rapport de pente d’après les plans ajustés sur les retours laser.
    x,X=-11.46,6.14
    def aile(u,v,d):return u,2.88+v,17.865+.806*v-d
    tuiles(C,aile,[(x,0),(X,0),(X,3.86),(x,3.86)],.174,.312)
    C.tube(aile(x,3.828,-.03),aile(X,3.828,-.03),.095,'ardoisier')
    # Pièce de raccord au retour haut et souche sur l’axe du comble.
    C.face([(4.30,6.66,20.84),(6.06,6.66,20.84),(6.055,10.82,17.63),(4.3,10.62,17.73)],'schiste')
    for j in range(3):
        C.tube((5.855+j*.035,2.9,17.962),(5.855+j*.035,6.77,21.036),.044,'ardoisier')
    a,b,f=5.756,19.776,12.73
    Y=6.376;V=Y-2.882;Z=21.245
    def pan(u,v,d):return u,2.882+v,Z+(27.108-Z)*v/V-d
    tuiles(C,pan,[(a,0),(b,0),(f,V)],.111,.283)
    for s in [-1,1]:
        U=b if s==1 else a
        dist=abs(U-f)
        def cote(u,v,d):
            p=u*s
            i=U+(p-2.882)*(.025 if s==1 else .004)
            return i+(f-i)*v/dist,p,Z+(27.108-Z)*v/dist-d
        p=[(s*2.882,0),(s*10.18,0),(s*10.18,dist),(s*Y,dist)]
        tuiles(C,cote,p if s==1 else p[::-1],.154,.301)
        C.tube(pan(U,0,-.045),pan(f,V,-.05),.065,'ardoisier')
    C.face([(5.77,10.03,20.9),(19.98,10.03,20.9),(12.73,10.03,27.12)],"schiste")
    C.tube((f,Y,27.09),(f,10.19,27.09),.098,'ardoisier')
    # Contre-solins à la jonction des deux faîtages anciens et du nouveau.
    C.face([(5.8,10.12,21.22),(12.74,10.12,27.166),(12.72,10.55,27.17),(5.84,10.53,21.13)],'ardoisier')
    C.face([(12.71,10.12,27.17),(19.97,10.12,21.196),(19.92,10.53,21.112),(12.72,10.56,27.166)],'ardoisier')
    C.groupe('Souches et solins')
    def cheminee(x,y,h,w,l):
        def P(u,z,d):return x+u,y+d,z
        C.bloc(P,-w,w,h-5.875,h,'mur',-l,l)
        C.bloc(P,-w-.044,w+.044,h-.2,h-.135,'froid',-l-.044,l+.044,.84,.012)
        C.bloc(P,-w-.07,w+.07,h,h+.124,'pierre',-l-.07,l+.07,.96,.018)
        for j in [-1,1]:
            C.tube((x+j*w*.48,y,h+.108),(x+j*w*.48,y,h+.289),.128,'gres',10)
            C.tube((x+j*w*.48,y,h+.285),(x+j*w*.48,y,h+.293),.109,'ombre',10)
    cheminee(12.51,6.79,27.94,.662,.37)
    cheminee(6.64,5.42,26.02,.50,.40)
    cheminee(-10.69,6.85,21.626,.453,.335)
    cheminee(1.56,6.98,21.541,.4,.35)
def ouest(C):
    C.groupe('Retour ouest vers la tour Gabriel')
    def rive(u,z,d):return -14.016+.002*(z-8)+u*.716+d*.703,3.18-u*.698+d*.716,z
    C.plaque(rive,-7.67,.055,3.75,14.59,'ocre')
    C.bande(rive,-7.69,.051,14.55,.2,-.079,'froid')
    C.plaque(mer,-14.056,-11.275,10.59,14.651,'ocre')
    C.bande(mer,-14.06,-11.306,14.535,.155,-.094,'pierre')
    C.face([(-14.02,3.155,14.595),(-11.206,3.153,14.595),(-11.21,8.34,14.595),(-19.52,8.34,14.595)],'pave')
    def pignon(u,z,d):return -11.31+d,-u,z
    C.plan(pignon,[(-10.72,14.47),(-3.12,14.47),(-3.12,18.014),(-6.73,20.91),(-10.72,17.72)],'ocre')
    C.chaine(pignon,-3.09,-1,14.58,18.11)
    # Guette au raccord de l’enceinte.
    x,y=-14.06,4.87
    C.tube((x,y,12.81),(x,y,15.92),.653,'mur',16)
    C.tube((x,y,15.79),(x,y,15.94),.71,'pierre',16)
    for j in range(16):
        a=j*pi/8;b=a+pi/8
        C.face([(x+.771*cos(a),y+.771*sin(a),15.93),(x+.771*cos(b),y+.771*sin(b),15.93),(x,y,16.701)],'schiste',C.r.uniform(.7,1.07))
    C.tube((x,y,16.63),(x,y,16.97),.03,'fer',8)

