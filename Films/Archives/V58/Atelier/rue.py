"""Reprise des deux axes du dossier Jardins-Montee V29 et du perron oriental."""
from outils import *
from bisect import bisect_right
class Axe:
 def __init__(self,a):
  self.p=[V(t)for t in a];p=self.p
  u=[(b-a).xy.to_3d().normalized() for a,b in zip(p,p[1:])]
  self.n=[];self.d=[0.]
  for i,a in enumerate(p):
   x,y=u[max(0,i-1)],u[min(i,len(u)-1)]
   self.n.append(Z.cross(x+y)/(1+x.dot(y)))
   if i:self.d.append(self.d[-1]+(a-p[i-1]).xy.length)
  self.L=self.d[-1]
 def pt(self,t,r=0,dz=0):
  j=max(0,min(len(self.p)-2,bisect_right(self.d,t)-1))
  a=(t-self.d[j])/(self.d[j+1]-self.d[j])
  return self.p[j].lerp(self.p[j+1],a)+self.n[j].lerp(self.n[j+1],a)*r+Z*dz
def rebattre(o,q,j):
 g=Lot('Rive de la montée '+str(j+1));w=.1425;ep=.143
 rng=random.Random(5838+j);rand=rng.uniform;pick=rng.choice
 lie=M[663];gris=[M[i]for i in [657,656,655,657,672,655,656,657,655,656,644,656,655,678,657]]
 n=0
 # Le noyau, ses deux parements et les pierres du couronnement suivent exactement les mêmes onglets.
 for a,b in zip(q.d,q.d[1:]):
  def section(t):
   l=q.pt(t,-w,-ep+.009);r=q.pt(t,w,-ep+.009)
   return [V((l.x,l.y,.5)),V((r.x,r.y,.5)),r,l]
  g.tube([section(a),section(b)],lie)
  count=round((b-a)/.406)or 1
  x=[a]+[a+(b-a)*(k+rand(-.19,.19))/count for k in range(1,count)]+[b]
  for l,r in zip(x,x[1:]):
   k=rand(.01,.022);W=w+rand(.017,.026);h=rand(-.009,.012)
   t=[l+.002,l+k,(l+r)/2,r-k,r-.002]
   sections=[]
   for i,d in enumerate(t):
    z=h+rand(-.004,.005)-(.64*k if i in (0,4) else 0.)
    R=W+rand(-.003,.003)-(.51*k if i in (0,4) else 0.)
    sections.append([q.pt(d,s,v)for s,v in [(-R+.014,-ep),(R-.014,-ep),(R,-ep+.012),(R,z-k),(R-k,z),(-R+k,z),(-R,z-k),(-R,-ep+.012)]])
   g.tube(sections,pick([M[657],M[655],M[656],M[657]]))
 def moellon(pts,fn,sens,relief=None):
  nonlocal n
  ctr=sum(pts,V((0.,0.)))/4
  if sens<0:pts=pts[::-1]
  R=[]
  for k,c in enumerate(pts):
   R.extend([c.lerp(pts[k-1],rand(.066,.22)),c.lerp(pts[(k+1)%4],rand(.065,.23))])
   if k%2==0:R.append(c.lerp(pts[(k+1)%4],rand(.29,.73)).lerp(ctr,rand(-.044,.078)))
  h=relief or rand(.007,.023)
  g.tube([[fn(*t,-.019) for t in R],[fn(*t,h-rand(.003,.009))for t in R],
          [fn(*t.lerp(ctr,rand(.039,.114)),h+rand(-.004,.003))for t in R]],pick(gris))
  n+=1
 def lit(t,h):return h+.014*sin(1.37*t+h)+.009*sin(5.6*t-3*h)+.006*sin(9.82*t+.7*h)
 for side in (1,-1):
  def point(t,z,k):
   p=q.pt(t,-side*(w+k));p.z=z;return p
  h=min(p.z for p in q.p)-3.66
  while h<max(p.z for p in q.p):
   h1=h+rand(.123,.213)
   a=0.
   while a<q.L-.01:
    b=a+rand(.185,.395)
    if q.L-b<.14:b=q.L
    l=a+.0047;r=b-.0047;a=b
    z0=lit(l,h);z1=lit(r,h);m0=q.pt(l).z-ep-.003;m1=q.pt(r).z-ep-.003
    if min(m0-z0,m1-z1)<.045 or m0-z0>(3.66 if side>0 else 1.85):continue
    z2=min(m1,lit(r,h1));z3=min(m0,lit(l,h1))
    pts=[V((l,z0+.004)),V((r,z1+.004)),V((r,z2-.004)),V((l,z3-.004))]
    moellon(pts,point,side)
   h=h1
 # Tableaux de la ruelle. Des pierres d'angle assisées marquent chaque extrémité sans fermer le passage.
 for t,sign in [(0,-1),(q.L,1)]:
  if j and sign==1:continue
  def retour(r,z,d):
   p=q.pt(t+sign*d,r);p.z=z;return p
  h=q.pt(t).z-ep
  while h>q.pt(t).z-3.52:
   a=h-rand(.138,.194)
   moellon([V(x)for x in ((-w,a+.005),(w,a+.005),(w,h-.004),(-w,h-.004))],retour,sign,.014);h=a
 # Remplacement du maillage en place. Aucune seconde peau superposée à la V29.
 tmp=g.make();old=o.data;o.data=tmp.data;bpy.data.objects.remove(tmp,do_unlink=True)
 actions.discard(g.nom);actions.add(o.name)
 assert not old.users
 bpy.data.meshes.remove(old)
 for _,b in edit(o,'Granite et chaux du bourg'):
  b.tint((1.144,1.119,1.074,1.))
  b.col(b.mix(.15,b.base(),(.28,.245,.201,1.)))
 return n
def montee():
 a,b=map(Axe,json.loads((D/'axes.json').read_text()))
 r1=rebattre(O[6150],a,0);r2=rebattre(O[6151],b,1)
 note('J01',moellons=r1,axe_m=round(a.L,3))
 # Déplacer le feuillage vers l'intérieur depuis son ancrage. La retombée basse du lierre reste libre.
 count=0
 for i,axe in [(6177,a),(6178,b),(6350,a),(6352,b)]:
  o=O[i];p=xyz(o);x,y,z=p.T
  ax=np.array(axe.p);ax=ax[np.argsort(ax[:,1])]
  dx=x-np.interp(y,ax[:,1],ax[:,0]);dz=z-np.interp(y,ax[:,1],ax[:,2])
  t=np.clip((.77-np.abs(dx))/.62,0,1)*np.clip((y-26.1)/2.1,0,1)*np.clip((38.-y)/2.,0,1)
  t*=np.clip((dz+.14)/.142,0,1)*np.clip((1.85-dz)/.96,0,1)
  d=t*np.clip(dx+.246,0,.30)
  if i in (6350,6352):d*=.56
  x-=d;put(o,p);count+=int((d>.03).sum())
 # Le haut du mur en retour relevé en 3D est à une autre cote que le mur de rue.
 # Reculer son nez trop saillant pour que l'extrémité vienne s'appuyer à l'intérieur.
 o=O[350];p=xyz(o);x,y,z=p.T
 e=(x-98.682)*.9704+(y-31.991)*.241
 t=(x-98.682)*.241-(y-31.991)*.9704
 idx=(abs(e)<.09)&(abs(t)<.214)&(z>25.82)&(z<26.18)
 x[idx]-=.17;y[idx]-=.042;put(o,p)
 assert 0<idx.sum()<40
 libre=(a.p[-1]-b.p[0]).xy.length-.028
 assert libre>1.16
 note('J02',moellons=r2,largeur_sur_axe_m=round(libre,3),nez_repris=int(idx.sum()),sommets_vegetaux_degages=count)

def escalier():
 # Chaque pierre du parement initial a deux anneaux de 10 sommets.
 o=O[1273];assert o.name.startswith('Moellons • Murets')
 p=xyz(o);a=p.reshape(-1,20,3);centres=a.mean(1);x,y,z=centres.T
 side=(x>66.45)&(x<75.37)&(z>35.15)&(abs(y-75.456-.494*(x-72.30))<.35)
 axe=np.array([.8965,.443,0]);normal=np.array([.443,-.8965,0])
 indices=np.flatnonzero(side)
 assert len(indices)>110
 # Redresser localement les lits. La lèvre de chaque pierre haute revient de quelques millimètres.
 rng=random.Random(5864)
 sub=Lot('Escalier • petits moellons de reprise')
 split=0
 support=O[6583]
 assert 'M10'in support.name
 gris=[M[655],M[656],M[657],M[657],M[672],M[657]]
 for i in indices:
  pos=a[i]
  assert np.ptp(pos@axe)<1.75
  # Réduire le relief des parpaings, sans avancer le mur vers les marches.
  pos[10:]-=normal*.012
  h=pos@axe;mn,mx=h.min(),h.max()
  if mx-mn<rng.uniform(.38,.57):continue
  c=rng.uniform(.41,.59);u=.005/(mx-mn)
  extra=pos.copy()
  pos[:]-=(h-mn)[:,None]*(1-c+u)*axe
  extra+=(mx-h)[:,None]*(c+u)*axe
  sub.tube([extra[:10],extra[10:]],rng.choice(gris))
  split+=1
 put(o,p)
 sub.make(.002)
 # Le petit appareil est clair sous la pluie, plus ocre sur les arêtes exposées.
 attr(o,'Perron',np.repeat(side.astype(float),20))
 for _,b in edit(o,'Perron haut'):
  b.tint((.84,.87,.90,1.),b.field('Perron'))
 # Adoucir les arêtes de la rampe et les nez de marches à proximité, sans toucher à la hauteur utile.
 chanfrein(support,.009)
 e=O[1266];p=xyz(e);x,y,z=p.T
 region=(x>64.)&(x<76.1)&(y>72.)&(y<80.1)&(z>35.10)&(z<41.1)
 assert region.sum()>150
 me=own(e)
 sel=np.empty(len(me.polygons),'i');me.polygons.foreach_get('material_index',sel)
 start=np.empty(len(me.polygons),'i');me.polygons.foreach_get('loop_start',start)
 verts=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',verts)
 active=region[verts[start]]
 for idx in np.unique(sel[active]):
  m=e.material_slots[idx].material.copy();m.name='V58 • Nez du perron · '+str(idx)
  b=Sh(m);b.tint((.89,.89,.85,1.));bev=b.n('Bevel')
  bev.inputs['Radius'].default_value=.007;bev.samples=4
  if b.bs.inputs['Normal'].is_linked:b.set(bev.inputs['Normal'],b.val('Normal'))
  b.set(b.bs.inputs['Normal'],bev.outputs[0])
  sel[active&(sel==idx)]=len(me.materials);me.materials.append(m)
 me.polygons.foreach_set('material_index',sel);me.update()
 # Touffes de cymbalaire au contact des joints réels, avec des tiges courtes regardant le jour.
 feuille=Lot('Perron • cymbalaire des murs')
 verts=[mat('Folioles %d'%j,c,.8,.18,30,.0004) for j,c in enumerate([(.076,.108,.02),(.087,.144,.029),(.037,.074,.014)])]
 for i in indices:
  x,y,z=centres[i]
  if not (68.2<x<71.68 and 36.3<z<38.4 and rng.random()<.22):continue
  p=V(a[i][14]);p-=V(normal)*.018
  end=p+V(normal)*.098-Z*rng.uniform(.08,.22);feuille.beam(p,end,.005,.004,verts[0])
  for j in range(9):
   t=p.lerp(end,.22+.091*j);u=V(axe)*rng.uniform(.022,.049)*(-1 if j%2 else 1)
   v=t+u+V(normal)*.017;w=v+u*.55-Z*rng.uniform(.01,.029)
   feuille.face([t,v+Z*.012,w,v-Z*.012],rng.choice(verts))
 if feuille.pts:feuille.make()
 note('E02',pierres_reprofilees=len(indices),refendues=split,faces_des_marches=int(active.sum()),limbes=len(feuille.faces)//15*9)

