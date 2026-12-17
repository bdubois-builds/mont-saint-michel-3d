"""Contrôle des objets Git du lot 404 avant préparation des vignettes de consultation."""
from pathlib import Path
from PIL import Image, ImageOps
import csv,subprocess,io,hashlib,html,re
D=Path(__file__).resolve().parents[1];R=D.parent/'mont-saint-michel-3d';J=D/'Etudes'
sha='55bf89d176108a79489bbb6c978dc06419f677fc'
def git(*args):return subprocess.check_output(['git','-C',str(R),*args])
selection=[6,10,11,17,32,61,69,70,77,83,102,109,117,121,136,160,192,196,209,214,216,217]
l=[];dst=J/'Photos';dst.mkdir(exist_ok=True)
for q in csv.DictReader(open(J/'Lot-404.csv')):
    n=q['id']
    if int(n[1:])not in selection:continue
    b=git('cat-file','blob',q['blob'])
    assert hashlib.sha1(b'blob '+str(len(b)).encode()+bytes([0])+b).hexdigest()==q['blob']
    assert git('rev-parse',sha+':'+q['git_path']).decode().strip()==q['blob']
    p=dst/(n+'.jpg')
    im=Image.open(io.BytesIO(b));im.draft('RGB',(1400,1000))
    im=ImageOps.exif_transpose(im).convert('RGB');im.thumbnail((1320,990),Image.Resampling.LANCZOS);im.save(p,quality=88,optimize=True)
    l.append(dict(id=n,titre=q['title'],auteur=re.sub(r'<[^>]*>','',html.unescape(q['author'])),licence=q['license'],conditions=q['license_url'],url=q['page_url']or q['image_url'],depot='https://github.com/bdubois-builds/mont-saint-michel-3d/blob/'+sha+'/'+q['git_path'],sha256=hashlib.sha256(b).hexdigest(),sha256_apercu=hashlib.sha256(p.read_bytes()).hexdigest(),transformation='Orientation, réduction et compression JPEG. Source non incorporée au modèle.'))
assert len(l)==len(selection)
with open(J/'Reperes.csv','w')as f:
    w=csv.DictWriter(f,fieldnames=list(l[0]));w.writeheader();w.writerows(l)
