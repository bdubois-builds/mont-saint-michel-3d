"""Contrôle de l'édition et des fichiers distribués. À exécuter après les deux contrôles Blender."""
from pathlib import Path
import hashlib,csv,json,re,base64,math,fitz,openpyxl,zipfile,subprocess
from PIL import Image
import points as P
p=P.R
def digest(f):
    with f.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
def items(n):
    with (p/n).open('r',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def verifier():
    for f in (p/'Atelier').glob('*.py'):compile(f.read_text(),str(f),'exec')
    for n,t in [('master','Validité des deux parcours True True'),('visite','Visite autonome validée')]:
        s=(p/f'Controle-{n}.txt').read_text()
        assert t in s and 'Traceback' not in s and '0.297859' in s
    poses=items('Trajectoire.csv')
    assert len(poses)==6912 and all(int(r['image'])==i for i,r in enumerate(poses,1))
    xyz=[[float(r[k+'_m']) for k in 'xyz'] for r in poses]
    lg=sum(math.dist(a,b) for a,b in zip(xyz,xyz[1:]))
    print(len(poses),'images, longueur',round(lg,2),'m')
    assert round(lg,2)==266.04
    ancien=items('../Merveille/Trajectoire.csv')
    assert len(ancien)==5088
    for a,b in zip(ancien,poses[1824:]):
        assert all(a[k]==b[k] for k in a if k!='image')
    assert len(P.camera)==1825
    gamma=float(poses[0]['rz_rad'])-P.camera[0][3]
    for pos,pt in zip(xyz,P.camera):
        dx=pt[0]-P.camera[0][0];dy=pt[1]-P.camera[0][1]
        cible=[xyz[0][0]+math.cos(gamma)*dx-math.sin(gamma)*dy,
                xyz[0][1]+math.sin(gamma)*dx+math.cos(gamma)*dy,pt[2]+.70]
        assert math.dist(cible,pos)<.001
    print('Plan et film concordants, 5 088 poses antérieures identiques')
    j=json.loads((p/'Passages.json').read_text())
    assert j['visite']['images']==len(poses) and j['visite']['duree_s']*24==len(poses)
    x=openpyxl.load_workbook(p/'Inventaire-3D.xlsx')
    assert x['Méthode']['B15'].value==digest(p/'Mont-Saint-Michel-Cryptes.blend')
    assert len(j['passages'])==20 and len({r['id'] for r in j['passages']})==20
    for i,r in enumerate(j['passages'],5):
        assert [c.value for c in x['Passages'][i][:6]]==[r[k] for k in ['depart','arrivee','etat','description','suite','source']]
    assert len(items('References.csv'))==5 and x['Sources Cryptes'].max_row==9
    for r in items('References.csv'):
        if r['Extrait']:assert digest(p/r['Extrait'])==r['SHA-256 extrait']
    print('Registre cohérent, 20 liaisons, 5 références et 2 extraits')
    html=(p/'Parcours.html').read_text()
    script=html.split('<script>')[1].split('</script>')[0]
    subprocess.run(['node','--check','-'],input=script,text=True,check=True)
    vues=json.loads(re.search(r'const views=(\[.*\]);',html).group(1))
    assert len(vues)==len(list((p/'Rendus').glob('*.jpg')))==20
    for v in vues:
        f=v['id'];img=P.image(f)
        assert base64.b64decode(v['image'].split(',')[1])==img.read_bytes()
        with Image.open(img) as im:
            assert im.size==((1024,576) if f in (136,391,846,1322) else (576,324))
            im.verify()
        assert f'data-n="{f}"' in html and v['title']==P.photos[f][1]
    print('Lecteur et 20 vues autonomes vérifiés')
    pdf=fitz.open(p/'Carnet-Cryptes.pdf')
    assert len(pdf)==8
    for page in pdf:
        for b in page.get_text('blocks'):
            if b[6]==0:assert page.rect.contains(fitz.Rect(*b[:4]))
    assert len(pdf[2].get_links())==2
    print('Carnet de 8 pages et 2 liens documentaires vérifiés')
if __name__=='__main__':verifier()
