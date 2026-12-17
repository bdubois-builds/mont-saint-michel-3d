"""Sélection d'étude. Lire les clichés sous la révision de travail de references/par-zone."""
from pathlib import Path
from PIL import Image,ImageOps
import csv,hashlib,subprocess,io,html,re,shutil
D=Path(__file__).resolve().parents[1];R=D.parent/'mont-saint-michel-3d';J=D/'Etudes'
dest=J/'Photos';dest.mkdir(exist_ok=True)
sha='55bf89d176108a79489bbb6c978dc06419f677fc'
def git(*a):return subprocess.check_output(['git','-C',str(R),*a])
def empreinte(b):return hashlib.sha256(b).hexdigest()
rows=[]
def enregistrer(n,t,a,l,c,url,source,sha256,edition):
    rows.append(dict(id=n,titre=t,auteur=re.sub(r'<[^>]*>','',html.unescape(a)),licence=l,conditions=c,url=url,depot=source,sha256=sha256,sha256_apercu=empreinte((dest/(n+'.jpg')).read_bytes()),transformation=edition))
def traiter(n,q,chemin):
    obj=git('rev-parse',sha+':'+chemin).decode().strip()
    if q.get('blob'):assert obj==q['blob']
    b=git('cat-file','blob',obj)
    assert hashlib.sha1(b'blob '+str(len(b)).encode()+bytes([0])+b).hexdigest()==obj
    im=Image.open(io.BytesIO(b));im.draft('RGB',(1300,900))
    im=ImageOps.exif_transpose(im).convert('RGB');im.thumbnail((1280,940),Image.Resampling.LANCZOS)
    im.save(dest/(n+'.jpg'),quality=89,optimize=True)
    enregistrer(n,q['title'],q['author'],q['license'],q['license_url'],q['page_url']or q['image_url'],'https://github.com/bdubois-builds/mont-saint-michel-3d/blob/'+sha+'/'+chemin,empreinte(b),'Orientation, réduction et compression JPEG.')
base='Traverse/References/par-zone/'
for q in csv.DictReader(io.StringIO(git('show',sha+':'+base+'village/jardins/manifest.csv').decode())):
    n=q['libpath'][-7:-4]
    if n in '014 015 017 019 021 029 032 033 036 038'.split():
        traiter('J'+n,q,base+q['libpath'])
for q in csv.DictReader(open(D.parent/'Porte-du-Roy/Etudes/Lot-404.csv')):
    n=q['id']
    if n in 'R167 R169 R213 R255 R256 R257 R259 R264 R305 R309'.split():traiter(n,q,q['git_path'])
ancienne=D.parent/'Jardins-Montee/Etudes'
for q in csv.DictReader(open(ancienne/'Photographies.csv')):
    n=Path(q['fichier']).stem
    if n in 'R10 R11 R14 R17 R15 R16 R20 R09'.split():
        p=ancienne/'Reperes'/q['fichier']
        shutil.copyfile(p,dest/p.name)
        enregistrer(n,q['titre'],q['auteur'],q['licence'],q['licence_url'],q['url'],'V29 • '+q['repere'],q['sha256'],'Vignette de consultation V29, reprise sans nouvelle modification.')
assert len(set(q['url'] for q in rows))==28
with (J/'Reperes.csv').open('w') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]))
    w.writeheader();w.writerows(sorted(rows,key=lambda q:q['id']))
