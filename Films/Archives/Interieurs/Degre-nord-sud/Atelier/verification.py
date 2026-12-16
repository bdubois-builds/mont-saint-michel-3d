"""Contrôle les fichiers livrés, les trajectoires, le registre, les versions embarquées et le PDF."""
import ast,csv,json,math,hashlib,zipfile,re,base64
from pathlib import Path
from PIL import Image
import fitz,openpyxl
p=Path(__file__).resolve().parents[1]
def sha(file):
    with file.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
for script in (p/'Atelier').glob('*.py'):ast.parse(script.read_text())
def charger(n):
    with (p/n).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
table=charger('References.csv');poses=charger('Trajectoire.csv')
assert len(table)==len({l['Repère'] for l in table})==30
assert all(re.fullmatch('[a-f0-9]{64}',l['SHA-256']) and l['Notice'].startswith('https://') for l in table)
assert len(poses)==2688 and all(int(q['image'])==i for i,q in enumerate(poses,1))
coord=[tuple(float(o[q]) for q in ('x_m','y_m','z_m')) for o in poses]
distances=[math.dist(a,b) for a,b in zip(coord,coord[1:])]
assert round(sum(distances),2)==107.16 and max(distances)*24<1.4
registre=json.loads((p/'Passages.json').read_text())
assert len(registre['passages'])==20 and registre['visite']['images']==len(poses)
assert set(r['id'] for r in registre['visite']['ordre'])<={r['id'] for r in registre['passages']}
wb=openpyxl.load_workbook(p/'Inventaire-3D.xlsx')
assert len(wb.sheetnames)==10
assert wb['Méthode']['B15'].value==sha(p/'Mont-Saint-Michel-Galerie.blend')
assert wb['Méthode']['B6'].value==sha(p.parent/'Aquilon/Mont-Saint-Michel-Aquilon.blend')
for i,r in enumerate(registre['passages'],5):
    assert [wb['Passages'].cell(i,j).value for j in range(1,7)]==[r[k] for k in ('depart','arrivee','etat','description','suite','source')]
for i,r in enumerate(table,5):assert wb['Sources Galerie'].cell(i,2).hyperlink.target==r['Notice']
for name in ['Galerie-nord-sud.blend','../Aquilon/Mont-Saint-Michel-Aquilon.blend','../Aquilon/Aquilon-et-Promenoir.blend','../Mont-Saint-Michel-Notre-Dame.blend']:
    assert (p/name).is_file() and ("'//"+name+"', False") in (p/'Controle-master.txt').read_text()
assert 'Validité des deux parcours True True' in (p/'Controle-master.txt').read_text()
assert 'Bibliothèques externes 0' in (p/'Controle-galerie.txt').read_text()
print('Master et bibliothèques présents. 2 688 poses, 107,16 m. 10 onglets, 20 passages, 30 références.')
images=list((p/'Rendus').glob('*.jpg'))
assert len(images)==31
for file in images:
    with Image.open(file) as im:
        im.verify()
        assert im.size==((480,270) if file.name.startswith('Film') else (944,590))
html=(p/'Parcours.html').read_text()
views=json.loads(html.split('const views=')[1].split(';\nconst byId')[0])
assert len(views)==21 and len(set(i['n'] for i in views))==21
for im in views:
    assert base64.b64decode(im['photo'].split(',')[1])==(p/'Rendus'/('Film-22-%03d.jpg'%im['n'])).read_bytes()
with fitz.open(p/'Carnet-galerie.pdf') as doc:
    assert len(doc)==6 and len(doc[4].get_images())==12
    for page in doc:
        assert len(page.get_text())>600 and '�' not in page.get_text()
        page.get_pixmap(matrix=fitz.Matrix(.4,.4))
print('31 rendus lisibles, 21 photos identiques dans le lecteur, 6 pages PDF rendues.')

