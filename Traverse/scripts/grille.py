"""Promenade sur la carte mesurée du sol et des obstacles de l'abbatiale."""
from math import sin,cos,radians,hypot
from pathlib import Path
import numpy as np
from repere import position,eglise,ANG,OZ,CT,ST

POINTS={
    19:(-3.32,0,0.,21.,'Chœur gothique'),
    20:(-3.45,-10.85,-137.2,17.,'Orgue du transept'),
    21:(-31.16,0.,0.,9.,'Nef romane')
}
base=Path(__file__).resolve().parent
if not (base/'eglise.npz').is_file():base=base.parent
with np.load(base/'eglise.npz') as vals:
    z=vals['hauteur']
    pitch,left,bottom=map(float,(vals['pas'],vals['x'],vals['y']))
    digest=str(vals['source'])

def hauteur(x,y):
    ix=round((x-left)/pitch)
    iy=round((y-bottom)/pitch)
    if ix<0 or iy<0 or ix>=z.shape[1] or iy>=z.shape[0]:return
    h=int(z[iy,ix])
    if h!=32767:return h*.001

def lieux(data):
    for i,(x,y,az,el,name) in POINTS.items():
        assert len(data['depart'])==i,'Liste des lieux incompatible'
        h=hauteur(x,y)
        if h is None:raise ValueError('Accès bloqué à '+name)
        az=radians(az)+ANG;el=radians(el)
        d=(cos(el)*cos(az),cos(el)*sin(az),sin(el))
        data['depart'].append(dict(name=name,xyz=position(x,y,h),direction=d,lens=22.))
    return data

def nom(m):
    x,y=eglise(m.x,m.y)
    if x< -12.88:
        return "Nef romane" if abs(y)<5. else ("Bas-côté nord" if y>0 else "Bas-côté sud")
    if x< -11.64:return "Marches du transept"
    if x<-.13:
        if y>8.3:return 'Transept nord'
        if y< -9.2:return 'Transept sud · Orgue'
        return 'Croisée du transept'
    if abs(y)<5. and (x<9. or hypot(x-8.72,y)<5.12):return "Chœur gothique"
    if x>17.37 and abs(y)<2.84:return 'Chapelle axiale'
    if abs(y)>9.22 or (x>11. and hypot(x-8.52,y)>9.12):return 'Chapelles du chevet'
    return 'Déambulatoire'

def avancer(m,dx,dy):
    x,y=eglise(m.x,m.y)
    h=dx*CT+dy*ST;k=dy*CT-dx*ST
    # Glisser sur l'un des axes quand le déplacement en diagonale est bloqué.
    for u,v in ((x+h,y+k),(x+h,y),(x,y+k)):
        floor=hauteur(u,v)
        if floor is not None and abs(OZ+floor-m.z)<.1981:
            m.x,m.y,m.z=position(u,v,floor)
            m.travel+=hypot(u-x,v-y)
            break

def rectangles():
    # Regrouper les cellules de la carte avant le dessin, une seule fois.
    typ=np.zeros(z.shape,dtype=np.uint8)
    typ[z<32767]=1
    typ[(z>=60)&(z<518)]=2
    typ[(z>595)&(z<32767)]=2
    previous={}
    for iy,row in enumerate(typ):
        jumps=np.flatnonzero(np.r_[True,row[1:]!=row[:-1],True])
        parts={(int(a),int(b),int(row[a]))for a,b in zip(jumps,jumps[1:]) if row[a]}
        for k,start in list(previous.items()):
            if k not in parts:
                yield k[2],left+(k[0]-.5)*pitch,bottom+(start-.5)*pitch,left+(k[1]-.5)*pitch,bottom+(iy-.5)*pitch
                del previous[k]
        for k in parts:previous.setdefault(k,iy)

blocks=list(rectangles())
def carte(op,full,shader,W,H,scale,rect,tri,label,BG,SAND,CURSOR):
    from gpu_extras.batch import batch_for_shader
    m=op.walk
    width=min(W-38,1.41*(H-186),720) if full else min(W-38,233)
    unit=width/68.
    height=40*unit+36
    x=(W-width)/2 if full else W-width-17
    y=(H+90-height)/2 if full else H-height-18
    rect(x,y,width,height,BG)
    def point(i,j):return (x+(i+38.5)*unit,y+8+(j+20.25)*unit)
    key=('Église',width,x,y,scale)
    if key not in op.plans:
        sets=[[],[]]
        for tone,l,b,r,t in blocks:
            verts=[point(l,b),point(r,b),point(r,t),point(l,t)]
            sets[tone-1].extend(tuple(v*scale for v in verts[j])for j in [0,1,2,2,3,0])
        op.plans[key]=[batch_for_shader(shader,'TRIS',{'pos':v}) for v in sets]
    for color,batch in zip([(.395,.542,.551,1.),SAND],op.plans[key]):
        shader.bind();shader.uniform_float('color',color);batch.draw(shader)
    label(x+13,y+height-19,"Église abbatiale",12,SAND)
    label(x+width-12,y+height-19,"M   Plan",11,SAND,right=True)
    label(x+9,y+10,"X   Nef",11,SAND)
    label(x+width-12,y+10,"C   Chœur",11,SAND,right=True)
    if full:
        for i,t in enumerate('COX',19):
            px,py=point(*POINTS[i][:2])
            rect(px-9,py-9,18,18,BG)
            label(px,py-5,t,12,SAND,center=True)
    ox,oy=point(*eglise(m.x,m.y))
    a=sin(m.yaw+ANG);d=cos(m.yaw+ANG)
    for t,color in ((10,BG),(7.1,CURSOR)):
        tri([(ox+a*t,oy+d*t),(ox-(a+d)*.59*t,oy+(a-d)*.59*t),
            (ox+(d-a)*.59*t,oy-(d+a)*.59*t)],color)
