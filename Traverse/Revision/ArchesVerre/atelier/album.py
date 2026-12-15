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
    assert len(notes)==len(poses)==33
    for no,(cle,v) in enumerate(sorted(poses.items()),1):
        assert int(cle[:2])==no
        partie,titre,notice=notes[no-1].split('|')
        yield dict(id=no,cle=cle,lieu=partie,titre=titre,notice=notice,photo=v['photo'])
def zone(f):
    # Mesure sur les codes RVB de l'épreuve, limitée à la zone indiquée, plombs inclus.
    # Ne pas interpréter comme des cd/m2 ou une mesure du monument.
    with Image.open(f)as im:
        v=np.asarray(im)
        y,x=np.indices(v.shape[:2])
        d=f.name[:2]
        m={'03':(x-302)**2+(y-248)**2<=180**2,
           '04':(x>=178)&(x<220)&(y>=225)&(y<380),
           '05':(x>=219)&(x<282)&(y>=304)&(y<561),
           '20':(x>=129)&(x<155)&(y>=202)&(y<527)}
        if d not in m:return None
        codes=v[m[d]]
        p=codes@np.array([.2126,.7152,.0722])
        return dict(taille=len(p),p10_mediane_p90=np.percentile(p,[10,50,90]).round(2).tolist(),
                    valeurs_rvb_moyennes=codes.mean(axis=0).round(2).tolist(),
                    pixels_tres_clairs=int(np.all(codes>=248,axis=1).sum()))
def controles(vues):
    controle={}
    for v in vues:
        k=v['cle'];meta=lire(R/'avant'/(k+'.json'))
        v['meta']=meta
        t=controle[k]={}
        for nom in ['avant','apres','soleil','details']:
            f=R/nom/(k+'.png')
            if nom=='soleil' and v['id'] not in (5,6,18,23,29,4,20):continue
            if nom=='details' and v['id'] not in (5,24,20,13):continue
            c=lire(f.with_suffix('.json'))
            param=meta.copy()
            if nom=='details':
                param.update(taille=c['taille'],echantillons=7)
                assert max(c['taille'])==824
            assert egal(param,c),(k,nom,c,param)
            t[nom]=bilan(f,c['taille'])
            if nom!='details' and zone(f):t[nom]['plage']=zone(f)
            v[nom]=url(f)
        if v['id'] in (31,32):
            f=D/'matiere'/(k+'.png')
            assert egal(meta,lire(f.with_suffix('.json')))
            v['etape']=url(f)
            assert bilan(f,meta['taille'])['sha256']!=t['apres']['sha256']
        assert t['avant']['sha256']!=t['apres']['sha256']
    assert sum(map(len,controle.values()))==77
    enregistrer(D/'rendus.json',controle)
def livrer(vues,sortie):
    refs=lire(D/'photos.json')
    assert set(refs)=={v['photo'] for v in vues if v['photo']}|{'A093','E030'}
    for k,a in refs.items():
        f=R/'photos'/(k+'.jpg')
        assert sha(f)==a['sha256']
        a['url']=url(f)
    cal=lire(D/'calage.json')
    assert egal(cal['camera'],lire(S/'prises.json')['30-Calage'])
    data=json.dumps(dict(vues=vues,photos=refs,calage=cal,oblique=lire(D/'oblique.json')),ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
    code=(S/'album.html').read_text()
    assert code.count('__DONNEES__')==1
    sortie.write_text(code.replace('__DONNEES__',data))
    print(sortie,sortie.stat().st_size)
if __name__=='__main__':
    vues=list(programme())
    controles(vues)
    livrer(vues,R/'Comparer.html')
