"""Construire le village sur les bibliothèques V58, sans les modifier."""
from commun import *
import importlib,prises
if __name__=='__main__':
 s=base()
 for nom in ('voies','ravalement','toits'):
  t=time.time()
  d=importlib.import_module(nom).construire(s,groupe(s,nom))
  ecrire('Controle/'+nom+'.json',d)
  actif(s)
  print('Test',nom,len(s.objects),time.time()-t,flush=True)
 qs=lire(D/'exterieurs.json')
 prises.reglage(s,qs)
 print('Choix',len(qs),len(s.objects),flush=True)
 sauver(sys.argv[1] if len(sys.argv)>1 else 'Village/Scenes/Etude.blend')
