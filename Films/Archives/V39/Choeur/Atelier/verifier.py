"""Vérifier les vues du chevet et les paramètres des deux prises. Python et Pillow."""
from pathlib import Path
from PIL import Image
import hashlib,json
d=Path(__file__).resolve().parents[1]
def entree(nom):return json.loads((d/'Mesures'/(nom+'.json')).read_text(encoding='utf-8'))
def sha(path):
    with path.open('rb')as f:
        h=hashlib.sha256()
        for q in iter(lambda:f.read(1048576),b''):h.update(q)
    return h.hexdigest()
def verifier():
    q=entree('master')
    assert q['reprises']==entree('Finition-objets')
    assert q['master']==json.loads((d/'index.json').read_text())['Mont-V39.blend'][0]
    assert q['controle_soleil_masque_actif_masque']==[0.,1.,0.]
    assert len(q['reprises']['emplacements'])==22
    assert q['reprises']['terrasse']['aire_nette']==q['reprises']['terrasse']['surface_traitee']
    angles=json.loads((d/'Atelier/angles.json').read_text())
    for n in angles:
        reg=[]
        for etat in ['Avant','Finition']:
            nom=etat+'-'+n
            param=entree(nom)
            f=d/'Images'/(nom+'.jpg')
            with Image.open(f) as im:
                assert list(im.size)==param['taille']
                assert sorted(im.size)==[2160,3840] and im.mode=='RGB'
                im.load()
            assert sha(f)==param.pop('sha256')
            assert param['source']==q['origine'] and {k:[t[0],round(t[1],5),t[2]] for k,t in param['soleils'].items()}==q['soleils']
            assert param['vue']==n and param['echantillons']==36
            param.pop('temps')
            reg.append(param)
        assert reg[0]==reg[1],n
        print(n,'· même caméra, même ciel, mêmes soleils, même exposition')
    f=d/'SHA256SUMS'
    if f.is_file():
        for ligne in f.read_text(encoding='utf-8').splitlines():
            h,n=ligne.split('  ',1);path=(d/n).resolve()
            assert d in path.parents and path.is_file() and sha(path)==h,n
        print('Contenu de l’archive vérifié')
if __name__=='__main__':verifier()
