"""Former le comparateur autonome, depuis les PNG et les photographies créditées."""
from pathlib import Path
from base64 import b64encode
import math,json,sys,hashlib
import numpy as np
from PIL import Image

R=Path(__file__).resolve().parents[1]
S=R/"atelier"
D=R/'mesures'

def lire(f):return json.loads(f.read_text(encoding='utf8'))
def sha(f):
    with f.open('rb')as h:return hashlib.file_digest(h,'sha256').hexdigest()
def url(f):
    return 'data:image/'+('jpeg' if f.suffix=='.jpg' else 'png')+';base64,'+b64encode(f.read_bytes()).decode('ascii')
def enregistrer(f,r):
    f.write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n')
def egal(a,b):
    if isinstance(a,dict):return a.keys()==b.keys()and all(egal(v,b[k])for k,v in a.items())
    if isinstance(a,list):return len(a)==len(b)and all(egal(v,w)for v,w in zip(a,b))
    if type(a)==float:return math.isclose(a,b,abs_tol=0.00001)
    return a==b
def bilan(f,taille):
    with Image.open(f)as im:
        assert im.mode=='RGB' and list(im.size)==taille
        v=np.asarray(im)
        k=v@np.array([.2126,.7152,.0722])
        rose=int(((v[:,:,0]>208)&(v[:,:,2]>208)&(v[:,:,1]<62)).sum())
        assert rose==0 and k.std()>4,f.name
        return dict(sha256=sha(f),magenta=rose,luminance_moyenne=round(float(k.mean()),2),ecart_type=round(float(k.std()),2),pixels_tres_clairs=int(np.all(v>=248,axis=2).sum()))
def programme():
    poses=lire(S/'prises.json')
    notes=(S/'legendes.txt').read_text().splitlines()
    assert len(notes)==len(poses)==24
    for no,(cle,v) in enumerate(sorted(poses.items()),1):
        assert int(cle[:2])==no
        partie,titre,notice=notes[no-1].split('|')
        yield dict(id=no,cle=cle,lieu=partie,titre=titre,notice=notice,photo=v['photo'])
def controles(vues):
    controle={}
    for v in vues:
        k=v['cle'];meta=lire(R/'avant'/(k+'.json'))
        v['meta']=meta
        t=controle[k]={}
        for nom in ['avant','apres','soleil']:
            f=R/nom/(k+'.png')
            if nom=='soleil' and v['id'] not in (13,16,19,21):continue
            c=lire(f.with_suffix('.json'))
            assert egal(meta,c),(k,nom,c,meta)
            t[nom]=bilan(f,c['taille'])
            v[nom]=url(f)
        assert t['avant']['sha256']!=t['apres']['sha256']
    assert sum(map(len,controle.values()))==52
    enregistrer(D/'rendus.json',controle)
def livrer(vues,sortie):
    refs=lire(D/'photos.json')
    assert set(refs)=={v['photo'] for v in vues if v['photo']}|{'E025'}
    for k,a in refs.items():
        f=R/'photos'/(k+'.jpg')
        assert sha(f)==a['sha256']
        a['url']=url(f)
    cal=lire(D/'calage.json')
    assert egal(cal['camera'],lire(S/'prises.json')['24-Calage'])
    data=json.dumps(dict(vues=vues,photos=refs,calage=cal,profils=lire(D/"profils.json")),ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
    code=(S/'album.html').read_text()
    assert code.count('__DONNEES__')==1
    sortie.write_text(code.replace('__DONNEES__',data))
    print(sortie,sortie.stat().st_size)
if __name__=='__main__':
    vues=list(programme())
    controles(vues)
    livrer(vues,R/'Comparer.html')
