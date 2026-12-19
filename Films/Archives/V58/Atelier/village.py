"""Saint-Pierre et les Lutins. Cotes locales reportées sur les menuiseries et les assises."""
from outils import *
def eglise():
 # Les vantaux sont deux objets composites. Préserver les ferronneries et les gonds.
 n=0
 for i in [5947,5951]:
  for _,b in edit(O[i],'Chêne de Saint-Pierre',[212,213,214]):
   b.tint((.235,.238,.147,1.));b.rug(.70)
   b.col(b.mix(.24,b.base(),(.063,.018,.008,1.)))
   b.bump(b.noise(78,(1.,1.,.08)),.0005,.23)
   n+=1
 # Fermer le vide entre le nu de l'escalier et le lit sous le chaperon. Le dessus des marches ne bouge pas.
 l=Lot('Saint-Pierre • sommiers rampants et joints de rive')
 y=14.611
 for j in range(6):
  Y1=y+.001;Y2=y+.316
  def flanc(t):
   x=105.039-.144*(t-14.612)
   h=22.524-.154*j
   return [V((x-.061,t,h-.284)),V((x-.061,t,h)),V((x+.078,t,h)),V((x+.078,t,h-.284))]
  l.tube([flanc(Y1),flanc(Y2)],M[[657,656,655][j%3]])
  y=Y2+.002
 l.make(.004)
 # Boucher le jour triangulaire dans la croupe avec un pan ardoisé. Arêtiers existants conservés.
 a=V((105.924,3.244,33.385));p=V((109.684,5.025,29.375));q=V((107.409,7.252,29.375))
 g=Lot('Saint-Pierre • fermeture de la croupe')
 nu=(p-a).cross(q-a).normalized()
 assert nu.z>.3
 ardoises=[mat('Angers • gris '+str(i),(.061*t,.068*t,.084*t),.588,.28,9,.0007)for i,t in enumerate([1.,1.07,.89,1.16,.81])]
 g.tube([[k+d*nu for k in (a,p,q)]for d in [-.071,-.015]],ardoises[0])
 def pan(x,h):
  k=p.lerp(q,x);return k.lerp(a,h)
 rng=random.Random(583)
 count=0
 for j in range(32):
  h0=j/32;h1=(j+1)/32
  cnt=max(1,round(15.5*(1-h0)))
  t=[0.]+[(k+(.34 if j%2 else -.22))/cnt for k in range(1,cnt)]+[1.]
  for s,r in zip(t,t[1:]):
   u=s+.0035/cnt;v=r-.0035/cnt
   g.face([pan(u,h0)+.005*nu,pan(v,h0)+.005*nu,pan(v,min(.999,h1+.001))-.003*nu,pan(u,min(.999,h1+.001))-.003*nu],rng.choice(ardoises))
   count+=1
 g.make()
 note('V02',bois=n,assises=6,ardoises=count)
def lutins():
 # Repère de la face 160 du relevé V31. Le panneau proche du coude est compris entre x 5,493 et 6,943.
 origine=V((94.319,-100.652,0));u=(V((91.481,-93.934,0))-origine).normalized();v=Z.cross(u)
 def p(x,d,z):return origine+u*x+v*d+Z*z
 lo=5.493;hi=6.943;mil=(lo+hi)/2
 o=O[6292];assert o.name.endswith('marinières 160')
 # Avancer la vitrine existante, les vêtements, le fond et le verre ensemble.
 # La menuiserie de la travée voisine et le passage de la porte restent au même emplacement.
 co=xyz(o);x=(co-np.array(origine))@np.array(u)
 actif=(x>lo-.0008)&(x<hi+.0008)
 assert actif.sum()>90
 co[actif]+=np.array(v)*.193;put(o,co)
 for i in [6288,6292]:
  for _,h in edit(O[i],'Vitrine sur la rue',[841,846,878,871]):
   if i==6292 and 'Chêne' in h.m.name:
    h.col(h.mix(.89,h.base(),(.544,.487,.399,1.)));h.tint(h.map(h.noise(19.),.25,.76,.86,1.08))
    h.set(h.bs.inputs['Emission Color'],(.40,.365,.30,1.));h.set(h.bs.inputs['Emission Strength'],.127)
   if 'Verre' in h.m.name:
    h.col((.905,.957,.977,1.));h.rug(.046)
    # Mettre en retrait le reflet du vitrage dans les deux travées.
    out=next(a for a in h.t.nodes if a.type=='OUTPUT_MATERIAL' and a.is_active_output)
    bs=out.inputs['Surface'].links[0].from_socket
    mix=h.n('MixShader');h.set(mix.inputs[0],.48);h.set(mix.inputs[1],bs)
    h.set(mix.inputs[2],h.n('BsdfTransparent').outputs[0]);h.set(out.inputs['Surface'],mix.outputs[0])
   if 'Reflet' in h.m.name:h.tint((1.28,1.46,1.62,1.))
 # Contrevents, console, appui en pierre et petites contre-fiches.
 g=Lot('Les Lutins • baie saillante et croisillons')
 def boite(a,b,D,E,h,H,m):
  g.tube([[p(x,D,h),p(x,E,h),p(x,E,H),p(x,D,H)]for x in (a,b)],m)
 peinture=mat('Jade • boiserie',(.046,.143,.094),.61,.23,7,.001,dir=(1.,1.,.19))
 ombre=M[882];ivoire=M[853]
 for x in (lo,hi):
  boite(x-.048,x+.048,.431,.696,8.276,9.963,peinture)
  boite(x-.061,x+.061,.659,.72,8.292,8.409,ombre)
  boite(x-.057,x+.057,.66,.721,9.79,9.887,ombre)
  boite(x-.023,x+.023,.645,.694,9.81,9.945,peinture)
  g.beam(p(x,.545,9.76),p(x,.916,9.885),.039,.037,ombre)
 boite(mil-.015,mil+.015,.642,.674,8.401,9.911,peinture)
 boite(lo+.04,hi-.04,.633,.677,9.827,9.872,peinture)
 boite(lo-.073,hi+.073,.445,.734,8.298,8.39,M[657])
 boite(lo-.048,hi+.048,.451,.63,7.538,8.313,M[663])
 for d in (.50,.659):
  boite(lo-.062,hi+.062,d-.029,d+.027,9.87,9.932,ombre)
 rng=random.Random(581)
 for i in range(5):
  a=lo-.055;h=7.571+i*.145
  while a<hi+.049:
   b=min(hi+.055,a+rng.uniform(.193,.403))
   if b>hi-.104:b=hi+.055
   boite(a+.004,b-.004,.614,rng.uniform(.645,.671),h+.005,h+.14,rng.choice([M[k]for k in [655,656,657,672,656,655]]));a=b
 g.make(.004)
 # Toile tendue, coutures et lambrequin. Débord maintenu au-dessus de la hauteur de passage.
 toile=mat('Toile vert de gris',(.162,.278,.219),.785,.22,15,.0007)
 tringle=mat('Fer peint',(.022,.028,.023),.39,.09,15,.0005,.68)
 g=Lot('Les Lutins • store, passepoil et lambrequin')
 a=lo-.095;b=hi+.084
 for x in (a+.024,b-.024):
  g.beam(p(x,.491,9.786),p(x,1.019,9.864),.026,.026,tringle)
  g.beam(p(x,.535,9.937),p(x,.997,9.868),.021,.022,tringle)
 for i in range(8):
  x=a+(b-a)*i/8;y=a+(b-a)*(i+1)/8
  g.tube([[p(k,.554,9.964),p(k,1.054,9.879),p(k,1.056,9.894),p(k,.555,9.979)]for k in (x,y)],toile)
  g.beam(p(x,.557,9.979),p(x,1.054,9.894),.006,.009,peinture)
  g.face([p(x,1.055,9.881),p(y,1.055,9.881),p(y,1.045,9.812),p((x+y)/2,1.047,9.801),p(x,1.045,9.812)],toile)
 g.beam(p(a,1.053,9.887),p(b,1.053,9.887),.026,.024,tringle)
 g.beam(p(a,1.047,9.804),p(b,1.047,9.804),.009,.009,ivoire);g.make(.0015)
 note('G04',vitrine_avancee_m=.193,store_depuis_nu_m=.584,largeur_vitrine_m=hi-lo,hauteur_libre_m=2.090)

