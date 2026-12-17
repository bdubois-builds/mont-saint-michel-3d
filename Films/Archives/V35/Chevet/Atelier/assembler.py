"""Appliquer à une copie de Mont-V33, sans remplacer le film."""
from ameliorer import *
import hashlib
source=Path(sys.argv[1]).resolve()
dest=Path(sys.argv[2]).resolve()
assert dest!=source and not dest.exists()
with source.open('rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()=='0e12faf3af208292320dab32fac4931af06eca8d32498d9baee73b17f9bf2f91'
s=ouvrir(source)
cadre=s.frame_current
s.frame_set(398)
q=appliquer(s)
assert appliquer(s)==q
ecrire(D/'Mesures/tailles.json',q)
s.frame_set(cadre)
bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
print('Ecrit',dest,dest.stat().st_size,flush=True)
