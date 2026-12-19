"""Construire le Mont V58 ou rendre les douze vues à partir des paramètres du premier tirage."""
import subprocess,argparse,json,hashlib,shutil,os,sys,time,importlib
from pathlib import Path as P
D=P(__file__).resolve().parent
q={t['id']:t for t in json.loads((D/'douze.json').read_text())}
groupes={'abbaye':['A07','I01'],'remparts':['B05','B07','E04'],'jardins':['J03','J07'],'rue':['J01','J02','E02'],'village':['V02','G04']}
assert set(sum(groupes.values(),[]))==set(q)
def h(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def construire(groups,test):
 import bpy
 src=P('Atlas/Scenes/Mont-V57.blend')
 dest=P('Accords/Scenes/Mont-V58.blend')
 if not test and dest.exists():raise FileExistsError(dest)
 assert h(src)=='6a4c0493676560ac0daff55cfc324ebe6900fb0bee316ad98eea9901d79d1946'
 assert h('Tournage/Traverse-Tournage.blend')=='56f5fe6c65264c4000b9693725eda16e9725f662e18ddef27b4bb1b3d4112bf5'
 bpy.ops.wm.open_mainfile(filepath=str(src.resolve()),load_ui=False,use_scripts=False)
 s=bpy.context.scene;s.frame_set(398)
 import outils as u
 before={o.name for o in s.objects}
 for name in groups:
  m=importlib.import_module(name)
  for func in {'abbaye':['chevet','nef'],'remparts':['courtine','fanils','ronde'],'jardins':['calvaire','bancs'],'rue':['montee','escalier'],'village':['eglise','lutins']}[name]:
   getattr(m,func)()
 bpy.context.view_layer.update()
 assert before<={o.name for o in s.objects}
 assert set(u.rapport)==set(sum((groupes[key]for key in groups),[]))
 data=dict(objets=len(s.objects),nouvelles_pieces=[o.name for o in u.C.objects],reprises=sorted(u.actions),details=u.rapport)
 if not test:
  s['V58']='Douze prises de vues • Raccords'
  dest.parent.mkdir(parents=True,exist_ok=True)
  bpy.ops.wm.save_as_mainfile(filepath=str(dest.resolve()),compress=True,relative_remap=True,check_existing=False)
  data['sha256']=h(dest);data['octets']=dest.stat().st_size
 else:data.update(test=True)
 p=P('Controle')/('essai-'+groups[0]+'.json' if test else 'chantier.json')
 p.parent.mkdir(exist_ok=True)
 p.write_text(json.dumps(data,indent=2,ensure_ascii=False))
 print('ASSEMBLÉ',data['objets'],flush=True)
def rendre(ids,essai):
 from ciels import lire
 hdr=D/'lumieres.json'
 if not P('lumieres.json').exists():shutil.copyfile(hdr,'lumieres.json')
 assert h(hdr)==h('lumieres.json')
 if not essai:
  assert not any(P('Photos',k+'.jpg').exists() for k in ids),'Sortie existante'
 else:
  construire(list(dict.fromkeys(g for g,v in groupes.items() if set(v)&set(ids))),True)
 import plateau
 for key in ids:
  t=q[key].copy()
  if essai:t.update(w=1216,spp=12,noise=.042)
  nom=plateau.ambiances[t['light']][0]+'_puresky'
  lire(nom)
  plateau.tirer(t)
if __name__=='__main__':
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('mode',choices=['construire','finir','paver','tester','rendre'])
 ap.add_argument('ids',nargs='*')
 a=ap.parse_args()
 if len(set(a.ids))!=len(a.ids) or not set(a.ids)<=set(q):ap.error('Vues inconnues ou répétées')
 if a.mode in ('construire','finir','paver') and a.ids:ap.error('Ce mode construit la scène entière.')
 if a.mode=='construire':
  construire(list(groupes),False)
 elif a.mode=='finir':
  import finition
  finition.construire()
 elif a.mode=='paver':
  import pavage
  pavage.construire()
 elif a.mode=='tester':
  os.environ['MSM_ESSAI']='1'
  rendre(a.ids or list(q),True)
 else:
  # Un processus par scène pour libérer le cache de Cycles.
  for variable in ('MSM_ESSAI','MSM_FINITION','MSM_RIVE'):os.environ.pop(variable,None)
  ids=a.ids or list(q)
  if any(P('Photos',k+'.jpg').exists() for k in ids):ap.error('Tirage déjà présent')
  toits=[k for k in ids if k in ('A07','V02')]
  chemin=[k for k in ids if k=='E04']
  base=[k for k in ids if k not in toits+chemin]
  lots=[lot for lot in (base,toits,chemin) if lot]
  if len(lots)>1:
   for lot in lots:
    subprocess.run([sys.executable,str(P(__file__).resolve()),'rendre',*lot],check=True)
  else:
   if toits or chemin:os.environ['MSM_FINITION']='1'
   if chemin:os.environ['MSM_RIVE']='1'
   rendre(ids,False)
