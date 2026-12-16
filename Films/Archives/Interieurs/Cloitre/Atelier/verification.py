"""Contrôle croisé de la visite, des plans et de l'édition."""
from pathlib import Path
import hashlib,csv,json,re,base64,math,fitz,openpyxl,subprocess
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
        assert t in s and 'Traceback' not in s and '0.65699' in s and '2.66757' in s
        if n=='visite':assert s.count('Passage devant le battant')==3 and s.count("Transmission du reflet ")==4
        if n=="visite":assert re.findall(r"Marches contrôlées (\d+)",s)[:4]==["20","18","14","14"]
        assert "0 types d’écarts" in s
        if n=='master':assert 'Ressources manquantes 0' in s and '31 scènes' in s
    poses=items('Trajectoire.csv')
    assert len(poses)==12000 and all(int(r['image'])==i for i,r in enumerate(poses,1))
    xyz=[[float(r[k+'_m']) for k in 'xyz'] for r in poses]
    lg=[sum(math.dist(a,b) for a,b in zip(xyz[:n],xyz[1:n])) for n in [1297,12000]]
    assert list(map(lambda v:round(v,2),lg))==[40.00,470.90]
    print('Caméra, distances en mètres',lg)
    for precedent,j in [('Refectoire',1296),('Hotes',3504),('Cryptes',5088),('Merveille',6912)]:
        ancien=items('../'+precedent+'/Trajectoire.csv')
        assert len(ancien)==12000-j
        for a,b in zip(ancien,poses[j:]):
            assert all(a[k]==b[k] for k in a if k!='image')
    assert len(P.camera)==12000 and len(P.plans)==7
    for pos,pt,r in zip(xyz,P.camera,poses):
        assert math.dist(pt[:3],pos)<.000011 and abs(pt[3]-float(r['rz_rad']))<.000006
    print('12000 positions sur sept plans. 10704 poses de la scène 26, 8496 poses de la scène 25, 6912 poses de la scène 24 et 5088 de la scène 23 conservées.')
    j=json.loads((p/'Passages.json').read_text())
    assert j['visite']['images']==len(poses) and j['visite']['duree_s']*24==len(poses)
    x=openpyxl.load_workbook(p/'Inventaire-3D.xlsx')
    assert x['Méthode']['B15'].value==digest(p/'Mont-Saint-Michel-Cloitre.blend')
    assert len(j['passages'])==20 and len({r['id'] for r in j['passages']})==20
    assert j['visite']['ordre'][0]['id']=='V05-06'
    assert next(a for a in j['passages'] if a['id']=='V05-06')['controle']['hauteurs']==[]
    for i,r in enumerate(j['passages'],5):
        assert [c.value for c in x['Passages'][i][:6]]==[r[k] for k in ['depart','arrivee','etat','description','suite','source']]
    assert len(items('References.csv'))==10 and x['Sources Cloître'].max_row==14
    for r in items('References.csv'):
        if r['Extrait']:assert digest(p/r['Extrait'])==r['SHA-256 extrait']
    print('Registre cohérent, 20 liaisons, 10 références et 8 photographies')
    html=(p/'Parcours.html').read_text()
    assert '%%' not in html
    script=html.split('<script>')[1].split('</script>')[0]
    subprocess.run(['node','--check','-'],input=script,text=True,check=True)
    vues=json.loads(re.search(r'const views=(\[.*\]);',html).group(1))
    assert len(vues)==105 and len(list((p/'Rendus').glob('*.jpg')))==17
    assert [v['id'] for v in vues]==list(P.galerie())
    assert all(v['metres']>u['metres'] for u,v in zip(vues,vues[1:]))
    assert [sum(v['src']==sr for v in vues) for sr in (27,26,25,24,23)]==[17,19,20,19,30]
    for v in vues:
        f=v['id'];img=P.image(f)
        assert base64.b64decode(v['image'].split(',')[1])==img.read_bytes()
        with Image.open(img) as im:
            if v['src']==27:assert im.size==((1024,576) if f in P.hautes else (576,324))
            im.verify()
        assert f'data-n="{f}"' in html and v['title']==P.galerie()[f][0]
        assert abs(P.camera[f-1][2]+70.35-v['altitude'])<=.00501
    print('Lecteur, légendes et 105 vues vérifiés. Répartition 17 + 19 + 20 + 19 + 30.')
    for name in ('Sources/H031.jpg','Comparaison-H031.jpg'):
        with Image.open(p/name) as im:assert im.size==(800,534)
        assert base64.b64encode((p/name).read_bytes()).decode() in html
    assert (p/'Comparaison-H031.jpg').read_bytes()==(p.parent/'Hotes/Comparaison-H031.jpg').read_bytes()
    print("Photographie H031 et calage des Hôtes conservés.")
    pdf=fitz.open(p/'Carnet-Cloitre.pdf')
    assert len(pdf)==9
    for page in pdf:
        for b in page.get_text('blocks'):
            if b[6]==0:assert page.rect.contains(fitz.Rect(*b[:4]))
    assert [len(page.get_links()) for page in pdf]==[3,0,4,0,1,0,4,0,2]
    print('Carnet de 9 pages et 14 liens vérifiés')
    plan=fitz.open(p/'Plan-et-coupes.pdf')
    assert len(plan)==2 and all(abs(page.rect.width*25.4/72-420)<.1 and abs(page.rect.height*25.4/72-297)<.1 for page in plan)
    import ezdxf
    dessins=list((p/'Plans').glob('*.dxf'))
    assert len(dessins)==3
    for f in dessins:
        doc=ezdxf.readfile(f)
        assert doc.units==ezdxf.units.M and len(doc.modelspace())>5 and not doc.audit().has_errors
    mesures=items('Plans/Mesures.csv')
    assert len(mesures)==22
    assert round(float(mesures[2]['Clair (m)']),2)==1.54 and round(float(mesures[12]['Clair (m)']),2)==2.78
    print('Deux feuilles A3, trois dessins DXF en mètres et tableau des 22 mesures vérifiés')
if __name__=='__main__':verifier()
