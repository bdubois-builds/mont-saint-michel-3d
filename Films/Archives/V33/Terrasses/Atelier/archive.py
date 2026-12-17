"""Archiver les sources, les vues, les preuves et le lot autonome de géométrie."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib
d=Path(__file__).resolve().parents[1]
nom='Terrasses-V33-Atelier.zip'
def sha(p):
    with p.open('rb')as s:return hashlib.file_digest(s,'sha256').hexdigest()
def ecrire(out):
    liste=sorted(p for p in d.rglob('*') if p.is_file() and 'Calcul' not in p.parts and '__pycache__' not in p.parts and p.name not in ['Terrasses.blend','Mont-V33.blend','SHA256SUMS'] and not p.suffix.endswith('blend1'))
    (d/'SHA256SUMS').write_text(''.join(sha(p)+'  '+str(p.relative_to(d))+'\n' for p in liste))
    with ZipFile(out,'w',compression=ZIP_DEFLATED,compresslevel=5)as z:
        for p in liste+[d/'SHA256SUMS']:z.write(p,p.relative_to(d.parent))
    with ZipFile(out)as z:
        assert z.testzip() is None
        for p in liste+[d/'SHA256SUMS']:
            with z.open(str(p.relative_to(d.parent)))as flux:
                assert hashlib.file_digest(flux,'sha256').hexdigest()==sha(p)
    print(len(liste)+1,'fichiers vérifiés')
if __name__=='__main__':
    f=d.parent/nom;ecrire(f)
    f.with_suffix('.zip.sha256').write_text(sha(f)+'  '+f.name+'\n')
