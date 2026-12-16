"""Reconstituer le dossier de la variante Blender et son manifeste."""
from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile,ZIP_DEFLATED
D=Path(__file__).resolve().parents[1]
def somme(f): return sha256(f.read_bytes()).hexdigest()
def archiver():
    fs=[f for q in ('Atelier','Documents','Plans','Rendus') for f in (D/q).rglob('*') if f.is_file() and '__pycache__' not in f.parts and f.suffix in ('.py','.md','.json','.png','.jpg','.csv','.dxf')]
    fs.extend(D/n for n in (
        'Voutes-Transept.pdf','Comparer.html','Mont-Saint-Michel-Voutes.blend','LIRE-MOI.md','Credits-modele.md','DROITS.md','GPL-3.0.txt','Licences-modele.md','restaurer_visite.py','verifier_liens.py',
        'Bibliotheques.json','Controle.json','Coupes.json','Grilles.json','Livraison.json','Relecture.json','Section.json',
        'Escalier-master.csv','Escalier-visite.csv','Seuils.csv','Sondages.csv','Trajet-24-master.csv','Trajet-24-visite.csv','Trajet-28-master.csv','Trajet-28-visite.csv','Visees-24.csv','Visees-28.csv'))
    manifeste=D/'SHA256SUMS'
    manifeste.write_bytes(''.join(somme(f)+'  '+f.relative_to(D).as_posix()+'\n' for f in sorted(fs)).encode())
    out=D.parent/'Voutes-Transept-Atelier.zip'
    with ZipFile(out,'w',compression=ZIP_DEFLATED,compresslevel=6) as z:
        for f in sorted(fs+[manifeste]):z.write(f,'Voutes-Transept/'+f.relative_to(D).as_posix())
    with ZipFile(out) as z:
        assert not z.testzip()
        for f in fs:assert f.read_bytes()==z.read('Voutes-Transept/'+f.relative_to(D).as_posix())
        print('Archive',len(z.namelist()),out.stat().st_size)
    Path(str(out)+'.sha256').write_text(somme(out)+'  '+out.name+'\n',encoding='utf8')
if __name__=='__main__':archiver()
