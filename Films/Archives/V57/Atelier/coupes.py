"""Coupes horizontales de contrôle. Tracés d'après les intersections avec les triangles évalués."""
from lieux import *
from PIL import Image,ImageDraw
import sys
def coupe(z,zone='r',avant=True):
 x0,y0,S,W,H=(6,16,35,1085,1120) if zone=='r'else(37,34,59,1000,1390)
 im=Image.new('RGB',(W,H),'#fffcf4')
 d=ImageDraw.Draw(im)
 def p(x,y):return (round(S*(x-x0)),round(S*(y0-y)))
 for x in range(x0,1+x0+int(W/S)):
    a,b=p(x,y0)
    d.line((a,0,a,H),fill='#ebe7db')
    d.text((a+1,4),str(x),'#494132')
 for y in range(y0, y0-int(H/S)-1,-1):
    a,b=p(x0,y)
    d.line((0,b,W,b),fill='#ebe7db')
    d.text((a+1,b),str(y),'#494132')
 def trig(j):
    if j in [4,5,6,7]:return '#dc574d'
    if j in range(1498,1507):return '#007963'
    if j in [3638,3637]:return '#407bcd'
    if j<20 or j in range(1490,1497):return '#a2988a'
    return '#242a37'
 for j,(n,nt,e,*_) in model.items():
    if zone not in e or (not avant and int(j)in(4,5,6,7)):continue
    v,t,m=get(j,local)
    side=v[:,2]>z;t=t[side[t].any(1)&~side[t].all(1)]
    if not len(t):continue
    a=v[t];b=a[:,[1,2,0]]
    k=(a[:,:,2]>z)!=(b[:,:,2]>z)
    a,b=a[k],b[k]
    pts=(a+(b-a)*((z-a[:,2])/(b[:,2]-a[:,2]))[:,None])[:,:2].reshape(-1,2,2)
    for u,v in pts:d.line([p(*u),p(*v)],trig(int(j)),2)
 im.save('coupe-'+str(z)+'.png')
if __name__=='__main__':
 for v in sys.argv[1:]:coupe(float(v))

