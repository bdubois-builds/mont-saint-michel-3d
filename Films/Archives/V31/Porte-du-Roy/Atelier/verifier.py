"""Contrôles des fichiers transportés, distincts de la réouverture sous Blender."""
from pathlib import Path
import csv,json,hashlib,subprocess
import fitz,ezdxf
from PIL import Image
import numpy as np
D=Path(__file__).resolve().parents[1];J=D/'Etudes'
def lignes(n):return list(csv.DictReader(open(J/(n+'.csv'))))
def charge(n):return json.loads((J/(n+'.json')).read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
photos=lignes('Reperes')
assert len(photos)==22
for q in photos:
    assert sha(J/('Photos/'+q['id']+'.jpg'))==q['sha256_apercu']
    assert q['url'].startswith('https://') and q['depot'].startswith('https://github.com/')
st=lignes('Stations');assert len(st)==12
bilan={'photos':len(photos),'stations':len(st)}
for pdf,nn in [('Carnet-Descente',10),('Plan-Descente',1),('Deroule',1)]:
    doc=fitz.open(D/(pdf+'.pdf'));assert len(doc)==nn
    for page in doc:
        assert len(page.get_text())>100
        assert all(0<=p[0]<p[2]<=page.rect.width and 0<=p[1]<p[3]<=page.rect.height for p in page.get_text('words'))
    if nn==10:
        assert 'restent à vérifier' not in doc[8].get_text()
        assert sum(len(i.get_links())for i in doc)>=60
    bilan[pdf]=nn
diff={}
for station in st:
    p='Vue-%03d.png'%int(station['vue'])
    a,b=[np.array(Image.open(D/'Rendus'/n/p)).astype(float)for n in ['Avant','Apres']]
    assert a.shape==b.shape==(486,864,3)
    q=(np.abs(a-b).mean(2)>20).mean()
    assert q>.004;diff[p]=round(float(q),4)
bilan['fraction_pixels_delta20']=diff
content=(D/'Visite.html').read_text()
assert all(k not in content for k in ['@VUES','@FILM','@DOCS'])
v=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(D/'Descente.mp4'),'-pix_fmt','gray','-f','rawvideo','-']),np.uint8).reshape(108,288,512)
bilan['images_video']=len(v)
assert len(set(hashlib.sha256(a).digest() for a in v))==108
bilan['plus_grand_saut_luma']=round(float(abs(np.diff(v.mean((1,2)))).max()),2)
m=ezdxf.readfile(J/'Grande-Rue.dxf');assert m.units==6 and not m.audit().errors
for scene in ['Descente','Mont-V31']:
    c=charge('Controle-'+scene)
    assert c['poses']==960 and c['maillages']==86 and c['faces']==127054 and c['marge_min']>.22 and not c['intersections']
    assert len(lignes('Trajet-'+scene))==960
assert len(lignes('Vues'))==12 and len(lignes('Maillages'))==86
(J/'Verification.json').write_text(json.dumps(bilan,indent=2,ensure_ascii=False))
print('Contrôles de livraison',bilan)
