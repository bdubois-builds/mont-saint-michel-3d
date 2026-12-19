"""Reprise dans un dossier neuf avec le module bpy et un périphérique OptiX."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import ciels

ATELIER=Path(__file__).resolve().parent
def lire(n):
    return json.loads((ATELIER/n).read_text())
def somme(f):
    with f.open('rb') as fd:
        return hashlib.file_digest(fd,'sha256').hexdigest()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('id', nargs='*', help='Identifiants des tirages, par exemple B03 C01.')
    parser.add_argument('--serie',action='store_true',help='Calculer tous les tirages.')
    parser.add_argument('--liste',action='store_true',help='Lister les caméras sans téléchargement ni rendu.')
    args=parser.parse_args()
    plans=lire('tirages.json')
    if args.liste:
        for d in plans:
            print(d['id'],d['light'],round(d['mm'],2),'mm',d['w'],'px',d['spp'],'échantillons maximum')
        return
    if bool(args.id)==args.serie:
        parser.error('Indiquer des identifiants ou choisir --serie.')
    table={d['id']:d for d in plans}
    if set(args.id)-table.keys() or len(set(args.id))!=len(args.id):
        parser.error('Identifiant inconnu ou répété. Voir --liste.')
    if not args.serie:plans=[table[k]for k in args.id]
    for d in plans:
        for suffixe in ('.jpg','.json'):
            f=Path('Photos',d['id']+suffixe)
            if f.exists() or f.is_symlink():raise FileExistsError(f)
    for f in ['Atlas/Scenes/Mont-V57.blend','Tournage/Traverse-Tournage.blend']:
        if not Path(f).is_file():parser.error('Exécuter telecharger.py depuis le dossier de travail.')
    index=Path('lumieres.json')
    if not index.exists():shutil.copyfile(ATELIER/index,index)
    if index.read_bytes()!=(ATELIER/index).read_bytes():raise ValueError('Autre configuration de lumière dans le dossier courant')
    import plateau
    hdr=lire('lumieres.json')
    for q in plans:
        nom=plateau.ambiances[q['light']][0]+'_puresky'
        f=ciels.lire(nom)
        if somme(f)!=hdr[nom]['sha256']:raise ValueError('Ciel différent de la série '+nom)
        plateau.tirer(q)
if __name__=='__main__':main()
