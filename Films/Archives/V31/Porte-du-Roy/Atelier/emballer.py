"""Livraison des documents et de l'extension, sans dupliquer les deux grandes scènes."""
from pathlib import Path
import hashlib,zipfile,io
D=Path(__file__).resolve().parents[1]
def sha(f):
    with f.open('rb')as s:
        h=hashlib.sha256()
        for bloc in iter(lambda:s.read(2**20),b''):h.update(bloc)
    return h.hexdigest()
def enregistrer(liste,f):
    f.write_text(''.join(sha(p)+'  '+str(p.relative_to(f.parent if f.name.endswith('.zip.sha256')else D))+'\n' for p in liste))
scenes=[D/'Scenes'/n for n in ['Descente.blend','Mont-V31.blend']]
enregistrer(scenes,D/'Scenes/SCENES.sha256')
def fichiers():
    return sorted(p for p in D.rglob('*')if (p.is_file() and not p.is_symlink() and p not in scenes and 'Calcul' not in p.parts and '__pycache__' not in p.parts and p.name!='SHA256SUMS' and not p.name.startswith('.')))
f=fichiers()
assert len(list((D/'Etudes/Photos').glob('*.jpg')))==22
enregistrer(f,D/'SHA256SUMS')
z=D.parent/'Porte-du-Roy-V31-Atelier.zip'
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED,compresslevel=6)as a:
    for p in sorted(f+[D/'SHA256SUMS']):a.write(p,p.relative_to(D.parent))
with zipfile.ZipFile(z)as a:
    assert a.testzip() is None and len(a.namelist())==len(f)+1
    for line in a.read('Porte-du-Roy/SHA256SUMS').decode().splitlines():
        h,n=line.split('  ',1);assert hashlib.sha256(a.read('Porte-du-Roy/'+n)).hexdigest()==h,n
enregistrer([z],z.with_suffix('.zip.sha256'))
print('Archive vérifiée',len(f)+1,z.stat().st_size)
