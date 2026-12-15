"""Vérifier la série réellement calculée, les résolutions et les poses finales."""
from pathlib import Path
from PIL import Image
import ast,csv,json,hashlib
from photometrie import R,analyser
from verifier_mouvement import mesurer

M=R/'mesures'
def lire(k):return json.loads((M/(k+'.json')).read_text())
def sha(f):
    with f.open('rb')as s:return hashlib.file_digest(s,'sha256').hexdigest()

def valider():
    for f in (R/'atelier').rglob('*.py'):ast.parse(f.read_text())
    for v in ['','-raccords','-tournage']:
        q=lire('sources-films'+v)
        assert sha(R/q['source'])==q['sha256']
    source=lire('poses-films')
    final=lire('poses-films-tournage')
    assert sha(R/'Traverse-Tournage.blend')==lire('reouverture')['empreinte']
    assert len(final)==13
    for k,rows in zip(('mouvement-final','coupes-finales'),mesurer(dict(**final,TR=lire('traversee')))):
        with (M/(k+'.csv')).open('w') as f:
            w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
            w.writeheader()
            w.writerows(rows)
    cadres={}
    for lot,n in [('avant',60),('apres',60),('details-avant',7),('details-apres',7),
            ('details',2),('nuit',3),('mouvement',6),('extraits-1080',4)]:
        fs=sorted((R/lot).glob('*.png'))
        assert len(fs)==n,(lot,len(fs))
        if lot not in ['nuit','details','extraits-1080']:
            q=analyser(lot)
            assert sum(z['magenta_pixels'] for z in q.values())==0
        for p in fs:
            with Image.open(p) as im:
                w,h=im.size
                im.verify()
            b=p.read_bytes()[24]
            if lot not in ('nuit','details'):
                v=json.loads(p.with_suffix('.json').read_text())
                if lot=='extraits-1080':
                    assert abs(w-368)<2 and abs(h-240)<2 and b==16
                else:assert v['taille']==[w,h]
                if 'image'in v and v['photo'][:2] in ('VM','SC'):
                    poses=source if 'avant'in lot else final
                    a=next(i for i in poses[v['photo'][:4]] if i['image']==v['image'])
                    for cle in ['eye','rotation','lens','expo','shift_y']:assert v[cle]==a[cle],(p,cle)
            cadres[lot+'/'+p.stem]=dict(taille=[w,h],bits=b,sha256=sha(p))
    (M/'epreuves.json').write_text(json.dumps(cadres,indent=1,ensure_ascii=False)+'\n')
    print('Épreuves vérifiées',len(cadres))
if __name__=='__main__':valider()
