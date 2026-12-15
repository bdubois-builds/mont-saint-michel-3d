"""Compiler la galerie autonome à partir des PNG de Cycles et des photographies créditées."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
from struct import unpack


def compiler(dossier, references, sortie, partiel=False):
    def lire(path):
        return json.loads(path.read_text(encoding='utf-8'))

    images = {}
    def inclure(path):
        contenu=path.read_bytes()
        code=hashlib.sha256(contenu).hexdigest()
        if code not in images:
            mime='png' if contenu.startswith(b'\x89PNG') else 'jpeg'
            images[code]='data:image/'+mime+';base64,'+base64.b64encode(contenu).decode('ascii')
        return code

    def controle(path, meta):
        with path.open('rb') as f:
            sig=f.read(24)
        assert sig[:8]==b'\x89PNG\r\n\x1a\n'
        assert list(unpack('>II',sig[16:]))==meta['taille'], path
        return inclure(path)

    epreuves=[]
    for nom, notice in lire(dossier/'legendes.json').items():
        base=[dossier/d/nom for d in ('avant','apres')]
        if partiel and not all(x.with_suffix('.json').exists() for x in base):
            continue
        avant, apres=[lire(x.with_suffix('.json')) for x in base]
        for cle in avant:
            a,b=avant[cle],apres[cle]
            if cle in ('position','rotation','decalage'):
                assert max(abs(i-j) for i,j in zip(a,b))<1e-5,(nom,cle,a,b)
            else:
                assert a==b,(nom,cle,a,b)
        if 'photo' in notice:
            photo=notice['photo']
            chemin=references/photo['path']
            assert inclure(chemin)==photo['sha256'],chemin
        a,b=[controle(x.with_suffix('.png'),apres) for x in base]
        epreuves.append(dict(id=nom,avant=a,apres=b,meta=apres,**notice))
    assert epreuves
    def serialiser(obj):
        return json.dumps(obj,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
    html=Path(__file__).with_name('galerie.html').read_text(encoding='utf-8')
    html=html.replace('__EPREUVES__',serialiser(epreuves)).replace('__IMAGES__',serialiser(images))
    sortie.write_text(html,encoding='utf-8')
    print(len(epreuves),'paires vérifiées,',sum('photo' in x for x in epreuves),'rapprochements,',
          len(images),'images distinctes,',sortie.stat().st_size,'octets')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('dossier',type=Path,help='Dossier contenant avant/, apres/ et legendes.json')
    cli.add_argument('references',type=Path,help='Racine contenant Traverse/References et externes/')
    cli.add_argument('sortie',type=Path)
    cli.add_argument('--partiel',action='store_true')
    compiler(**vars(cli.parse_args()))
