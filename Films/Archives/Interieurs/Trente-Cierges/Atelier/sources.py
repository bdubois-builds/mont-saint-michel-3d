"""Rassembler les photos de travail et plans. Les reproductions restent dans le fonds d'origine."""
from pathlib import Path
import subprocess as sp,sys,concurrent.futures,csv,json,hashlib,urllib.request
from urllib.parse import quote
rev='4dcd6af303736f2bc73beda5986e1fc312b067d9'
repo='bdubois-builds/mont-saint-michel-3d'
raw='https://raw.githubusercontent.com/'+repo+'/'+rev+'/'
zone='Traverse/References/par-zone/abbaye/interieur/'
def obtenir(args):
    dest,nom,f,obj=args
    d=dest/nom
    if d.exists():b=d.read_bytes()
    else:
        for i in range(3):
            try:
                with urllib.request.urlopen(raw+quote(f),timeout=60) as r:b=r.read()
                break
            except Exception:
                if i==2:raise
    assert hashlib.sha1(('blob %s\0'%len(b)).encode()+b).hexdigest()==obj,f
    d.write_bytes(b)
    return [nom,f,hashlib.sha256(b).hexdigest()]
def lire(git,dest):
    dest.mkdir(exist_ok=True,parents=True)
    a=sp.check_output(['git','-C',git,'-c','core.quotePath=false','ls-tree','-r',rev,'Traverse/References/par-zone','Films/Archives/Interieurs/Atlas/Provenance.csv']).decode()
    fich={x.split('\t',1)[1]:x.split()[2] for x in a.splitlines()}
    req={'Provenance.csv':'Films/Archives/Interieurs/Atlas/Provenance.csv'}
    obtenir((dest,'Provenance.csv',req['Provenance.csv'],fich[req['Provenance.csv']]))
    for q in csv.DictReader((dest/'Provenance.csv').open(encoding='utf-8-sig')):
        if q['Repère'] in ['D148','C16','G392','C17','D137','G134','C59']:req[q['Repère']+'.jpg']=q['Chemin Git']
    for f in fich:
        if f.startswith(zone+'notre-dame-des-trente-cierges/'):
            if '/commons/' in f or f.endswith('/manifest.csv'):req[Path(f).name]=f
            if '/plans/' in f:req['pl8.jpg']=f
        if f.startswith(zone+'cachots/commons/') and 'cachot-du-diable' in f:req[Path(f).name]=f
        if f==zone+'cachots/manifest.csv':req['cachots.csv']=f
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        r=list(pool.map(obtenir,[(dest,k,v,fich[v]) for k,v in req.items()]))
    with (dest/'Empreintes.csv').open('w',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(['Document','Fichier source','SHA-256']);w.writerows(r)
    print(len(r),'sources vérifiées')
if __name__=='__main__':lire(Path(sys.argv[1]),Path(sys.argv[2]))
