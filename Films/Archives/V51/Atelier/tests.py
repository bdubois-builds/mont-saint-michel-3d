from pathlib import Path
import hashlib,json,csv,re
import numpy as np
from PIL import Image
from html.parser import HTMLParser

if __name__=='__main__':
    for f in Path("Atelier").glob("*.py"):
        compile(f.read_text(),str(f),'exec')
    for f in Path("Mesures").glob("*.json"):
        assert '/workspace' not in f.read_text(),f
        json.loads(f.read_text())
    def l(n):return json.load(open("Mesures/"+n+".json"))
    v=l('construction')
    assert v['objets']==6796
    assert sum(x[-1] for x in v['objets_ajoutes'])==18429
    s=list(csv.DictReader(open('Mesures/volumes.csv')))
    assert sum(int(r['triangles'])for r in s)==477024
    assert sum(int(r['pièces'])for r in s)==18429 and len(s)==22
    assert all(float(r['volume_min_m3'])>0 for r in s)
    assert len(l('transformations'))==71
    assert sum(z['ciel'] for z in l('ecarts')['zones'].values())==0
    assert len(list(csv.DictReader(open('Mesures/points.csv'))))==4533
    assert l('extrait')['premier_objet_identique']==450
    assert len(l('photos'))==7
    assert l('controle')['positions']==2304 and l('controle')['positions_visite']==722
    for n in ('avant-sud3.jpg','apres-sud3.jpg'):
        with Image.open(n)as im:assert im.size==(2336,1280)
    class Verifier(HTMLParser):
        def handle_starttag(self,tag,attrs):
            p=dict(attrs).get('href')
            if p and not p.startswith("http"):assert Path(p).exists(),p
    v=Verifier()
    v.feed(Path("Comparer.html").read_text())
    u=Path("Images")
    assert len(list(u.glob('V50-*.jpg')))==len(list(u.glob('V51-*.jpg')))==11
    for f in u.glob('V51-*.jpg'):
        a,b=[np.array(Image.open(g),dtype=float) for g in (f,Path(str(f).replace('V51-','V50-')))]
        assert a.shape==b.shape==(672,1120,3)
        assert np.std(a)>12 and np.std(b)>12 and np.mean(abs(a-b))>.75, f
    extra={'Grand-Oratoire':(2240,1344),'Grand-Gaultier':(1800,1350),'Etude-Gaultier':(900,675),'Extrait-Gaultier':(900,675)}
    for k,size in extra.items():
        with Image.open(u/(k+'.jpg')) as a:
            assert a.size==size
            a.verify()
    print('11 paires et 4 vues complémentaires. Géométrie, données et liens locaux vérifiés.')

