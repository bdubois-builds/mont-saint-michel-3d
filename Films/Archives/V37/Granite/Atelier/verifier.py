"""Contrôle local des fichiers extraits avec Python 3.9 ou ultérieur."""
from pathlib import Path
import argparse,hashlib,json,subprocess,sys
d=Path(__file__).resolve().parents[1]
def verifier():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--decoder',action='store_true',help='Décoder aussi les 240 images avec FFmpeg')
    opt=parser.parse_args()
    fichiers={}
    for ligne in (d/'SHA256SUMS').read_text(encoding='utf-8').splitlines():
        h,nom=ligne.split('  ',1)
        p=(d/nom).resolve()
        if not p.is_relative_to(d) or nom in fichiers or not p.is_file():
            raise ValueError('Fichier absent ou chemin incorrect '+nom)
        v=hashlib.sha256()
        with p.open('rb')as f:
            for bloc in iter(lambda:f.read(1024**2),b''):v.update(bloc)
        if h!=v.hexdigest():raise ValueError('Empreinte incorrecte pour '+nom)
        fichiers[nom]=h
    meta=json.loads((d/'Mesures'/'film.json').read_text(encoding='utf-8'))
    if fichiers.get('Chevet-4K.mp4')!=meta['sha256'] or meta['images_verifiees']!=240:raise ValueError('Le film diffère du montage validé')
    print(len(fichiers),'fichiers conformes aux empreintes SHA-256')
    if opt.decoder:
        attendu=json.loads((d/'Mesures'/'decodage.json').read_text(encoding='utf-8'))
        lignes=subprocess.check_output(['ffmpeg','-v','error','-nostdin','-xerror','-threads','4','-i',str(d/'Chevet-4K.mp4'),'-map','0:v','-f','framemd5','-'],text=True)
        obtenu=[ligne.split(',')[-1].strip()for ligne in lignes.splitlines()if not ligne.startswith('#')]
        if len(obtenu)!=240 or attendu!=obtenu:raise ValueError('Décodage différent de la référence')
        print('240 images conformes après décodage')
if __name__=='__main__':
    try:verifier()
    except (ValueError,OSError,subprocess.CalledProcessError)as e:sys.exit(str(e))
