"""Contrôle croisé de la visite, des plans et de l'édition."""
from pathlib import Path
import hashlib,csv,json,re,base64,math,fitz,openpyxl,subprocess,statistics
from PIL import Image
import points as P
p=P.R
def digest(f):
    with f.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
def items(n):
    with (p/n).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def verifier():
    for f in (p/'Atelier').glob('*.py'):compile(f.read_text(),str(f),'exec')
    for n,t in [('master','Validité des deux parcours True True'),('visite','Visite autonome validée')]:
        s=(p/f'Controle-{n}.txt').read_text()
        assert t in s and 'Traceback' not in s and '0.296928' in s
        if n=='visite':assert s.count('Passage devant le battant')==3 and s.count("Transmission ")==2
        if n=='master':assert 'Ressources manquantes 0' in s and '29 scènes' in s
    poses=items('Trajectoire.csv')
    assert len(poses)==8496 and all(int(r['image'])==i for i,r in enumerate(poses,1))
    xyz=[[float(r[k+'_m']) for k in 'xyz'] for r in poses]
    lg=[sum(math.dist(a,b) for a,b in zip(xyz[:n],xyz[1:n])) for n in [1585,8496]]
    assert list(map(lambda v:round(v,2),lg))==[74.1,340.15]
    print('Caméra, distances en mètres',lg)
    for precedent,j in [('Cryptes',1584),('Merveille',3408)]:
        ancien=items('../'+precedent+'/Trajectoire.csv')
        assert len(ancien)==8496-j
        for a,b in zip(ancien,poses[j:]):
            assert all(a[k]==b[k] for k in a if k!='image')
    assert len(P.camera)==8496 and len(P.plans)==5
    for pos,pt,r in zip(xyz,P.camera,poses):
        assert math.dist(pt[:3],pos)<.000011 and abs(pt[3]-float(r['rz_rad']))<.000006
    print('8496 positions sur cinq plans. 6912 poses de la scène 24 et 5088 de la scène 23 conservées.')
    j=json.loads((p/'Passages.json').read_text())
    assert j['visite']['images']==len(poses) and j['visite']['duree_s']*24==len(poses)
    x=openpyxl.load_workbook(p/'Inventaire-3D.xlsx')
    assert x['Méthode']['B15'].value==digest(p/'Mont-Saint-Michel-Hotes.blend')
    assert len(j['passages'])==20 and len({r['id'] for r in j['passages']})==20
    assert j['visite']['ordre'][0]['id']=='V07-08'
    for i,r in enumerate(j['passages'],5):
        assert [c.value for c in x['Passages'][i][:6]]==[r[k] for k in ['depart','arrivee','etat','description','suite','source']]
    assert len(items('References.csv'))==8 and x['Sources Hôtes'].max_row==12
    for r in items('References.csv'):
        if r['Extrait']:assert digest(p/r['Extrait'])==r['SHA-256 extrait']
    print('Registre cohérent, 20 liaisons, 8 références, 2 extraits de plans et 2 photographies')
    html=(p/'Parcours.html').read_text()
    assert '%%' not in html
    script=html.split('<script>')[1].split('</script>')[0]
    subprocess.run(['node','--check','-'],input=script,text=True,check=True)
    vues=json.loads(re.search(r'const views=(\[.*\]);',html).group(1))
    assert len(vues)==70 and len(list((p/'Rendus').glob('*.jpg')))==21
    assert [v['id'] for v in vues]==list(P.galerie())
    assert all(v['metres']>u['metres'] for u,v in zip(vues,vues[1:]))
    assert [sum(v['src']==sr for v in vues) for sr in (25,24,23)]==[21,19,30]
    for v in vues:
        f=v['id'];img=P.image(f)
        assert base64.b64decode(v['image'].split(',')[1])==img.read_bytes()
        with Image.open(img) as im:
            if v['src']==25:assert im.size==((1024,576) if f in P.hautes else (576,324))
            im.verify()
        assert f'data-n="{f}"' in html and v['title']==P.galerie()[f][0]
        assert abs(P.camera[f-1][2]+70.35-v['altitude'])<=.00501
    print('Lecteur, légendes et 70 vues vérifiés. Répartition 21 + 19 + 30.')
    for name in ('Sources/H031.jpg','Comparaison-H031.jpg'):
        with Image.open(p/name) as im:assert im.size==(800,534)
        assert base64.b64encode((p/name).read_bytes()).decode() in html
    err=[float(a['Résidu (px)']) for a in items('Calage-H031.csv')]
    assert len(err)==18 and 17.4<statistics.median(err)<17.45
    print('Comparaison des portes. Résidu médian %.2f px, maximum %.2f px.'%(statistics.median(err),max(err)))
    pdf=fitz.open(p/'Carnet-Hotes.pdf')
    assert len(pdf)==9
    for page in pdf:
        for b in page.get_text('blocks'):
            if b[6]==0:assert page.rect.contains(fitz.Rect(*b[:4]))
    assert len(pdf[2].get_links())==2 and len(pdf[3].get_links())==3
    print('Carnet de 9 pages et 5 liens documentaires vérifiés')
if __name__=='__main__':verifier()
