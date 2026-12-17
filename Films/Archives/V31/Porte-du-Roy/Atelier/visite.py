"""Fabrique un comparateur HTML autonome et sa notice de stations."""
from angles import stations
from pathlib import Path
from PIL import Image,ImageOps
import json,base64,csv,io,re,html
D=Path(__file__).resolve().parents[1];J=D/'Etudes';E=D/'Calcul';R=D/'Rendus'
def url(b,m='image/jpeg'):return 'data:'+m+';base64,'+base64.b64encode(b).decode()
def jpeg(file,x,y,q):
    im=ImageOps.exif_transpose(Image.open(file)).convert('RGB');im.thumbnail((x,y),Image.Resampling.LANCZOS)
    b=io.BytesIO();im.save(b,'JPEG',quality=q,optimize=True,subsampling=0);return url(b.getvalue())
don=[];refs={}
catalogue={q['id']:q for q in csv.DictReader(open(J/'Reperes.csv'))}
with open(J/'Stations.csv','w')as f:
    csv.writer(f).writerows([['vue','titre','repère','lecture']]+stations)
for n,nom,r,lecture in stations:
    img='Vue-%03d.png'%n;apres=R/'Apres'/img;hq=R/'Details'/img
    don.append(dict(n=n,t=nom,r=r,c=lecture,a=jpeg(R/'Avant'/img,896,504,91),b=jpeg(hq if hq.exists()else apres,1408,792,93),v=jpeg(apres,224,126,80)))
    if r not in refs:
        ref=catalogue[r].copy();ref['auteur']=re.sub(r'<[^>]*>','',html.unescape(ref['auteur']));ref['img']=jpeg(J/('Photos/'+r+'.jpg'),1400,1000,87);refs[r]=ref
def enc(d):return json.dumps(d,ensure_ascii=False).replace('</','<\\/')
v=(D/'Atelier/comparer.html').read_text().replace('@VUES',enc(don)).replace('@DOCS',enc(refs))
p=D/'Descente.mp4'
if p.exists():v=v.replace('@FILM',url(p.read_bytes(),'video/mp4'))
(D/'Visite.html').write_text(v)
