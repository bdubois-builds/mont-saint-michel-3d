"""Axes approximés sur le plan de l’église de Corroyer (fig. 17)."""
import math
from math import cos,sin,pi
P=[(0,5),(3.75,5),(7.25,5),(9.99,5),(12.41,3.68),(13.79,1.364)]
U=[(0,9.17),(3.75,9.17),(7.25,9.17),(10.573,8.997),(14.94,6.866),(17.34,2.571)]
P=P+[(x,-y)for x,y in reversed(P)]
U=U+[(x,-y)for x,y in reversed(U)]
FLOOR=.53
CHOIR=.53

def extension(i):
    if i in [1,2,8,9]:
        y=12.45 if i<5 else -13.23
        return [(U[j][0],y)for j in (i,i+1)]
    if i not in [3,4,5,6,7]:
        return []
    a,b=U[i],U[i+1]
    w=math.dist(a,b)*.5
    u=(b[0]-a[0])/(2*w)
    v=(b[1]-a[1])/(2*w)
    d={3:2.96,4:3.72,5:6.26,6:3.72,7:2.02}[i]
    r={3:2.36,4:2.36,5:2.48,6:2.36,7:2.29}[i]
    count=1 if i==3 else 5
    res=[]
    for k in range(count+1):
        x=w-r*cos(k*pi/count)
        y=d+r*sin(k*pi/count)
        res.append((a[0]+u*x-v*y,a[1]+u*y+v*x))
    return res

# La chapelle latérale nord (1,2) et son pendant au sud (8,9) ont
# deux travées rectangulaires communicantes. Les autres sont séparées.
BAYS=[[U[i],*extension(i),U[i+1]]for i in range(len(U)-1)]
