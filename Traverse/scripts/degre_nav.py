"""Sols du Grand Degré, en mètres. Les altitudes sont dans le repère du village."""
from math import hypot,cos,sin,atan2,pi
C,S=cos(atan2(.102,.994)+.162),sin(atan2(.102,.994)+.162)
X,Y=-28.026,-8.314
def local(x,y):
 return (x-X)*C+(y-Y)*S, -(x-X)*S+(y-Y)*C
def world(p,z):
 x,y=p; return X+x*C-y*S, Y+x*S+y*C,z
def lerp(a,b,t=.5):return tuple(x+(y-x)*t for x,y in zip(a,b))
def dist(a,b):return hypot(b[0]-a[0],b[1]-a[1])
def add(a,b,k=1):return a[0]+b[0]*k,a[1]+b[1]*k
def d2(a,b):
 x,y=b[0]-a[0],b[1]-a[1];d=hypot(x,y);return x/d,y/d
def side(a):return a[1],-a[0]
def turn(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])

P=local(48.06,19.36);D=d2(P,local(48.06+.086,19.36-.9963));R=side(D)
def entry(t,k=0):return add(add(P,D,t),R,k)
I=entry(9.90);V=(-.951057,.309017);W=(-.309017,-.951057)
def G(t,k):return add(add(I,V,t-1.50),W,k)
T=36.182427861-32.4375
U=.98602933-9.5
ZP=80.08
A='Châtelet';B='Salle des Gardes';H='Grand Degré';J='Terrasse du Saut-Gaultier'
def es(t,r):return entry(t,-r),entry(t,r)
def gs(t):return G(t,5.3),G(t,0)
def us(x,l,r):return (x,l),(x,r)
PATCH=[]
# Chaque coupe se lit de gauche à droite dans le sens de la montée.
def seq(label,path):
 for (a,z,_),(b,zz,n) in zip(path,path[1:]):
  PATCH.append((a,b,z,zz,n,label))
EPORT=(G(.42,0),G(2.58,0))
seq(A,[(es(-.08,.955),53.69,0),(es(.68,.955),53.69,0),(EPORT,59.135,33)])
seq(B,[(gs(0),59.135,0),(gs(3.66),59.135,0),(gs(4.98),59.94,5),
       (gs(7.34),59.94,0),(gs(8.48),60.60,4),(gs(9.64),60.60,0),(gs(11.6),61.73,7)])
GP=(G(11.6,4.94),G(11.6,1.08))
K0=((65.08,-5.85),(63.53,-2.38))
K1=((63.8,-8.24),(61.72,-6.19))
K2=((61.48,-10.96),(59.27,-8.97))
# Profil des volées établi à partir de la dalle LiDAR HD.
COUR=[
 (K2,65.01,0),
 (((56.02,-15.84),(54.36,-12.54)),65.32,0),
 (((53.82,-17.15),(51.85,-12.81)),66.58,8),
 (((51.04,-18.9),(49.22,-13.6)),66.72,0),
 (((45.37,-21.26),(43.01,-13.50)),69.58,18),
 (us(38.02,-23.56,-14.85),69.85,0),
 (us(36.55,-24.01,-20.50),69.97,0),
 (us(33.54,-24.16,-19.56),70.17,0),
 (us(31.49,-23.97,-19.42),70.34,0),
 (us(30.26,-23.96,-19.42),70.90,4),
 (us(26.43,-24.15,-19.42),71.06,0),
 (us(23.06,-24.48,-19.42),72.77,11),
 (us(21.64,-24.62,-18.90),72.84,0),
 (us(19.96,-24.43,-18.90),73.66,5),
 (us(19.02,-24.22,-18.90),73.72,0),
 (us(14.70,-23.42,-18.90),75.87,14),
 (us(14.44,-22.91,-14.51),75.94,0),
 (us(10.86,-22.35,-14.51),77.50,10),
 (us(10.33,-22.27,-14.51),77.56,0),
 (us(5.46,-21.53,-14.51),80.08,16)]
seq(B,[(GP,61.73,0),(K0,61.73,0),(K1,63.28,10),(K2,65.01,11)])
seq(H,COUR)
seq(J,[(us(5.46,-21.53,-9.10),ZP,0),(us(.53,-20.77,-9.10),ZP,0)])
seq(J,[(us(14.44,-14.51,-9.10),ZP,0),(us(5.46,-14.51,-9.10),ZP,0)])
seq(J,[(((T-1.24,-9.1),(T+1.24,-9.1)),ZP,0),(((T-1.24,U+.12),(T+1.24,U+.12)),ZP,0)])

walls=[]
def wall(a,b,m=.29):walls.append((a,b,m))
for a,b,z,zz,n,label in PATCH:
 if label in (A,H) or (label==B and (a==GP or a==K0 or a==K1)):
  for k in (0,1):wall(a[k],b[k],.32)
wall(G(0,0),G(.42,0))
wall(G(2.58,0),G(11.6,0))
wall(G(0,5.3),G(11.6,5.3))
wall(G(0,0),G(0,5.3),.65)
wall(G(11.6,0),G(11.6,1.08))
wall(G(11.6,4.94),G(11.6,5.3))
for t in (4.57,9.14):
 for h in (0,5.3):wall(G(t,h),G(t,h),.84)
wall((5.46,-21.53),(.53,-20.77))
wall((.53,-20.77),(.53,-13.03))
wall((.53,-10.91),(.53,-9.1))
wall((T,-10.63+.986),(T,U+.26),.375)
wall((5.46,-14.51),(14.44,-14.51),.64)
wall((14.44,-14.51),(14.44,-9.1))
for a,b in [(.53,T-1.18),(T+1.18,14.44)]:wall((a,-9.1),(b,-9.1),.35)
for x in (T-1.24,T+1.24):wall((x,-9.1),(x,U+.12),.34)
# Saillies, socles et contreforts.
for point,r in [((36.6,-20.43),1.37),((23.52,-19.42),1.52),((30.,-19.42),.91),
                ((37.11,-21.02),1.37),((54.93,-12.17),.95),((55.56,-16.12),.91),
                ((45.78,-13.54),.88),((32.34,-23.96),.83),((17.12,-18.90),.81)]:
 wall(point,point,r)
wall((6.74,-9.2),(6.74,-10.45),.82)
wall((12.68,-9.20),(12.68,-10.45),.82)
def tile(a,b,t):return lerp(a[0],b[0],t),lerp(a[1],b[1],t)
def faces():
 for a,b,z,zz,n,label in PATCH:
  if not n:yield a,b,z,zz,label,n
  else:
   for i in range(n):
    t=(i+1)/n;h=z+(zz-z)*t
    yield tile(a,b,i/n),tile(a,b,t),h,h,label,n
def key(x,y):return int(x//3),int(y//3)
def cover(table,item,points,margin=.001):
 l,r=[key(fn(p[0] for p in points)+s,fn(p[1] for p in points)+s)for fn,s in ((min,-margin),(max,margin))]
 for x in range(l[0],r[0]+1):
  for y in range(l[1],r[1]+1):table.setdefault((x,y),[]).append(item)

Q='Salle des maquettes'
DX=-13.953
seq(Q,[(us(.53,-13.73,-10.42),ZP,0),(us(-15.41,-13.73,-10.42),ZP,0)])
seq(Q,[(((DX-.57,-10.42),(DX+.57,-10.42)),ZP,0),(((DX-.57,-9.66),(DX+.57,-9.66)),ZP,0),
       (((DX-.57,-8.),(DX+.57,-8.)),80.051,0)])
wall((-15.41,-13.73),(.53,-13.73))
wall((-15.41,-13.73),(-15.41,-10.42))
wall((-15.41,-10.42),(DX-.57,-10.42))
wall((DX+.57,-10.42),(.53,-10.42))
for x in (DX-.57,DX+.57):wall((x,-10.42),(x,-9.8))
for x in (-3,-5.1,-7.2,-9.3):
 wall((x,-10.42),(x,-11.33),.86)


# Largeur libre aux ouvertures, au droit des moellons et sous les saillies.
pointes=[K2[0],COUR[1][0][0],COUR[3][0][0],COUR[5][0][0],COUR[7][0][0],COUR[12][0][0],COUR[15][0][0]]
for a,b in zip(pointes,pointes[1:]):wall(a,b,.45)
for a,b in [((53.45,-12.78),(55.53,-12.19)),((54.54,-16.51),(56.65,-15.91))]:
 wall(a,b,.64)
for k in (-1,1):
 wall((-.10,-11.97+k*1.04),(.53,-11.97+k*1.04),.41)
 wall((T+2.24*k,-9.85),(T+1.47*k,-9.48),.42)
wall((.53,-10.00),(1.64,-10.00),.47)
wall((52.55,-13.055),(51.20,-13.158),.41)
wall((67.64,-4.4),(67.37,-4.45),.53)
wall((.175,-13.72),(.175,-13.002),.38)
grid={};obs={}
for a,b,z,zz,label,n in faces():cover(grid,(a,b,z,zz,label),[*a,*b])
for a,b,r in walls:cover(obs,(a,b,r),[a,b],r+.01)
def block(p,a,b,r):
 x=b[0]-a[0];y=b[1]-a[1];t=min(1.,max(0.,((p[0]-a[0])*x+(p[1]-a[1])*y)/(x*x+y*y+1.e-12)))
 return hypot(p[0]-a[0]-t*x,p[1]-a[1]-t*y)<r
def inside(p,a,b):
 edges=(turn(a[0],a[1],p),turn(a[1],b[1],p),turn(b[1],b[0],p),turn(b[0],a[0],p))
 return min(edges)>-1.e-6 or max(edges)<1.e-6
def height(p,a,b,l,h):
 if h==l:return l
 v,w=abs(turn(*a,p))/dist(*a),abs(turn(*b,p))/dist(*b)
 return l+(h-l)*(v/(v+w))
def sol(x,y,z):
 p=local(x,y);k=key(*p)
 for a,b,l,h,label in grid.get(k,[]):
  if not l-.32<=z<=h+.32 or not inside(p,a,b):continue
  if any(block(p,*o) for o in obs.get(k,[])):return
  level=height(p,a,b,l,h)
  if abs(z-level)<.33:return level,label
CHEMIN=[world(p,z)for p,z in [
 (P,53.69),(entry(.68),53.69),(I,59.135),(G(1.6,2.91),59.135),(G(3.66,2.91),59.135),(G(4.98,2.91),59.94),
 (G(7.34,2.91),59.94),(G(8.48,2.91),60.60),(G(9.64,2.91),60.60),(lerp(*GP),61.73),(lerp(*K0),61.73),(lerp(*K1),63.28),
 *[(lerp(*a,t),z) for (a,z,n),t in zip(COUR,[.5,.5,.5,.5,.5,.15,.34,.52,.5,.5,.5,.5,.5,.5,.5,.5,.23,.44,.44,.5])],
 ((T,-17.86),80.08),((T+.63,-12.),80.08),((T+.63,U),80.08)]]
PARVIS=[CHEMIN[-2],world((.53,-11.97),80.08),world((-1.3,-12.48),80.08),
         world((-11.,-12.48),80.08),world((DX,-12.02),80.08),world((DX,-9.84),80.08),world((DX,-8.),80.051)]
def marches(route=CHEMIN,step=.03):
 import math
 for p,q in zip(route,route[1:]):
  n=math.ceil(dist(p,q)/step)
  for j in range(n):yield lerp(p,q,j/n)
 yield route[-1]
def test():
 failures=[]
 for route in (CHEMIN,CHEMIN[::-1],PARVIS,PARVIS[::-1]):
  z=route[0][2]
  for x,y,h in marches(route):
   s=sol(x,y,z)
   if not s:
    p=local(x,y)
    failures.append(([round(k,2)for k in p],z,[(a,b,r)for a,b,r in walls if block(p,a,b,r)]))
    z=h
   else:z=s[0]
 for i in range(0,len(failures),max(1,len(failures)//8)):print(failures[i])
 assert not failures,len(failures)
 print('Grand Degré. Aller-retour',round(sum(dist(a,b)for a,b in zip(CHEMIN,CHEMIN[1:]))*2,2),'m',sum(k[4]for k in PATCH),'marches.')

# Foyer, encadrements et colonnettes de la salle des gardes.
for a,b,r in [(G(.87,5.3),G(3.53,5.3),.90),(G(6.03,5.3),G(6.90,5.3),.47),
              (G(6.54,0),G(7.88,0),.48),(GP[0],GP[0],.55),(GP[1],GP[1],.55)]:
 wall(a,b,r);cover(obs,(a,b,r),[a,b],r+.01)

if __name__=='__main__':test()
