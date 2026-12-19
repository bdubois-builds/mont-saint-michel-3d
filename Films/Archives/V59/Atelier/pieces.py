from commun import *
import importlib,prises
lieux={'auberge':'La Mère Poulard','logis':'Logis Tiphaine','eglise':'Église Saint-Pierre'}
def interieur(n):
 s=bpy.data.scenes.new(str(2+list(lieux).index(n)).zfill(2)+' • '+lieux[n])
 actif(s);s.use_fake_user=True;s.unit_settings.system='METRIC'
 d=importlib.import_module(n).construire(s,groupe(s,lieux[n]))
 for q in d['vues']:q['lieu']=lieux[n]
 prises.reglage(s,d['vues'])
 d['objets']=len(s.objects)
 ecrire('Controle/'+n+'.json',d)
 print(n,len(s.objects),flush=True)
 return s
if __name__=='__main__':
 bpy.ops.wm.read_factory_settings(use_empty=True)
 old=bpy.context.scene
 ss=[interieur(n)for n in sys.argv[2:] or lieux]
 bpy.data.scenes.remove(old);actif(ss[0]);sauver(sys.argv[1])
