"""Vérifier la géométrie publiée, les images, les plans et la saisie sur une fiche jetable."""
from dessins import *
from depouiller import lire,rapport
from hashlib import sha256
from PIL import Image
import fitz,ezdxf,io
def controle_final():
    assert len(cam)==1008 and len(mes)==10
    assert min(float(t['Rayon']) for t in cam)==trajet['total']['rayon'][0]>.30
    assert min(float(t['Hauteur']) for t in cam)==trajet['total']['hauteur'][0]>1.95
    assert all(abs(float(t['Limite_nord'])-float(t['Limite_sud'])-float(t['Largeur_1m']))<.0002 for t in mes)
    for k,m in cp.items():
        f=ezdxf.readfile(D/'Plans'/(k+'.dxf'));assert f.units==6 and not f.audit().errors
        geos=[e for e in f.modelspace() if e.dxf.layer in ('PM','TC','MV')]
        assert len(geos)==len(list(traits(k)))
        for g,(n,t) in zip(geos,traits(k)):
            assert g.dxf.layer==n and all(math.dist(p,q)<1e-7 for p,q in zip(g.get_points('xy'),t,strict=True))
    with fitz.open(D/'Raccord-Trente-Cierges.pdf') as pdf:
        assert len(pdf)==7
        for p in pdf:
            assert abs(p.rect.width-420*72/25.4)<.01
            assert all(p.rect.contains(fitz.Rect(b[:4])) for b in p.get_text('blocks') if b[6]==0)
    file=D/'Fiche-de-releve.pdf'
    valeurs=lire(file)
    assert len(valeurs)==11 and not rapport(valeurs)
    with fitz.open(file) as pdf:
        p=pdf[0]
        for f in p.widgets():
            if f.field_name in ('porte_mes','sud_mes','nord_mes','CH_mes'):
                f.field_value=dict(porte_mes='1,112',sud_mes='2,733',nord_mes='3,189',CH_mes='-0,05')[f.field_name]
                f.update()
        check=rapport(lire(io.BytesIO(pdf.tobytes())))
        assert len(check)==4 and check[-1][-1]==-.05 and max(abs(r[-1]) for r in check[:-1])<=.0005
    for ref in liste('Sources'):
        assert ref['SHA-256 du JPEG fourni']==sha256((D/'Sources'/(ref['Repère']+'.jpg')).read_bytes()).hexdigest()
    jpegs=sorted((D/'Rendus').glob('*.jpg'));assert len(jpegs)==12
    for f in jpegs:
        with Image.open(f) as im:
            assert im.width*9==im.height*16
            im.verify()
    for name in ['Traversee','Coupe-D']:
        assert (D/(name+'.blend')).stat().st_size>1000000
    print('Conforme. Deux scènes Blender, 12 vues, 10 DXF en mètres, 1 008 positions, 7 planches A3, 37 champs et 6 sources.')
if __name__=='__main__':controle_final()
