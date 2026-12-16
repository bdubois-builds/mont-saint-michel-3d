"""Vérifie les registres, les vues distribuées et l’intégrité des livrables du dossier Merveille."""
import csv,json,hashlib,base64,re
from pathlib import Path
from math import dist
import fitz
from PIL import Image
import openpyxl
p=Path(__file__).resolve().parents[1]
def digest(f):
    with f.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
def items(n):
    with (p/n).open('r',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def verifier():
    for f in (p/'Atelier').glob('*.py'):compile(f.read_text(),str(f),'exec')
    for n,t in [('master','Validité des deux parcours True True'),('visite','Visite autonome validée'),('structure','Structure validée')]:
        assert t in (p/f'Controle-{n}.txt').read_text()
    poses=items('Trajectoire.csv')
    assert len(poses)==5088 and all(int(r['image'])==i for i,r in enumerate(poses,1))
    xyz=[[float(r[k+'_m']) for k in 'xyz'] for r in poses]
    lg=sum(dist(a,b) for a,b in zip(xyz,xyz[1:]))
    print(len(poses),'positions, longueur',round(lg,2))
    j=json.loads((p/'Passages.json').read_text())
    assert j['visite']['images']==len(poses) and j['visite']['duree_s']*24==len(poses)
    x=openpyxl.load_workbook(p/'Inventaire-3D.xlsx')
    assert x['Méthode']['B15'].value==digest(p/'Mont-Saint-Michel-Merveille.blend')
    assert len(j['passages'])==20 and len({r['id'] for r in j['passages']})==20
    for i,r in enumerate(j['passages'],5):
        assert [c.value for c in x['Passages'][i][:6]]==[r[k] for k in ['depart','arrivee','etat','description','suite','source']]
    assert len(items('References.csv'))==12 and x['Sources Merveille'].max_row==16
    print('Registre cohérent, 20 passages et 12 références')
    html=(p/'Parcours.html').read_text()
    vues=json.loads(re.search(r'const views=(\[.*\]);',html).group(1))
    assert len(vues)==len(list((p/'Rendus').glob('*.jpg')))==30
    for v in vues:
        i=v['n'];f=p/'Rendus'/f'Film-23-{i}.jpg'
        assert f.read_bytes()==base64.b64decode(v['photo'].split(',')[1])
        with Image.open(f) as im:
            assert im.size==((1056,594) if i in [2032,2528,3088,4152] else (560,315))
            im.verify()
        assert abs(v['z']-xyz[i-1][2]-70.35)<.0051 and 0<v['x']<365 and 0<v['y']<505
    with fitz.open(p/'Carnet-Merveille.pdf') as pdf:
        assert len(pdf)==7 and len(pdf[1].get_links())==4
        assert ('%.2f m'%lg).replace('.',',') in pdf[0].get_text()
        for page in pdf:
            assert all(page.rect.contains(fitz.Rect(*b[:4])) for b in page.get_text('blocks'))
    print('Lecteur autonome, 30 vues intégrées. Carnet de 7 pages.')
if __name__=='__main__':verifier()
