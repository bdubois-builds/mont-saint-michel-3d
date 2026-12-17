"""Contrôler chaque segment de la prise, assembler sans réencodage et relire les 240 images."""
import sys,json,hashlib,subprocess,tempfile,shutil
from pathlib import Path
from PIL import Image
from resultats import d,ecrire
prises=Path(sys.argv[1]).resolve()
dest=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else d
dest.mkdir(exist_ok=True,parents=True)
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
segments=[]
for fiche in sorted((d/'Mesures').glob('export-*.txt')):
    for ligne in fiche.read_text().splitlines():
        h,n,nom=ligne.split()
        assert Path(nom).name==nom
        folder={'.jpg':d/'Images','.json':d/'Mesures','.mp4':prises,'.blend':d/'Scenes'}[Path(nom).suffix]
        p=folder/nom
        assert p.stat().st_size==int(n)and sha(p)==h,nom
        if p.suffix=='.mp4':segments.append(p)
        if p.suffix=='.jpg':
            with Image.open(p)as im:
                assert im.size==((3840,2160)if 'Vue-'in nom else(2160,3840))
                im.verify()
segments.sort()
assert [p.name for p in segments]==[f'Plan-{i:02d}{j}.mp4'for i in range(1,5)for j in 'ab']
movie=dest/'Chevet-4K.mp4'
with tempfile.TemporaryDirectory(dir=prises)as tmp:
    liste=Path(tmp)/'plans.txt'
    for p in segments:
        try:(Path(tmp)/p.name).hardlink_to(p)
        except OSError:shutil.copy2(p,Path(tmp)/p.name)
    liste.write_text(''.join(f'file {p.name}\n'for p in segments))
    if not movie.exists():
        subprocess.run(['ffmpeg','-v','error','-xerror','-nostdin','-n','-f','concat','-safe','1','-i',liste,'-map','0:v','-c','copy','-movflags','+faststart',movie],check=True)
# Le flux MP4 peut recevoir des en-têtes de séquence aux images clés. Vérifier les images décodées.
def decode(p):
    cmd=['ffmpeg','-v','error','-nostdin','-xerror','-threads','4','-i',p,'-map','0:v','-f','framemd5','-']
    return [line.split(',')[-1].strip()for line in subprocess.check_output(cmd,text=True).splitlines()if not line.startswith('#')]
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-show_frames','-show_entries','frame=best_effort_timestamp_time:stream=width,height,codec_name,pix_fmt,color_space,avg_frame_rate,nb_frames:format=duration','-of','json',movie]))
assert len(probe['streams'])==1
v=probe['streams'][0]
assert (v['codec_name'],v['width'],v['height'],v['avg_frame_rate'],v['nb_frames'],v['pix_fmt'],v['color_space'])==('h264',3840,2160,'24/1','240','yuv420p','bt709')
assert abs(float(probe['format']['duration'])-10.)<.00001
assert len(probe['frames'])==240
assert all(abs(float(f['best_effort_timestamp_time'])-j/24)<.00001 for j,f in enumerate(probe['frames']))
frames=decode(movie)
assert len(frames)==len(set(frames))==240
for j,p in enumerate(segments):
    assert decode(p)==frames[30*j:30*j+30]
ecrire('decodage',frames)
ecrire('film',dict(nom=movie.name,sha256=sha(movie),octets=movie.stat().st_size,duree=10,flux=v,images_verifiees=len(frames)))
print(v,sha(movie))
