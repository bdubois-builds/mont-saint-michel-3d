"""Version de visionnage et variante longue. Garder les deux prises à part pour le montage."""
import sys,json,subprocess as sp,hashlib
from pathlib import Path
from tempfile import TemporaryDirectory

def ff(*args):
    sp.run(['ffmpeg','-nostdin','-v','error','-xerror','-n',*map(str,args)],check=True)
def informations(f):
    a=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(f)]))['streams']
    assert len(a)==1
    return a[0]
def verif(f,n,codec='h264'):
    info=informations(f)
    assert info['codec_name']==codec and info['avg_frame_rate']=='24/1' and int(info['nb_frames'])==n and abs(float(info['duration'])-n/24)<.00002,f
    assert info['color_space']=='bt709'
    print('Vérifié',f,n,'images',Path(f).stat().st_size,flush=True)
def mentions(t):
    return ['-movflags','+faststart','-metadata','title=Mont-Saint-Michel | '+t,
            '-metadata','artist=Projet Mont-Saint-Michel 3D, bdubois-builds',
            '-metadata','comment=Maquette remaniée. Drones-Center / CMN, CC BY 4.0. IGN, Licence Ouverte. © contributeurs OpenStreetMap, ODbL. Poly Haven. Crédits et sources dans le dossier de montage.',
            '-metadata','copyright=CC BY 4.0 dans la limite des droits détenus.']
def verre(rep,ref,cry):
    verif(ref,360,'hevc')
    verif(cry,240,'hevc')
    f=rep/'Mont-Saint-Michel-V21-Decouverte.mp4'
    ff('-threads','3','-i',ref,'-threads','3','-i',cry,'-filter_complex_threads','3','-filter_complex',
       '[0:v][1:v]concat=n=2:v=1:a=0,scale=1920:804:flags=lanczos+accurate_rnd,setsar=1,format=yuv420p[film]',
       '-map','[film]','-an','-r','24','-video_track_timescale','12288','-c:v','libx264','-preset','fast',
       '-crf','16','-maxrate','6600k','-bufsize','9200k','-g','48','-force_key_frames','6,10,15,20',
       '-threads','4','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',
       *mentions('Le réfectoire et la crypte des Gros Piliers'),f)
    verif(f,600)
    return f
def joindre(rep,original,plans):
    verif(original,2520)
    verif(plans,600)
    # Les deux fichiers ont deux images de délai de décodage. Les sorties
    # ffconcat se règlent en DTS, les entrées en PTS à la première image clé.
    for f in (original,plans):
        s=informations(f)
        assert (s['has_b_frames'],s['time_base'],s['width'],s['height'])==(2,'1/12288',1920,804)
    with original.open('rb') as file:
        assert hashlib.file_digest(file,'sha256').hexdigest()=='c4caa16d2c1f23f2ec58fd62dd6ccd936f2fa50d44bc37bed6613391c497fbd5'
    with TemporaryDirectory() as td:
        work=Path(td)
        for f,nom in [(original,'vol.mp4'),(plans,'plans.mp4')]:
            (work/nom).symlink_to(f.resolve())
        ordre=['ffconcat version 1.0']
        for nom,debut,fin in [('vol',0,81),('plans',15,25),('vol',81,99),('plans',0,15),('vol',99,105)]:
            ordre.extend(['file '+nom+'.mp4','duration '+str(fin-debut)])
            if debut:ordre.append('inpoint '+str(debut))
            if fin not in (25,105):ordre.append(f'outpoint {fin-2/24-.000001:.6f}')
        cat=work/'ordre.txt'
        cat.write_text('\n'.join(ordre)+'\n')
        dst=rep/'Mont-Saint-Michel-V21-Contemplation.mp4'
        ff('-f','concat','-safe','1','-i',cat,'-map','0:v','-an','-c:v','copy',*mentions('Entre la pierre et la lumière · V21'),dst)
        verif(dst,3120)
if __name__=='__main__':
    rep=Path(sys.argv[1] if len(sys.argv)>1 else '.').resolve()
    f=rep/'Mont-Saint-Michel-V21-Decouverte.mp4'
    if not f.exists():
        f=verre(rep,rep/'Mont-Saint-Michel-V21-Refectoire.mp4',rep/'Mont-Saint-Michel-V21-Crypte.mp4')
    source=rep/'Mont-Saint-Michel-V20-Contemplation.mp4'
    if source.exists():
        joindre(rep,source,f)
