"""Distribuer l’atelier et ses preuves indépendamment des scènes de tournage."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib
d=Path(__file__).resolve().parents[1]
f=d.parent/'Jardins-de-rue-V32-Atelier.zip'
def sha(p):
    with p.open('rb')as s:return hashlib.file_digest(s,'sha256').hexdigest()
liste=sorted(p for p in d.rglob('*') if p.is_file() and 'Calcul' not in p.parts and '__pycache__' not in p.parts and p.name not in ['Jardins.blend','Mont-V32.blend','SHA256SUMS'] and not p.suffix.endswith('blend1'))
(d/'SHA256SUMS').write_text(''.join(sha(p)+'  '+str(p.relative_to(d))+'\n' for p in liste))
with ZipFile(f,'w',compression=ZIP_DEFLATED,compresslevel=5)as z:
    for p in liste+[d/'SHA256SUMS']:
        z.write(p,p.relative_to(d.parent))
with ZipFile(f)as z:
    assert z.testzip() is None
    assert all(hashlib.sha256(z.read(str(p.relative_to(d.parent)))).hexdigest()==sha(p) for p in liste)
assert f.stat().st_size<100*1024*1024
f.with_suffix('.zip.sha256').write_text(sha(f)+'  '+f.name+'\n')
print(len(liste)+1,'fichiers vérifiés',f.stat().st_size)
