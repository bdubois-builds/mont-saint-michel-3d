"""Vérifier les neuf bibliothèques existantes en lecture seule et hors connexion."""
from pathlib import Path
import argparse,hashlib,json
p=Path(__file__).resolve().parent
def sha(f):
    with f.open("rb") as s:
        a=hashlib.sha256()
        for b in iter(lambda:s.read(2**20),b""):a.update(b)
    return a.hexdigest()
def verifier(d):
    li=json.loads((p/'Bibliotheques.json').read_text())
    ok=True
    for name,digest in li.items():
        f=d/name
        test=f.is_file() and sha(f)==digest
        print('OK' if test else 'Absent ou différent',name)
        ok=ok and test
    if not ok:raise SystemExit("Les bibliothèques attendues sont listées dans Bibliotheques.json.")
    print(len(li),'bibliothèques conformes.')
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--racine',type=Path,default=p.parent)
    verifier(ap.parse_args().racine)
