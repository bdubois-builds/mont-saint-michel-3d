"""Chevet, couverture de la Descente et sol de l'abbatiale."""
from outils import *
def chevet():
 o=O[9];assert o.name=='Merveille'
 t=O[4899];face=t.data.polygons[44788]
 a,b,c,d=[t.matrix_world@t.data.vertices[k].co for k in face.vertices]
 u=(b-a).normalized();v=(d-a).normalized();l=(b-a).length;w=(d-a).length
 assert abs(a.z-82.364)<.002 and abs(u.dot(v))<.001 and l>14 and w>5
 # Découpe des seuls fragments du relevé, au-dessus de la dalle et sous la ligne des toits.
 # La première dalle adjacente occupe aussi les 2,2 premiers mètres du raccord ouest.
 co=xyz(o);q=co-np.array(a)
 x=q@np.array(u);y=q@np.array(v)
 band=(x>-2.26)&(x<l+.18)&(y>-.09)&(y<w+.09)
 z=co[:,2]
 sel=band&(z>a.z-.085)&(z<a.z+2.90)
 n=mask(o,sel,'Réserve de la couverture')
 # Feuilles de métal à joints debout. Larmier périphérique et relevé contre le mur.
 g=Lot('Chevet • relevés, larmiers et feuilles à tasseaux')
 zinc=[mat('Métal patiné %02d'%i, (.186*f,.197*f,.204*f),.56,.24,3.5,.0004,.38)for i,f in enumerate([.86,.93,.98,1.03])]
 joint=mat('Repli des feuilles',(.177,.18,.18),.54,.29,8,.0006,.48)
 def pt(x,y,h=0):return a+u*x+v*y+Z*(.016+.009*y+h)
 def lame(x1,x2,y1,y2,h0,h1,m):
  g.tube([[pt(x,y1,h0),pt(x,y2,h0),pt(x,y2,h1),pt(x,y1,h1)]for x in (x1,x2)],m)
 cnt=round(l/.61)
 rng=random.Random(5807)
 for j in range(cnt):
  x0=l*j/cnt;x1=l*(j+1)/cnt
  mid=.46*w+.43*(j%2)
  for p,r in ((.012,mid-.004),(mid+.004,w-.012)):
   lame(x0+.007,x1-.007,p,r,-.013,0,rng.choice(zinc))
  lame(x0+.007,x1-.007,mid-.013,mid+.015,-.016,.009,joint)
  lame(x0-.012,x0+.012,.005,w-.005,-.018,.036,joint)
 lame(l-.023,l+.009,-.01,w+.01,-.097,.027,joint)
 lame(-.015,l+.009,-.01,.01,-.07,.009,joint)
 lame(.004,l-.009,w-.033,w-.007,-.06,.119,joint)
 g.make(.0025)
 # La bande de chaux qui était exposée en bord de toiture reçoit une pierre d'assise.
 me=own(t);ng=0
 for p in me.polygons:
  if p.material_index!=4:continue
  r=t.matrix_world@p.center-a
  if -.1<r.dot(u)<l+.5 and -.45<r.dot(v)<w+.44 and -1.35<r.z<.012 and abs(p.normal.z)<.1:
   p.material_index=1;ng+=1
 note('A07',points_releve_masques=n,feuilles=cnt*2,rives=ng,emprise_m=[round(l,3),round(w,3)])
def nef():
 o=O[2338];me=own(o)
 assert len(me.vertices)==4600
 # Composantes de huit sommets, avec le premier pavé de fondation gardé en place.
 p=np.array([tuple(t.co)for t in me.vertices]);q=p.reshape(-1,8,3)
 assert np.ptp(q[1:,:,2],axis=1).max()<.22
 rng=np.random.default_rng(5801)
 centres=q.mean(1);wear=np.exp(-np.power(np.abs(centres[:,1])/1.17,3));wear[0]=0
 a=rng.uniform(.73,1.12,size=len(q));a[0]=1.
 delta=rng.uniform(-.0024,.0021,len(q));delta[0]=0.
 q[:,:,2]+=delta[:,None]
 # Creux à peine sensible au passage des pieds. Pas de décalage du lit des joints.
 q[:,:,2]-=(.0014*wear)[:,None]
 me.vertices.foreach_set('co',p.astype('f').ravel());me.update()
 attr(o,'Nuance_Dalle',np.repeat(a,8));attr(o,'Usure_Dalle',np.repeat(wear,8))
 for j,h in edit(o,'Dallage de la nef',[264]):
  w=h.field('Usure_Dalle')
  n=h.map(h.noise(4.8),.26,.76,.278,.49)
  h.tint(h.mul(h.field('Nuance_Dalle'),h.map(w,0,1,.88,.57)))
  h.rug(h.mix(h.mul(w,.69),h.val('Roughness'),n))
  h.bump(h.noise(23.),.0013,.29)
 # Seuls les appoints intérieurs sont modifiés. Le soleil, le ciel et l'exposition restent identiques.
 lights={}
 for i,f in [(2652,.39),(2677,.28),(2678,.39),(2650,.78)]+[(i,.59)for i in range(2655,2672,2)if O[i].name.startswith('Reflet des verrières')]:
  b=O[i];assert b.type=='LIGHT'
  data=own(b);data.energy*=f;lights[b.name]=round(data.energy,2)
 note('I01',dalles=len(q)-1,patinees=int((wear>.25).sum()),appoints_W=lights)

