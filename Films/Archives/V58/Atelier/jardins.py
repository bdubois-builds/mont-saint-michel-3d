"""Végétation enracinée dans les triangles des deux terrasses."""
from outils import *
from mathutils.bvhtree import BVHTree
def gramines(nom,x,y,z,h,seed):
 # Limbe plié en deux segments, incliné et effilé. Tous les pieds sont ancrés.
 rng=np.random.default_rng(seed)
 n=len(z);p=np.stack([x,y,z-.002],axis=1)
 a=rng.random(n)*tau
 r=rng.uniform(.0018,.0052,n)
 u=np.stack((np.cos(a),np.sin(a),np.zeros(n)),axis=1)
 d=u*(h*rng.uniform(.18,.91,n))[:,None]
 delta=np.stack((-u[:,1],u[:,0],u[:,2]),axis=1)*r[:,None]
 mid=p+d*.22;mid[:,2]+=h*.56
 tip=p+d;tip[:,2]+=h
 v=np.stack((p-delta,p+delta,mid+delta*.61,mid-delta*.61,tip),axis=1).reshape(-1,3)
 f=np.array([0,1,2,3,3,2,4])[None,:]+5*np.arange(n)[:,None]
 me=bpy.data.meshes.new(nom)
 me.vertices.add(len(v));me.vertices.foreach_set('co',v.astype('f').ravel())
 me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.astype('i').ravel())
 me.polygons.add(n*2)
 me.polygons.foreach_set('loop_start',(np.arange(n)[:,None]*7+np.array([0,4])[None,:]).astype('i').ravel())
 couleurs=[(.044,.091,.021),(.082,.144,.028),(.066,.126,.031),(.112,.166,.038),(.154,.196,.042),(.184,.193,.061)]
 for i,c in enumerate(couleurs):me.materials.append(mat('Fétuques '+str(i),c,.81,.28,20,0))
 t=rng.normal(2.21,1.09,n)+.74*np.sin(x*2.7+y*3)+.41*np.sin(x*3.5-y*4)
 me.polygons.foreach_set('material_index',np.repeat(np.clip(t,0,5).astype('i'),2))
 me.update(calc_edges=True);assert not me.validate()
 ob=bpy.data.objects.new(nom,me);C.objects.link(ob);actions.add(nom)
def calvaire():
 o=O[6188];assert o.name.startswith('V29 • Pelouse')
 for _,b in edit(o,'Prairie du calvaire',[670]):
  b.tint((.442,.727,.43,1.))
  b.bs.inputs["Specular IOR Level"].default_value=.135;b.rug(.93)
  b.tint(b.map(b.noise(4.75),.20,.77,.59,1.17))
  b.bump(b.noise(104),.003,.56)
 for _,b in edit(o,'Banquette',[653]):
  b.tint((.65,.72,.63,1.))
 # On conserve les sujets de la V32 et le volume du Christ.
 for _,b in edit(O[6357],'Croix • zinc oxydé',[1288,1298]):
  b.col(b.mix(.74,b.base(),(.57,.572,.535,1.)))
  b.bs.inputs['Metallic'].default_value=.22;b.rug(.62)
 for _,b in edit(O[6358],'Étain grisé',[1299]):
  b.col(b.mix(.50,b.base(),(.23,.257,.266,1.)))
 rng=np.random.default_rng(5803)
 # Le gazon initial est le maillage de 41 x 59 quads du jardin V29.
 vv=xyz(o)
 fs=[list(f.vertices) for f in o.data.polygons if f.material_index==0 and len(f.vertices)==4]
 tree=BVHTree.FromPolygons(vv.tolist(),fs)
 N=59300
 x=rng.uniform(56.816,64.414,N);y=rng.uniform(48.73,60.007,N)
 t=np.sin(4.7*x+.7*y)+np.cos(7.77*y+2.3*x)+.45*np.sin(15.6*x-8.23*y)
 a=(y>48.755+.061*np.sin(x*6)+.092*np.exp(-((x-60.57)/1.2)**2))&(rng.random(N)<.853+.105*t)
 x=x[a];y=y[a];t=t[a]
 z=np.array([tree.ray_cast((i,j,39.5),(0.,0.,-1.),1.45)[0][2]for i,j in zip(x,y)])
 hauteur=np.clip(.032+.006*t+rng.normal(0.,.008,len(z)),.024,.071)
 hauteur+=.021*(np.minimum(x-56.81,64.41-x)<.44)
 # Les racines d'une touffe restent voisines. Variation des silhouettes sous la lumière rasante.
 m=5;u=np.repeat(x,m)+rng.normal(0.,.014,len(x)*m);v=np.repeat(y,m)+rng.normal(0.,.014,len(x)*m)
 gramines('V58 • Croix • prairie et lisières',u,v,np.repeat(z,m),np.repeat(hauteur,m)*rng.uniform(.47,1.27,len(u)),586)
 # Créer une vraie bande de terre en retrait des marches, à la place des faces du dallage.
 terre=mat('Humus du calvaire',(.089,.065,.040),.93,.57,7,.005)
 me=own(o);i=len(me.materials);me.materials.append(terre)
 n=0
 for f in me.polygons:
  x,y,z=o.matrix_world@f.center
  if 56.6<x<64.61 and 46.27<y<47.25 and 38.91<z<39.03 and f.normal.z>.90:
   f.material_index=i;n+=1
 note('J03',touffes=len(hauteur),brins=len(u),lit_nu=n)

def local(a):
 x=a[...,0]+6.2;y=a[...,1]+78.5
 return (x*.928+y*.372)/.999568,(-x*.372+y*.928)/.999568
def deplacer(a,d):
 a[...,0]-=d*.372;a[...,1]+=d*.928
def bancs():
 o=O[6459];a=xyz(o).reshape(481,138,3);u,v=local(a);x=u[:,0]
 assert np.abs(u[:,0]-np.linspace(-8.7,27.2,481)).max()<.002
 # Les quatre bancs et leur assise restent fixes. La terre reste continue dans les chemins.
 ar=v[:,17].copy();nouveau=ar.copy();ancien=v[:,119].copy()
 for k,(centre,rayon,profondeur,pente) in enumerate([(-.79,1.54,.86,.11),(6.46,1.92,1.19,-.16),(13.86,1.54,1.,.19),(20.73,1.87,1.06,.14)]):
  t=x-centre
  z1=np.clip(1-(t/2.22)**2,0,1)**1.17*1.97
  z2=profondeur*np.exp(-((t-.133*sin(k*7.1))/rayon)**4)
  nouveau+=z2*(1+pente*np.tanh(t)) - z1
 # Le passage devant un banc s’efface graduellement dans l’herbe.
 facteur=np.clip((x+4.1)/1.75,0,1)*np.clip((24.66-x)/1.8,0,1)
 nouveau+=facteur*(.26+.085*np.cos(3.52*x)+.044*np.sin(11.4*x)+.15*np.cos(.80*x+.77))
 nouveaux_bords=ancien+np.clip((x+4)/1.8,0,1)*np.clip((23.1-x)/4,0,1)*np.clip(v[:,-1]-ancien-1.12,0,2.57)*(.72+.055*np.sin(1.2*x)+.021*np.sin(4.15*x))
 nouveau=np.clip(nouveau,v[:,0]+.075,ancien-.75)
 deb=nouveau-ar;fin=nouveaux_bords-ancien
 d=np.zeros_like(v)
 d[:,:18]=deb[:,None]*np.linspace(0,1,18)
 d[:,18:120]=deb[:,None]+(fin-deb)[:,None]*np.clip((np.arange(18,120)-19)/100,0,1)
 d[:,120]=fin;d[:,121:]=fin[:,None]*np.linspace(1,0,17)
 dv=np.diff(v+d,axis=1);assert np.min(dv)>0,(np.min(dv),np.unravel_index(np.argmin(dv),dv.shape))
 deplacer(a,d);a[:,:,2]+=.0201*d;put(o,a.reshape(-1,3))
 # Déplacer les touffes et les graviers selon la même limite, sans étirer chaque brin.
 for ix,n in [(6464,3),(6465,5)]:
  b=O[ix];pos=xyz(b).reshape(-1,n,3);p,t=local(pos[:,0])
  va=np.interp(p,x,ar);vb=np.interp(p,x,ancien)
  if ix==6464:
   m=np.clip((t-va)/(vb-va),0,1)
   r=np.interp(p,x,deb)*(1.-m)+np.interp(p,x,fin)*m
  else:
   y=np.interp(p,x,v[:,0]);r=np.interp(p,x,deb)*np.clip((t-y)/(va-y),0,1)
  deplacer(pos,r[:,None]);pos[:,:,2]+=.0201*r[:,None];put(b,pos.reshape(-1,3))
 # Fondre le contact au lieu de peindre des disques. Le degré d'usure est attaché au sol.
 t=v+d
 rng=np.random.default_rng(582)
 diff=t-nouveau[:,None]
 lisiere=np.clip(1.-np.abs(diff-.08)/.50,0.,1.)
 usure=(.34+.43*rng.random(v.shape)+.22*np.sin(3.3*u+t))*lisiere
 usure[:,:18]*=.85
 attr(o,'Lisiere',usure.ravel())
 for j,h in edit(o,'Lisière du pré'):
  masque=h.mul(h.field('Lisiere'),h.map(h.noise(12),.22,.72,.16,1.))
  if j==2:
   h.tint((.695,.904,.701,1.))
   h.col(h.mix(masque,h.base(),(.194,.149,.079,1.)))
  else:
   h.tint((.73,.704,.626,1.))
   h.col(h.mix(masque,h.base(),(.069,.104,.028,1.)))
  h.bump(h.noise(23),.004,.62)
 # Reprendre le retour avec un déplacement continu sur les deux peaux, la maçonnerie et le chaperon.
 # Le déplacement est nul aux deux bouts. Les sections mitoyennes gardent leur coupe commune.
 bornes=[-7.76,-4.67,-3.23,-2.56,-.18,1.27,2.54,5.06,7.24,12.5,15.56,19.20,24.28,28.4,32.57]
 ordonnees=[18.10,17.68,17.49,17.39,17.14,17.21,17.49,18.39,19.07,18.8,18.78,19.12,19.10,18.67,18.36]
 changements={}
 for ix in [6466,6467,6468,6476]:
  b=O[ix];verts=xyz(b);p,t=local(verts);axe=np.interp(p,bornes,ordonnees)
  l=np.clip((.9-abs(t-axe))/.48,0,1)
  if ix==6476:l=np.ones_like(l)
  # Lisser les changements de direction près de l'escalier et du mur de la maison.
  fin=np.mean(np.stack([np.interp(p+val,bornes,ordonnees)for val in np.linspace(-2.11,2.11,33)]),axis=0)
  dd=l*np.clip((p+4.8)/2.2,0,1)*np.clip((31-p)/3,0,1)*(fin-axe-.185*np.exp(-((p-4.5)/3.45)**2))
  deplacer(verts,dd);put(b,verts)
  changements[b.name]=round(float(np.max(np.abs(dd))),3)
 # Vérifier toutes les dalles contiguës, aux angles comme sur les tronçons courants.
 rings=xyz(O[6467]).reshape(-1,2,8,3)
 gap=np.linalg.norm(rings[:-1,1]-rings[1:,0],axis=-1).max(axis=1)
 assert (gap<.0002).sum()>=len(gap)-10
 note('J07',deplacement_max_m=changements,chaperons=len(rings),jonctions_continues=int((gap<.0002).sum()),pas_min_mm=round(float(np.min(np.diff(v+d,axis=1)))*1000,2),banquettes=4)

