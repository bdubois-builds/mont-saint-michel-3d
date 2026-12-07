import numpy as np,laspy,repere,sys
zones=[(-44,-36,-7,6,'parvis'),(-39,-36,-2,.3,'devant la porte'),(-21,-6,26,33,'jardin du cloître')]
results=[[] for _ in zones]
with laspy.open(sys.argv[1]) as f:
 for p in f.chunk_iterator(450000):
  x,y=repere.eglise(p.x-367760,p.y-6846810)
  z=np.array(p.z)
  for l,(a,b,c,d,n) in zip(results,zones):
   l.extend(z[(x>a)&(x<b)&(y>c)&(y<d)&(z>=76)&(z<82)].tolist())
for l,info in zip(results,zones):
 print(info,len(l),np.percentile(l,(5,25,50,75,95)))
