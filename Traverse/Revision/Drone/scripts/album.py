"""Former le comparateur autonome, depuis les PNG et les photographies créditées."""
from pathlib import Path
from base64 import b64encode
import math,json,sys,hashlib
import numpy as np
from PIL import Image

R=Path(__file__).resolve().parents[1]
S=R/'scripts'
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
def donnees():
    poses=lire(S/'prises.json');refs=lire(D/'references.json')
    d=[];controle={}
    for ligne in (S/'legendes.txt').read_text().splitlines():
        cle,groupe,titre,note=ligne.split('|')
        a=R/'avant'/(cle+'.png')
        b=R/'apres'/a.name
        meta=lire(a.with_suffix('.json'))
        assert egal(meta,lire(b.with_suffix('.json'))),cle
        w,h=meta['taille']
        pose=f"{meta['focale']:.1f} mm   ·   {w} × {h} px   ·   {meta['echantillons']} éch.".replace('.',',',1)
        rec=dict(id=cle,titre=titre,note=note,groupe=groupe,pose=pose,avant=url(a),apres=url(b))
        if cle.startswith('P')and cle[1].isdigit():
            ref=refs[cle[1:4]]
            assert sha(R/ref['photo'])==ref['photo_sha256']
            rec.update(photo=url(R/ref['photo']),titrePhoto=ref['titre'],**{k:ref[k]for k in ('auteur','licence','url','url_licence')})
        controle[cle]=dict(avant=bilan(a,[w,h]),apres=bilan(b,[w,h]),reglages=meta)
        d.append(rec)
    assert len(d)==len(poses)==61 and {a['id']for a in d}==set(poses)
    assert {f.stem for f in (R/'apres').glob('*.png')}==set(poses)
    enregistrer(D/'paires.json',controle)
    return d
def html(f):
    d=donnees()
    page=(S/'album.html').read_text()
    tour=[R/'orbite'/('Large%03d.png'%i) for i in range(0,360,30)]
    details={k:R/'details'/('Detail-'+k+'.png') for k in ['01-mer','09-chevet']}
    manifest={}
    for a in tour+list(details.values()):
        meta=lire(a.with_suffix('.json'))
        manifest[a.stem]=dict(reglages=meta,**bilan(a,meta['taille']))
    enregistrer(D/'complements.json',manifest)
    supplement=lire(D/'lumiere.json')['verre']
    soleils={k:url(R/'eclairage'/(k+'.png')) for k in supplement}
    extras=dict(soleil=soleils,tour=[url(a)for a in tour],details={k:url(a) for k,a in details.items()})
    page=page.replace('__EXTRAS__',json.dumps(extras))
    f.write_text(page.replace('__DONNEES__',json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')))
    print(f.name,len(d),f.stat().st_size)
if __name__=='__main__':
    html(R/'Comparer.html')
