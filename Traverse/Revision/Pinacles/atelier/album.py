"""Assemble the self-contained viewer and the data shared with the printed plates."""
import hashlib,json,csv,base64
from pathlib import Path
import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'mesures'
def load(f):return json.loads(f.read_text())
def digest(f):
    with f.open('rb') as g:return hashlib.file_digest(g,'sha256').hexdigest()

def readings():
    d=np.load(DATA/'radiales.npz')
    p={v['id']:{f:float(v[f])for f in ('x','y','z','angle_deg','z_modele')}|dict(slices=[])
        for v in csv.DictReader((DATA/'orientation.csv').open())}
    for k,g,h,r in zip(d['id'],d['grille'],d['z'],d['rayons_m']):
        if g:continue
        rr=np.where(np.isfinite(r),np.round(1000*r),-1).astype('i')
        p[k]['slices'].append([float(h),*rr.T.tolist()])
    for v in csv.DictReader((DATA/'radiales-par-pinacle.csv').open()):
        if v['grille']=='initiale':
            q=p[v['id']]
            q.update(median=[float(v[s+'_mediane_m'])*100 for s in ['avant','apres']],N=int(v['communs']))
    r=d['rayons_m']
    ok=r[np.isfinite(r).all(axis=-1)]
    e=np.abs(ok[:,1:]-ok[:,:1])
    print(len(ok),np.quantile(e,[.5,.90,1.],axis=0))
    assert len(p)==40
    return p,dict(total=len(ok),median=np.median(e,axis=0).tolist(),p90=np.quantile(e,.9,axis=0).tolist(),
                  maximum=e.max(axis=0).tolist(),over10cm=(e>.1).sum(axis=0).tolist(),
                  smaller=int((e[:,1]<e[:,0]-1e-6).sum()),larger=int((e[:,1]>e[:,0]+1e-6).sum()))
def image(path):
    return 'data:image/'+('jpeg' if path.suffix=='.jpg' else 'png')+';base64,'+base64.b64encode(path.read_bytes()).decode()
def main():
    ops=load(DATA/'operations.json')
    v=load(ROOT/'atelier'/'prises.json')
    assert len(v)==14
    data,stats=readings()
    stats['cameras']={}
    rec={}
    for k in v:
        f=[ROOT/d/(k+'.png')for d in ('avant','apres')]
        x,y=(load(a.with_suffix('.json'))for a in f)
        assert x==y and x['camera'].endswith(k),k
        photos=[]
        for a in f:
            im=Image.open(a)
            assert list(im.size)==x['taille'] and im.mode=='RGB'
            pix=np.asarray(im)
            assert np.isfinite(pix).all() and pix.std()>8
            magenta=int(np.count_nonzero((pix[:,:,0]>190)&(pix[:,:,2]>190)&(pix[:,:,1]<35)))
            assert not magenta
            photos.append(dict(sha256=digest(a),magenta=magenta))
        rec[k[:2]]=[k,*[image(a)for a in f],*x['taille']]
        stats['cameras'][k]=dict(**x,avant=photos[0],apres=photos[1])
    assert digest(ROOT/'Chevet.jpg')==load(ROOT/'atelier'/'south-input.json')['sha256']
    stats['source']=ops['empreinte']
    stats['sha256']=ops['sha256']
    (DATA/'comparaisons.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2)+'\n')
    inp=dict(plans=data,images=rec,photo=image(ROOT/'Chevet.jpg'),scene=ops['sha256'])
    html=(ROOT/'atelier'/'vision.html').read_text()
    (ROOT/'Pinnacles.html').write_text(html.replace('__PINS__',json.dumps(inp,separators=(',',':'),ensure_ascii=False)))
if __name__=='__main__':main()
