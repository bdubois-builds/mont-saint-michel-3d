"""Surimpression de promenade. Blender 4.5 LTS, région WINDOW, POST_PIXEL."""
from math import pi,cos,sin,hypot
import os
import numpy as np
import reseau as net

TOUCHES='1234567890BGPLFTVUYCOXN_IE_'
INK=(.049,.078,.089,.957)
SLATE=(.095,.139,.151,1.)
FIELD=(.255,.342,.353,1.)
TEXT=(.954,.938,.886,1.)
SOFT=(.703,.772,.759,1.)
GOLD=(.98,.773,.447,1.)
LINE=(.277,.337,.341,1.)
ME=(.371,.947,.862,1.)
def rect(a,b,c,d):return [(a,b),(c,b),(c,d),(a,d)]
def raster(mask,x,y,step,fn):
 # Fusionner les lignes contiguës de même largeur.
 last={}
 for i,row in enumerate(list(mask)+[np.zeros(len(mask[0]),dtype=bool)]):
  events=np.flatnonzero(np.diff(np.r_[False,row,False]))
  spans=set(zip(events[::2],events[1::2]))
  for a,b in last.keys()-spans:
   j=last.pop((a,b))
   yield [fn(u,v)[:2] for u,v in rect(x+(a-.5)*step,y+(j-.5)*step,x+(b-.5)*step,y+(i-.5)*step)]
  for key in spans:last.setdefault(key,i)
def fond():
 b=net.b;g=net.g;q=net.q;r=net.grille
 ville=[rect(*t)for t in b.plan()]
 haut=list(raster(r.z!=32767,r.left,r.bottom,r.pitch,net.nef))
 haut+=list(raster(net.a!=32767,-72.,-13.2,.08,net.nef))
 cour=np.array([[(-9.88,-7.70),(11.23,-6.),(11.23,7.61),(-9.84,7.628)]])
 outer=cour[0]+np.array([(-2.24,-2.46),(2.24,-2.06),(2.24,2.24),(-2.24,2.24)])
 for ring in ([[outer[j-1],outer[j],cour[0,j],cour[0,j-1]]for j in range(4)]+[
   rect(13.,3.,18.,4.),rect(17.36,.12,49.,6.87),rect(18.31,-4.65,19.91,.12)]):
  haut.append([net.abbaye(*v)[:2]for v in ring])
 jardin=[[net.abbaye(*t)[:2]for t in cour[0]*.93]]
 for ring in (rect(net.N-.63,9.,net.N+.63,21.),rect(-38,net.W-.69,-34,net.W+.69)):
  haut.append([net.nef(*v)[:2]for v in ring])
 montee=[[g.world(p,0)[:2] for p in [a[0],a[1],b[1],b[0]]]for a,b,_,_,_,_ in g.PATCH]
 bas=list(raster((q.heights!=32767).any(axis=0),q.x0,q.y0,q.d,q.h))
 t=np.asarray(net.trajets()[0]);k=len(b.CHEMIN)
 trac=[np.vstack((t[:k:5],t[k-1])),t[k-1:len(t)-len(q.CHEMIN)+2],t[-len(q.CHEMIN):]]
 return [np.asarray(v,'f4')for v in (ville,montee,haut,bas,jardin)],trac

def police():
 import blf
 for path in ('/System/Library/Fonts/Supplemental/Georgia.ttf','/usr/share/fonts/truetype/liberation2/LiberationSerif-Regular.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf','C:/Windows/Fonts/georgia.ttf'):
  if os.path.exists(path):
   n=blf.load(path)
   if n>=0:return n
 return 0

def dessiner(op):
 import blf,gpu
 from gpu_extras.batch import batch_for_shader
 w,h=op.region.width,op.region.height
 if w<180 or h<145:return
 # Les barres hautes de Blender peuvent couvrir la région de dessin.
 top=max([op.region.y+h-v.y for v in op.area.regions if v.type in ('HEADER','TOOL_HEADER') and v.height>2 and v.y>=op.region.y+h*.52]+[0])
 h-=min(h*.20,max(0,top))
 cache=op.cache
 if 'msm_hud' not in cache:
  cache['msm_hud']=(gpu.shader.from_builtin('UNIFORM_COLOR'),police(),*fond())
 sh,font,tiles,tracks=cache['msm_hud']
 k=min(w/980,h/630, max(1.,min(w/1320.,h/810.)))
 W,H=w/k,h/k
 def draw(points,color):
  v=np.asarray(points,dtype='f4').reshape((-1,2))
  if not len(v):return
  p=np.zeros((len(v),3),'f4');p[:,:2]=v*k
  batch=batch_for_shader(sh,'TRIS',{'pos':p})
  sh.bind();sh.uniform_float('color',color);batch.draw(sh)
 def box(x,y,ww,hh,c):
  draw([(x,y),(x+ww,y),(x,y+hh),(x,y+hh),(x+ww,y),(x+ww,y+hh)],c)
 def dot(x,y,r,c):
  vs=[]
  for j in range(20):
   vs+=[(x,y)]+[(x+r*cos(i*pi/10),y+r*sin(i*pi/10))for i in(j,j+1)]
  draw(vs,c)
 def txt(x,y,s,n=15,c=TEXT,ser=False,anchor=0,limit=0):
  i=font if ser else 0
  size=max(8,round(n*k));blf.size(i,size)
  while limit and blf.dimensions(i,s)[0]>limit*k and size>8:
   size-=1;blf.size(i,size)
  ww=blf.dimensions(i,s)[0]
  blf.position(i,round(x*k-ww*anchor),round(y*k),0.)
  blf.color(i,*c);blf.draw(i,s)
 def line(points,width,color,clip):
  q=np.asarray(points,'f4');a=q[:-1];b=q[1:]
  ok=(np.maximum(a,b)>=clip[0]).all(axis=1)&(np.minimum(a,b)<=clip[1]).all(axis=1)
  a=a[ok];b=b[ok];u=b-a
  if not len(a):return
  # Couper les segments à la limite du cadre sans déplacer le tracé.
  ta=(clip[0]-a)/np.where(u==0,.00001,u)
  tb=(clip[1]-a)/np.where(u==0,.00001,u)
  t0=np.minimum(ta,tb).max(axis=1).clip(0,1)
  t1=np.maximum(ta,tb).min(axis=1).clip(0,1)
  b=a+u*t1[:,None];a=a+u*np.minimum(t0,t1)[:,None]
  v=u[:,[1,0]]*(1,-1)
  v*=width*.5/np.maximum(.001,np.linalg.norm(u,axis=1,keepdims=True))
  t=np.stack((a-v,a+v,b+v,a-v,b+v,b-v),axis=1)
  draw(np.clip(t,*clip),color)
 layer=0 if op.z<53.35 or (op.z<65.5 and net.b.sol(op.x,op.y,op.z)) else (2 if op.nom in ('Salle des Hôtes','Passage des cryptes','Escalier des Hôtes','Crypte des Gros Piliers') else 1)
 where=('LE BOURG','L’ABBAYE','LES SALLES BASSES')[layer]
 mode='Parcours aller' if op.guide>0 else 'Parcours retour' if op.guide<0 else 'Marche libre'
 if op.vitesse:mode+='   ·   Course'
 def plan(x,y,ww,hh,big):
  box(x,y,ww,hh,INK)
  label='PLAN   /   '+where
  txt(x+17,y+hh-24,label,12,GOLD)
  txt(x+ww-15,y+hh-24,'↑ N',13,SOFT,anchor=1)
  box(x+15,y+hh-36,ww-30,1,LINE)
  l,r=x+9,x+ww-9;b,t=y+39,y+hh-42
  clip=((l,b),(r,t))
  if big:
   ext= ((-132,-367,148,95) if op.y< -160 else(-132,-136,148,95),(-70,-38,61,48),(-6,-14,42,41))[layer]
   u,v,s,e=ext
   f=min((r-l-42)/(s-u),(t-b-30)/(e-v))
   cx=(s+u)/2;cy=(e+v)/2
  else:cx=op.x;cy=op.y;f=(r-l)/(53.,35.,26.)[layer]
  shift=np.array([(r+l)/2-cx*f,(t+b)/2-cy*f])
  def proj(a):return np.asarray(a)*f+shift
  def plot(id,color):
   q=proj(tiles[id])
   good=(q.max(axis=1)>clip[0]).all(axis=1)&(q.min(axis=1)<clip[1]).all(axis=1)
   q=np.clip(q[good],*clip)
   draw(q[:,[0,1,2,2,3,0]],color)
  if layer==2:plot(3,FIELD)
  else:
   plot(0,FIELD if layer==0 else SLATE)
   plot(2,SLATE if layer==0 else FIELD)
   plot(1,SLATE if layer==0 else FIELD)
   plot(4,(.177,.267,.210,1.))
  for i,tr in enumerate(tracks):
   if i!=layer and (layer==2 or i==2):continue
   pp=proj(tr[:,:2]);line(pp,2.1 if big else 1.8,GOLD if i==layer else (.536,.41,.278,1.),clip)
  px,py=proj((op.x,op.y))
  if big:
   choices=([0,1,2,3,4,5,7,8,10],[6,9,17,19,21,26],[24,25])[layer]
   # Laisser les étiquettes dégager les passages qu'elles désignent.
   pp=proj(tracks[layer][:,:2])
   if layer>0:pp=np.concatenate([np.linspace(a,b,max(1,round(hypot(*(a-b))/5)))for a,b in zip(pp,pp[1:])])
   taken=[];items=[op.lieux[j] for j in choices]
   if layer==1:
    g=net.g
    items += [dict(name='Salle des maquettes',xyz=g.world((-6.,-12.),80.08)),dict(name='Grand Degré',xyz=g.world((36.,-22.),70.10))]
   for item in items:
    a,c=proj(item['xyz'][:2])
    if c<b+9 or c>t-9 or a<l+8 or a>r-8:continue
    dot(a,c,3.,TEXT)
    label=item['name'];blf.size(0,max(8,round(14*k)))
    sw=blf.dimensions(0,label)[0]/k+14
    best=None;min_cost=1.e8
    offsets=[(8,5),(-8-sw,5),(8,-29),(-8-sw,-29),(-sw/2,16),(-sw/2,-40)]
    offsets+= [(dx,dy) for dx in (16.,-16.-sw,-sw*.5) for dy in (-51.,26.,-64.,41.)]
    for dx,dy in offsets:
     L,U=a+dx,c+dy
     if L<l or L+sw>r or U<b or U+24>t:continue
     if L-15<px<L+sw+15 and U-16<py<U+39:continue
     if any(L-3<rr and L+sw+3>ll and U-3<tt and U+27>bb for ll,bb,rr,tt in taken):continue
     cost=int(np.count_nonzero((pp[:,0]>L-2)&(pp[:,0]<L+sw+2)&(pp[:,1]>U-3)&(pp[:,1]<U+26)))
     if cost<min_cost:best=(L,U);min_cost=cost
     if cost==0:break
    if best:
     L,U=best
     ex=max(L,min(L+sw,a));ey=max(U,min(U+24,c))
     if hypot(ex-a,ey-c)>13:line([[a,c],[ex,ey]],1.,SOFT,clip)
     box(L,U,sw,24,INK);txt(L+7,U+7,label,14,TEXT)
     taken.append((L,U,L+sw,U+24))
  axis=np.array([sin(op.yaw),cos(op.yaw)])
  side=axis[[1,0]]*[1,-1];p=np.array((px,py))
  for sz,col in ((1.33,INK),(1.,ME)):
   draw([p+axis*14*sz,p+(side*7-axis*7)*sz,p-(side*7+axis*7)*sz],col)
  box(x+15,y+35,ww-30,1,LINE)
  box(x+16,y+17,15,2,GOLD)
  txt(x+40,y+13,'Parcours',13,SOFT)
  if big:
   dot(x+144,y+18,4,ME);txt(x+158,y+13,'Votre position',13,SOFT)
   txt(x+ww/2,y+13,op.nom,14,TEXT,anchor=.5,limit=ww*.34)
  v=next((n for n in (100,50,20,10,5,2,1) if f*n<64),1)
  end=x+ww-17
  txt(end-7-f*v,y+13,str(v)+' m',12,SOFT,anchor=1)
  box(end-v*f,y+18,v*f,1.5,SOFT)
 def menu():
  w=924;h=580;x=(W-w)/2;y=(H-h)/2
  box(0,0,W,H,(.02,.029,.034,.48));box(x,y,w,h,INK)
  txt(x+29,y+h-29,'MONT-SAINT-MICHEL    /    VISITE À PIED',13,GOLD)
  txt(x+28,y+h-67,'Choisir un point de vue',30,TEXT,True)
  txt(x+w-32,y+h-61,'Flèches   Choisir     ·     Entrée   Rejoindre     ·     Tab   Fermer',15,SOFT,anchor=1)
  box(x+29,y+h-82,w-58,1,LINE)
  for i,point in enumerate(op.lieux):
   L=x+25+(i%3)*293;U=y+h-130-(i//3)*41
   here=op.selection==i
   if here:
    box(L,U,281,36,(.183,.216,.212,1.));box(L,U,3,36,GOLD)
   key=TOUCHES[i];box(L+9,U+6,25,24,GOLD if here else SLATE)
   txt(L+22,U+11,'·'if key=='_' else key,14,INK if here else GOLD,anchor=.5)
   txt(L+45,U+11,point['name'],16,TEXT,limit=226)
  box(x+29,y+109,w-58,1,LINE)
  hints=[('ZQSD / WASD / flèches','Marcher'),('J / K','Parcours aller / retour'),('M','Plan'),
         ('Souris','Regarder'),('Espace','Reprendre la main'),('H','Interface'),
         ('Maj','Courir'),('R','Cycles à l’arrêt'),('Échap','Quitter la visite')]
  for j,(key,action) in enumerate(hints):
   col=j%3;L=x+(33,377,680)[col];U=y+80-(j//3)*28
   txt(L,U,key,15,GOLD);txt(L+(175,83,69)[col],U,action,15,SOFT)
 old=gpu.state.blend_get()
 try:
  gpu.state.blend_set('ALPHA')
  if op.menu:menu();return
  if op.plein:plan(22,72,W-44,H-100,True)
  else:
   plan(W-303,73,278,251,False)
   box(24,H-127,334,101,INK);box(24,H-127,2,101,GOLD)
   txt(42,H-51,'MONT-SAINT-MICHEL',13,GOLD)
   txt(340,H-51,('%.1f m'%op.z).replace('.',','),14,SOFT,anchor=1)
   txt(40,H-82,op.nom,23,TEXT,True,limit=302)
   txt(41,H-110,mode+('   ·   Cycles'if op.cycles else ''),14,SOFT)
  msg=getattr(op,'message','')
  if op.guide and not op.plein:msg=msg or 'Espace    Reprendre la main       Maj    Accélérer       M    Plan       Tab    Lieux et commandes       H    Masquer'
  msg=msg or ('M    Fermer le plan        Tab    Lieux et commandes        J / K    Suivre le parcours        Espace    Marche libre' if op.plein else 'ZQSD    Marcher       Tab    Lieux et commandes       M    Plan       J / K    Parcours       R    Cycles       H    Masquer')
  box(W*.5-449,19,898,37,INK)
  txt(W*.5,31,msg,15,GOLD if getattr(op,'message','') else TEXT,anchor=.5,limit=871)
 finally:gpu.state.blend_set(old)
