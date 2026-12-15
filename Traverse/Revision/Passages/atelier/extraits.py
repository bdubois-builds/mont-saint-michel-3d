"""Extraire les six arrêts sur image de la projection originale, sans le son."""
from pathlib import Path
import hashlib
import tempfile
import subprocess
import sys

commit='8be29f87518c5dc5c0ba16e0c24473f35b952f63'
source='Films/Archives/V18/Projection-V18.mp4'
empreinte='6cd45284c3b044ad914c3c260bbfe65e554286fbdc6c2ad9d251f0331fd970ba'
indices=(1279,1300,1339,1368,1379,1417)  # depuis zéro, à 24 images par seconde
def extraire(depot,destination):
    destination.mkdir(exist_ok=True,parents=True)
    film=subprocess.check_output(['git','-C',str(depot),'show',commit+':'+source])
    if hashlib.sha256(film).hexdigest()!=empreinte:
        raise ValueError('Le fichier vidéo ne correspond pas à la projection V18.')
    filtre='select='+'+'.join(f'eq(n\\,{i})' for i in indices)
    with tempfile.TemporaryDirectory() as d:
        f=Path(d)/'film.mp4'
        f.write_bytes(film)
        subprocess.run(['ffmpeg','-loglevel','error','-threads','2','-i',str(f),'-an','-vf',filtre,
                        '-fps_mode','vfr','-frames:v','6','-q:v','2',str(Path(d)/'%d.jpg')],check=True)
        for j,i in enumerate(indices,1):
            image=(Path(d)/f'{j}.jpg').read_bytes()
            (destination/f'ref{i}.jpg').write_bytes(image)
    credits=subprocess.check_output(['git','-C',str(depot),'show',commit+':'+str(Path(source).with_name('Credits.md'))])
    (destination/'Credits-V18.md').write_bytes(credits)

if __name__=='__main__':
    if len(sys.argv)!=3:
        raise SystemExit('python extraits.py <dépôt local> <dossier de sortie>')
    extraire(Path(sys.argv[1]),Path(sys.argv[2]))
