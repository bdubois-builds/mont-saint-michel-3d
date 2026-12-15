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
    assoc=lire(D/'rapprochements.json')
    notes=(S/'legendes.txt').read_text().splitlines()
    assert len(notes)==len(poses)==34
    for no,(cle,v) in enumerate(sorted(poses.items()),1):
        assert int(cle[:2])==no
        partie,titre,notice=notes[no-1].split('|')
        yield dict(id=no,cle=cle,lieu=partie,titre=titre,notice=notice,photo=assoc.get(str(no),v['photo']))
def controles(vues,verifier_originaux=True):
    controle={}
    provenance=lire(D/'provenance.json')
    assert provenance['base']==lire(D/'operations.json')['empreinte']
    assert egal(lire(D/'soleil.json'),lire(D/'soleil-temoin.json'))

    for v in vues:
        k=v['cle'];meta=lire(R/'avant'/(k+'.json'))
        v['meta']=meta
        t=controle[k]={}
        for nom in ['avant','apres','temoin-nord','soleil']:
            f=R/nom/(k+'.png')
            if nom in ('soleil','temoin-nord') and v['id'] not in (13,16,19,21):continue
            c=lire(f.with_suffix('.json'))
            assert egal(meta,c),(k,nom,c,meta)
            t[nom]=bilan(f,c['taille'])
            v[nom]=url(f)
        if verifier_originaux and k in provenance['rendus']:
            assert t['avant']['sha256']==provenance['rendus'][k]['apres']
            if 'soleil' in t:assert t['temoin-nord']['sha256']==provenance['rendus'][k]['soleil']
        if t['avant']['sha256']==t['apres']['sha256']: print('Image inchangée',k)
    assert sum(map(len,controle.values()))==76
    enregistrer(D/'rendus.json',controle)
    gros={}
    for v in vues:
        if v['id'] not in (13,27,29):continue
        f=R/'details'/(v['cle']+'.png')
        c=lire(f.with_suffix('.json'))
        assert max(c['taille'])==1000 and c['echantillons']==9
        assert all(egal(a,v['meta'][b]) for b,a in c.items() if b not in ('taille','echantillons'))
        gros[v['cle']]=bilan(f,c['taille'])
        v['grand']=url(f)
        v['large']=c['taille']
    enregistrer(D/'details.json',gros)
def livrer(vues,sortie):
    refs=lire(D/'photos.json')
    op=lire(D/'operations.json')
    for v in vues:
        if v['id'] not in (19,20,21):continue
        for cle,fic,origine in [('uv0','visibilite-avant','empreinte'),('uv1','visibilite','sha256')]:
            t=lire(D/(fic+'.json'))
            assert t['blend']==op[origine]
            v[cle]=t['vues'][v['cle']]
            assert v[cle]['taille']==v['meta']['taille']
        assert v['uv0']['pixels_granite_profils']==v['uv1']['pixels_granite_profils']
        assert not v['uv1']['pixels']
    assert set(refs)=={v['photo'] for v in vues if v['photo']}|{'E025'}
    for k,a in refs.items():
        f=R/'photos'/(k+'.jpg')
        assert sha(f)==a['sha256']
        a['url']=url(f)
    data=json.dumps(dict(vues=vues,photos=refs),ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
    code=(S/'album.html').read_text()
    assert code.count('__DONNEES__')==1
    sortie.write_text(code.replace('__DONNEES__',data))
    print(sortie,sortie.stat().st_size)
if __name__=='__main__':
    vues=list(programme())
    assert sha(R/'Traverse-Textures.blend')==lire(D/'operations.json')['sha256']
    controles(vues,'--recalcul' not in sys.argv)
    livrer(vues,R/'Comparer.html')
