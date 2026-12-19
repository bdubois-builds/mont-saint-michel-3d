"""Assembler sans interpolation les 180 prises de Cycles. Lancer après les trois vols."""
from pathlib import Path as P
from PIL import Image
from hashlib import sha256
import subprocess as sp, csv, json
from vues import voyage
def h(p):return sha256(p.read_bytes()).hexdigest()
cadence=20
longueur=60
noms=['La baie','La tour Gabriel','Le chevet']
sortie=P('Drone-V57.mp4')
sources=[];lignes=[]
for numero,nom in enumerate(noms):
    fichiers=sorted(P('Rushes').glob(f'{numero}-*.jpg'))
    assert len(fichiers)==longueur
    for i,file in enumerate(fichiers):
        assert file.name==f'{numero}-{i:03d}.jpg'
        with Image.open(file) as photo:
            assert photo.size==(640,360)
            photo.load()
        _,mm,cam,cible=voyage(numero,i/(longueur-1))
        lignes.append([len(lignes)/cadence,numero+1,i,mm,*cam,*cible,h(file)])
    sources.extend(['-framerate',str(cadence),'-i',f'Rushes/{numero}-%03d.jpg'])
with P('Mesures/film.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow('seconde,plan,prise,focale_mm,x,y,z,cible_x,cible_y,cible_z,sha256_jpeg'.split(','));w.writerows(lignes)
assert len(set(a[-1] for a in lignes))==len(lignes)
sp.run(['ffmpeg','-nostdin','-v','error','-y',*sources,'-filter_complex','[0:v][1:v][2:v]concat=n=3:v=1:a=0,scale=in_range=full:out_range=limited:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p[v]','-map','[v]','-an','-c:v','libx264','-crf','15','-preset','medium','-threads','4','-pix_fmt','yuv420p','-color_range','tv','-colorspace','bt709','-movflags','+faststart','-metadata','title=Le Mont-Saint-Michel · Des Fanils au chevet · V57',str(sortie)],check=True)
examen=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v','-count_frames','-show_entries','stream=width,height,codec_name,nb_read_frames,duration,r_frame_rate,pix_fmt','-of','json',str(sortie)]))['streams'][0]
assert int(examen['nb_read_frames'])==len(lignes) and float(examen['duration'])==len(lignes)/cadence
assert (examen['width'],examen['height'],examen['codec_name'],examen['pix_fmt'])==(640,360,'h264','yuv420p')
controle=sp.check_output(['ffmpeg','-v','error','-xerror','-i',str(sortie),'-f','framemd5','-']).decode()
empreintes=[l.split(',')[-1].strip() for l in controle.splitlines() if not l.startswith('#')]
assert len(empreintes)==len(set(empreintes))==len(lignes)
examen.update(sha256=h(sortie),chapitres=[[f'0{i+1} · {n}',i*longueur/cadence]for i,n in enumerate(noms)])
P('Mesures/film.json').write_text(json.dumps(examen,indent=1,ensure_ascii=False)+'\n')
print(examen)
