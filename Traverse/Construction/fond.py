def degager(s):
 from jonctions import supprimer
 import numpy as np
 ob=s.objects["Façade occidentale • parement et arcatures"]
 def ench(p,m,i):
  X,Y,Z=p[i].T
  dx=X+28.026;dy=Y+8.314
  t=dx*.9634+dy*.268
  u=dx*.268-dy*.9634
  a=((abs(Z-78.89)<.005)|(abs(Z-88.86)<.005))&(abs(abs(u)-10.27)<.025)&(t>.498)
  b=((abs(Z-88.2)<.005)|(abs(Z-96.53)<.005))&(abs(abs(u)-5.56)<.025)&(t>.498)
  return a|b
 supprimer(ob,ench)
