"""Banquettes arrière, couronnements, végétation de mur et de joint."""
from flore import *
from support import murs,ancrer,terre
import support as sol

def massifs(g,m,s0,s1,r0,r1):
    # Découpe continue entre la terre rapportée et le terrain triangulé du film.
    prev=None
    for s in np.linspace(s0,s1,1+math.ceil((s1-s0)/.085)):
        row=[]
        for t in np.linspace(0,1,33):
            r=r0+(r1-r0+.112*sin(2.51*s)+.091*cos(3.47*s))*t
            p=m.sol(s,r)
            assert p is not None
            h=.041+.018*sin(t*7.1+s*3.6)+.008*cos(s*9.3-r)
            if t in (0.,1.) or s in (s0,s1):h=-.042
            row.append(p+Z*h)
        if prev:
            for k in range(32):
                g.ajout([prev[k],row[k],row[k+1],prev[k+1]],[(0,1,2),(2,3,0)],'Terre' if k<22 else 'Mousse')
        prev=row
    inventaire['plates-bandes en retour']+=1

def tiges(g,p,h,n=9):
    for k in range(n):
        f=az(2.4*k+u(-.34,.34))
        d=h*u(.54,1.43)
        l=f.cross(Z)*min(.009,d*.058);m=p+d*(Z*.66+f*.179)
        e=p+d*(Z*u(.48,1.24)+f*u(.21,.96))
        g.ajout([p-l,p+l,m+l*.59,m-l*.59,e],[(0,1,2,3),(3,2,4)],pick(['Buis','Clair','Ronce','Reflet','Jeune','Paille']))

def cour():
    g=Lot('01 • Terre et talus des jardins latéraux')
    for i,b,e,r,t in [(0,-.57,14.17,3.21,6.57),(1,2.02,9.78,1.94,4.27),(1,13.44,19.86,2.58,3.77),(2,.9,11.39,2.25,3.36)]:
        massifs(g,murs[i],b,e,r,t)
    g.fin()
    for i,b,e,r,t in [(0,-.41,14.,3.34,6.31),(1,2.18,9.65,2.10,4.11),(1,13.57,19.7,2.72,3.55),(2,1.,11.12,2.35,3.21)]:
        g=Lot('02 • Lisière de la terrasse %d • %.0f m'%(i+1,b))
        m=murs[i]
        for j in range(round(87*(e-b))):
            d=u(b,e);a=u(r,t)
            p=m.sol(d,a)
            if j%35==2:
                fougere(g,ancrer(g,p,'terre','fougère',.018),u(.28,.73),7)
            elif j%61==5:
                erigeron(g,ancrer(g,p,'terre','vergerette',.014),u(.18,.43),12)
            else:
                tiges(g,ancrer(g,p,'terre','graminée',.015),u(.092,.281),5)
        g.fin()
    bleu=['Lilas','Lavande','Bleu','Lin'];blanc=['Nacre','Crème','Fleur']
    for i,points in enumerate([
        [(1.27,5.33,1.41),(2.97,5.61,1.23),(5.33,5.67,.89),(1.4,4,1.09),(3.9,4.18,1.17),(6.8,4.08,.92),(8.,3.65,1.18),(11.,4.23,.88),(13.34,4.,1.24)],
        [(2.48,2.93,1.29),(3.9,3.,1.14),(5.52,2.94,1.46),(6.6,3.06,.94),(8.48,2.87,1.28),(9.23,3.22,1.23),(15.63,3.,1.06),(16.5,3.1,.91)],
        [(1.43,2.78,1.28),(3.44,2.71,.99),(5.05,2.77,1.11),(7.14,2.74,1.38),(10.33,2.85,.87)]]):
        g=Lot('03 • Massifs en second rang %d'%(i+1))
        for j,(s,r,h)in enumerate(points):
            p=murs[i].sol(s,r)
            p=ancrer(g,p,'terre','massif',.023)
            if j%3==0:buis(g,p,h*1.07,.78,['Ombre','Buis','Ronce','Clair'],j==0)
            else:hortensia(g,p,h,blanc if j%3==1 else bleu)
        g.fin()
    # Laisser la partie centrale des parcelles libre et conserver les paliers.
    g=Lot('04 • Pied de la traverse en lacet')
    for j in range(720):
        a=u(0.,1.);p=V((86.88+3.6*a,33.65+.922*a+u(.105,1.11),0))
        p=terre(p.x,p.y)
        if p.z>27:continue
        p=ancrer(g,p,'terre','ourlet',.012)
        if j%48==0:fougere(g,p,u(.38,.73))
        else:tiges(g,p,u(.11,.32),7)
    for x,y,h in [(87.45,34.63,1.22),(89.62,35.08,1.57),(90.82,35.794,1.4),(86.76,36.8,1.09),(87.26,37.53,.814)]:
        p=ancrer(g,terre(x,y),'terre','arbuste',.025)
        buis(g,p,h,h*.6,['Ombre','Lierre','Reflet','Ronce'],x<88)
    g.fin()

def cascade(g,m,s,long):
    a=m.sol(s,.325)
    p=ancrer(g,a,'terre','liane',.018)
    for f in [.242,.175,.031,-.162,-.204]:
        q=m.point(s,f,.023)
        g.axe(p,q,.007,'Rameau',6)
        for k in range(3):
            b=p.lerp(q,.34*k)
            lobe(g,b,az(u(0,tau)),Z,u(.045,.096),pick(['Lierre','Ronce','Lierre frais']))
        p=q
    r=p
    for j in range(4):
        p=r
        dx=(j-1.56)*u(.115,.17)
        n=max(3,int(long*u(12,21)))
        for k in range(1,n+1):
            s1=s+dx*k/n+.016*sin(k*.87+j*.6)
            z=-k*.049
            h,f=m.face(s1,z,False)
            if h is None:h=m.point(s1,-.177,z)  # joint ouvert sous le chaperon
            q=h+f*(.017+.024*abs(sin(k*.64+j)))
            g.axe(p,q,.0037*(1-k/(2*n)),'Rameau',4)
            e=f.cross(Z)
            for t in [-1,1]:
                c=pick(['Lierre','Lierre','Lierre frais','Ronce','Buis' if k>n-4 else 'Lierre'])
                d=(e*t*u(.56,1.24)-Z*u(.34,1.34)+f*u(-.15,.47)).normalized()
                b=p.lerp(q,.5+.3*t);a=b+f*u(.013,.05)+e*t*.017
                g.axe(b,a,.0014,'Rameau',3)
                lobe(g,a,d,f,u(.046,.11)*(1-k/(3*n)),c,k%3==0)
            p=q
    inventaire['retombées de lierre']+=1

def ecaille(g,p,n,rayon,c):
    e=n.cross(Z).normalized();z=e.cross(n);k=10
    pts=[p+n*.0023]
    for i in range(k):
        a=i*tau/k;pts.append(p+n*.0011+(cos(a)*e+sin(a)*z*.78)*rayon*u(.55,1.15))
    g.ajout(pts,[(0,(i+1)%k+1,i+1)for i in range(k)],c)

def pierre(g,m):
    # Petits îlots de lichen posés sur la face exacte, limités à une même pierre.
    for j in range(int(m.L*8)):
        a=u(.2,m.L-.23)
        v=u(-.93,-.04)
        r=u(.007,.029)
        c=pick(['Lichen','Lichen','Lichen vert','Oxydes','Mousse sèche'])
        for k in range(5):
            b=a+u(-r,r)*2.13
            p,n=m.face(b,v+u(-r,r),False)
            if p is None:continue
            p,n0,idx,_=m.arbre.ray_cast(p+n*.07,-n,.17)
            if p is None or abs(n0.dot(n))<.86:continue
            if n0.dot(n)<0:n0=-n0
            ecaille(g,p,n0,r*u(.23,.99),c)
            inventaire['îlots de patine']+=1
    for s in np.arange(.58,m.L-.44,1.13):
        z=u(-.82,-.23);a=m.point(s,0,z)
        best=None
        # Privilégier le fond d’un joint à proximité du point choisi.
        for t in np.linspace(-.14,.14,33):
            p,n=m.face(s+t,z,False)
            if p is None:continue
            d=(p-m.point(s+t)).dot(n)
            if not best or d<best[0]:best=(d,p,n)
        if not best:continue
        d,p,n=best
        p=ancrer(g,p,'mur '+str(m.i),'joint',.017,n)
        if rng.random()<.31:fougere(g,p+n*.012,u(.092,.19),5)
        else:
            for i in range(19):
                f=az(2.4*i)
                e=Z*f.x+n.cross(Z)*f.y
                a=p+e*u(.004,.064)+n*u(.033,.071)
                g.axe(p,a,.00096,'Rameau',3)
                lobe(g,a,e*.31+Z*.91+n*.29,n,u(.012,.034),pick(['Buis','Clair','Sauge']))
def parements():
    for i,l in enumerate([[(1.38,.46),(4.63,.38),(6.68,.73),(9.1,.28),(12.27,.68),(13.82,.45),(14.31,.24)],
              [(.72,.45),(2.82,.34),(7.33,.512),(9.74,.81),(11.48,.38),(14.02,.65),(17.21,.77),(18.01,.48),(20.08,.33),(23.85,.38),(24.34,.65),(26.53,.52)],
              [(1.,.45),(3.24,.64),(6.73,.23),(8.92,.63),(11.89,.47)]]):
        m=murs[i]
        g=Lot('05 • Lierre et plantes des joints %d'%(i+1))
        for s,h in l:cascade(g,m,s,h)
        pierre(g,m);g.fin()
        g=Lot('06 • Jardinières de pierre %d'%(i+1))
        for s in np.arange(.54,m.L-.45,.51):
            if i==1 and (1.07<s<8.85 or 10.2<s<10.7 or 21.86<s<22.68):continue
            p=m.sol(s,u(.195,.34))
            if p.z<m.point(s).z-.4:continue
            if rng.random()<.55:
                fougere(g,ancrer(g,p,'terre','capillaire',.012),u(.221,.42),6)
            else:erigeron(g,ancrer(g,p,'terre','pâquerettes',.01),u(.254,.445),17)
        g.fin()
