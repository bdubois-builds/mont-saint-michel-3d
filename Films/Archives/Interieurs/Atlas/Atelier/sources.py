"""Sources de l'atlas. Lecture brute uniquement, appariée aux objets Git."""
from pathlib import Path
import sys,hashlib,subprocess,urllib.request,concurrent.futures,csv,re,os
from urllib.parse import quote
rev='408b6902f1eb3055cf5effa7c22b8c007f9fffad'
repo='bdubois-builds/mont-saint-michel-3d'
base='Traverse/References/par-zone/'
root=Path(__file__).resolve().parents[1]
out=root/'Archives'
def cle(n):
 if re.match('ad50_28fi(136|137|148)_',n):return 'D'+n[9:12]
 if re.match('corroyer1877_fig(15|16|17|58|59|61|63|64|67)_',n):return 'C'+n[16:18]
 if re.match('gout1910_v02_p(134|388|392|396|390|394|398|260)',n):return 'G'+n[14:17]
 if n.startswith('gallicahd_btv1b53027695g_0'):return 'B'+n[26]
 if n in ['AP56P00514.jpg']:return 'POP514'
 if n=='documents/plans-gravures/manifest.csv':return 'Plans'
 if n=='documents/pop-memoire/records.csv':return 'POP'
 if n=='documents/pop-memoire/notices_selectionnees.csv':return 'Notices'
def obtenir(q):
 k,src,blob=q
 f=out/(k+Path(src).suffix)
 if f.exists():b=f.read_bytes()
 elif (git/src).is_file():b=(git/src).read_bytes()
 else:b=None
 def compatible():
  return b and hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==blob
 if not compatible():
  with urllib.request.urlopen('https://raw.githubusercontent.com/'+repo+'/'+rev+'/'+quote(src),timeout=90) as s:b=s.read()
 assert compatible(),src
 f.write_bytes(b)
 print(k,len(b),flush=True)
 return [k,src,blob,hashlib.sha256(b).hexdigest()]
if __name__=='__main__':
 git=Path(sys.argv[1]);out.mkdir(exist_ok=True)
 refs=subprocess.check_output(['git','-C',git,'-c','core.quotePath=false','ls-tree','-r',rev,base]).decode().splitlines()
 fichiers={}
 for line in refs:
  champs,f=line.split('\t',1);nom=f[len(base):]
  key='Index' if nom=='manifest.csv' else cle(nom) or cle(Path(f).name)
  if key:fichiers.setdefault(key,(key,f,champs.split()[-1]))
 with concurrent.futures.ThreadPoolExecutor(4) as pool:don=list(pool.map(obtenir,sorted(fichiers.values())))
 with (root/'Provenance.csv').open('w',encoding='utf-8-sig') as f:
  w=csv.writer(f);w.writerow(['Repère','Chemin Git','Objet Git','SHA-256']);w.writerows(don)
