"""Recompose deux fichiers contrôlés du Mont à partir de l'archive GitHub."""
from pathlib import Path
import os,time,json,hashlib,urllib.request,concurrent.futures as cf
racine='https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/24e43e90c94472205217b3ab5192ebebaa629419/Films/Archives/'
def lire(chemin,sha,n):
    for i in range(5):
        try:
            with urllib.request.urlopen(racine+chemin,timeout=65) as r:b=r.read(n+1)
            if len(b)!=n or hashlib.sha256(b).hexdigest()!=sha:raise IOError(chemin)
            return b
        except OSError:
            if i==4:raise
            time.sleep(i+1)
index=json.loads(lire('V36/index.json','1d9bf78bd39916a61510a8d6281877f5fd153507bc422de062de60265d3d8dc7',12471))
for nom,rep,v in [('Mont-V36.blend','Travelling/Scenes','V36'),('Traverse-Tournage.blend','Tournage','V19')]:
    sha,lignes=index[nom]
    dest=Path(rep)/nom
    dest.parent.mkdir(exist_ok=True,parents=True)
    if not dest.exists():
        tmp=dest.with_suffix('.part')
        def bloc(y):
            h,n=y
            return lire(v+'/Blocs/'+h+'.bin',h,n)
        with tmp.open('wb') as f,cf.ThreadPoolExecutor(6) as pool:
            for i,b in enumerate(pool.map(bloc,lignes)):
                f.write(b)
                if i%10==0:print(nom,i+1,len(lignes),flush=True)
        with tmp.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==sha
        os.link(tmp,dest)
        tmp.unlink()
    with dest.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==sha
    print('OK',nom,sha,flush=True)
