"""Assises, plages de ruissellement et écoulement du chemin de ronde."""
from outils import *
def courtine():
 # Les deux parties frappées par les rayons utilisent Estran • Murailles.
 # Rompre les coulures quasi verticales (échelle Z 0,027) sans étirer les UV du granite.
 n=0
 for index in (348,1954):
  o=O[index]
  for _,h in edit(o,'Courtine orientale',[337]):
   ns=h.t.nodes
   ns['Vector Math.009'].inputs[1].default_value=(.86,.86,.245)
   ns['Noise Texture.006'].inputs['Scale'].default_value=1.88
   ns['Map Range.007'].inputs[3].default_value=.38
   ns['Vector Math.006'].inputs[1].default_value=(1.,1.,.42)
   # Une patine seconde suit les consoles et les exutoires les plus proches.
   z=h.z();g=h.map(z,9.2,15.75,0.,1.)
   traces=h.map(h.noise(1.09,(1.,1.,.19)),.50,.715,0.,.48)
   h.tint((.46,.49,.39,1.),h.mul(g,traces))
   h.tint(h.map(h.noise(.50),.26,.72,.74,1.045))
   h.bump(h.noise(15),.004,.27);n+=1
 assert n==2
 note('B05',parements=n)
def fanils():
 o=O[6443];me=own(o)
 # Le profil initial se compose de deux joues et de prismes fermés à trois sections de quatre points.
 # Partager les blocs longs dans leur propre plan de fruit, garder la tablette et les abouts.
 assert o.name.startswith('Les Fanils • Éperon')
 rng=random.Random(5802)
 bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table()
 ids=[]
 for f in me.polygons:
  if len(f.vertices)!=4:continue
  k=min(f.vertices)
  if list(f.vertices)!=[k+3,k+2,k+1,k]or k+11>=len(me.vertices):continue
  if f.material_index not in [2,3,4,5]:continue
  a,b,c,d=[me.vertices[k+i].co.copy()for i in range(4)]
  if (a-b).length<rng.uniform(.504,.685) or abs(c.z-b.z)<.09:continue
  if abs((me.vertices[k+8].co-a).length)>.17:continue
  vs=[bm.verts[t]for t in range(k,k+12)]
  if len({j for p in vs for j in p.link_faces})!=10:continue
  ids.append(vs)
 for vs in ids:
  faces={f for p in vs for f in p.link_faces};edges={e for f in faces for e in f.edges}
  cp=bmesh.ops.duplicate(bm,geom=[*vs,*faces,*edges])['vert_map']
  cut=rng.uniform(.405,.595)
  for i in (0,4,8):
   for l,r in ((i,i+1),(i+3,i+2)):
    L,R=vs[l],vs[r];a,b=L.co.copy(),R.co.copy()
    t=cut+(.008 if l%4==3 else -.008)
    gap=(.004 if i<8 else .01)/(a-b).length
    R.co=a.lerp(b,t-gap);cp[L].co=a.lerp(b,t+gap)
 assert len(ids)>80,len(ids)
 bm.to_mesh(me);bm.free();me.update()
 # Un même niveau d'embruns sur les ouvrages V38 et V57. Les chaînages de façade restent intacts.
 for ix in [6443,6966,6444,6441,6442]:
  for j,b in edit(O[ix],'Pied de marée'):
   noise=b.noise(.68,(1.,1.,1.55))
   height=b.add(b.z(),b.map(noise,.15,.82,-.3,.38))
   eau=b.map(height,6.38,8.3,1.,0.)
   if ix!=6966:
    gris=b.vec((.89,.98,1.055),'MULTIPLY',b.base())
    sat=b.n('HueSaturation');b.set(sat.inputs['Color'],gris)
    sat.inputs['Saturation'].default_value=.69
    b.col(sat.outputs[0])
    b.tint(b.map(b.noise(.81,(1.,1.,1.32)),.22,.75,.63,1.21))
   b.tint((.38,.465,.404,1.),eau)
   b.rug(b.mix(eau,b.val('Roughness'),(.39,.39,.39,1.)))
   b.bump(b.noise(42),.006,.38)
 note('B07',blocs_refendus=len(ids),hauteur_transition=[6.38,8.30])
def ronde():
 # Conserver les seuils. Tailler une cunette dans les dalles de rive (largeur utile de 23 cm).
 o=O[6031];me=own(o);assert len(me.vertices)%8==0
 a=xyz(o).reshape(-1,8,3)
 pierres=[]
 for k,g in enumerate(a):
  x,y,z=g.mean(0)
  if 128<x<133 and -59<y<-44.5:
   pierres.append(k)

 assert len(pierres)>7
 # Refaire chaque segment avec les mêmes 4 coins et une concavité de 2 cm.
 lit=Lot('Ronde • fil d’eau en granite creusé')
 matiere=o.material_slots[0].material
 for k in pierres:
  g=[V(p) for p in a[k]]
  r=[]
  for i,j in ((0,3),(1,2)):
   profil=[g[i],g[j]]
   for t,z in ((1.,0.),(.91,0.),(.795,.012),(.64,.019),(.50,.021),(.36,.019),(.205,.012),(.09,0.),(0.,0.)):
    profil.append(g[4+i].lerp(g[4+j],t)-Z*z)
   r.append(profil)
  lit.tube(r,matiere)
  if (g[5]-g[4]).cross(g[7]-g[4]).z<0:
   for m in range(len(lit.faces)-len(r[0])-2,len(lit.faces)):lit.faces[m]=lit.faces[m][::-1]
 sel=np.repeat(np.isin(np.arange(len(a)),pierres),8)
 mask(o,sel,'Dépose des dalles plates')
 cun=lit.make(.003)
 # La patine humide se concentre dans le creux, sans nappe brillante sur le passage.
 attr(cun,'Creux',np.tile([0,0,0,0,.22,.69,1,.69,.22,0,0],len(pierres)*2))
 for _,h in edit(cun,'Écoulement'):
  wet=h.mul(h.field('Creux'),h.map(h.noise(3.3),.24,.67,.21,1.))
  h.tint((.23,.28,.25,1.),wet);h.rug(h.map(wet,0.,.8,.66,.18))
 for i in [6032,6042]:
  p=O[i]
  verts=xyz(p)
  # Les dalles de rive et la chaussée empruntent des pierres différentes.
  x,y,z=verts.T;w=np.clip((y+61)/4,0,1)*np.clip((-39-y)/4,0,1)*np.clip((x-126)/2,0,1)
  attr(p,'Ronde',w)
  # Une nuance par pavé, affectée sur les sommets partagés de chaque bloc isolé.
  b=bmesh.new();b.from_mesh(p.data);b.verts.ensure_lookup_table()
  rng=random.Random(i);c=np.ones(len(x))
  for pt in b.verts:
   if pt.tag or w[pt.index]<.01:continue
   todo=[pt];f=rng.uniform(.66,1.08)
   while todo:
    b0=todo.pop()
    if b0.tag:continue
    b0.tag=True;c[b0.index]=f;todo.extend(e.other_vert(b0)for e in b0.link_edges)
  b.free();attr(p,'Mineral',c)
  for _,h in edit(p,'Schistes de la ronde'):
   wet=h.mul(h.field('Ronde'),h.map(h.noise(1.48),.30,.66,.05,.6 if i==6042 else .78))
   h.tint(h.field('Mineral'));h.tint((.40,.445,.431,1.),wet)
   h.rug(h.mix(wet,h.val('Roughness'),(.16,.16,.16,1.)))
   h.bump(h.noise(13),.0018,.24)
 note('E04',dalles_creusees=len(pierres),creux_mm=21)

