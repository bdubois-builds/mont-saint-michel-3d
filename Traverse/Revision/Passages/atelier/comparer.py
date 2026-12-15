"""Relier les rendus, les archives de la V18 et les références au sol."""
from pathlib import Path
from album import donnees,lire,DOSSIER
import csv,json,hashlib
from PIL import Image

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def comparer(r):
    v=lire(r/'mesures/poses-V18.json')
    rows=[]
    for cible in donnees(r):
        k=cible['k']
        a,b=(r/t/(k+'.png') for t in ['avant','apres'])
        with Image.open(a) as x,Image.open(b) as y:
            assert x.size==y.size==tuple(cible['format']) and x.mode==y.mode=='RGB'
            x.verify()
            y.verify()
        meta=lire(a.with_suffix('.json'))
        assert meta==lire(b.with_suffix('.json'))
        e=dict(vue=k,avant=sha(a),apres=sha(b),camera_identique=True,**meta,
               temoin=cible['source'],sha_photo=sha(r/cible['source']))
        if cible['frame']:
            i=cible['frame']
            q=next(p for p in v if p['frame0']==i)
            assert max(abs(x-y) for x,y in zip(q['position'],meta['position']))<.0001
            e.update(trame=i,temps_s=q['secondes'],sha_v18=sha(r/cible['film']))
        rows.append(e)
    assert len(rows)==17 and sum('trame'in e for e in rows)==6
    refs=list(csv.DictReader((r/'references/lectures-passage.csv').open()))
    assert len(refs)==30 and len(set(l['sha256'] for l in refs))==30
    for l in refs:
        fichier=r/'references/photos'/(l['id']+'.jpg')
        assert sha(fichier)==l['sha256']
    (r/'mesures/comparaisons.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')

if __name__=='__main__':comparer(DOSSIER)
