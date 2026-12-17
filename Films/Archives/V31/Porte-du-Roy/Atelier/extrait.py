from passage import *
from production import appliquer
s=ouvrir(E/'Rue.blend');appliquer(s);reg(s)
os.environ['EPREUVE']='1';os.environ['RATIO']='.5625'
c=cam(s,'V31 • Épreuve');s.camera=c
t,b=trace();debut=int(np.argmin(abs(t-77.8)))
print('Intervalle',debut+1,debut+108,t[debut],t[debut+107],flush=True)
for i in range(108):
    poser(s,c,b[debut+i],i+1)
s.frame_end=108
filmer(E/'Mouvement',range(1,109),512,2,4,True)
