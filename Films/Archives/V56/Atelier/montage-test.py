"""Mesurer chaque image du montage par rapport aux trois plans de travail décodés."""
from pathlib import Path as P
import json, subprocess as sp, re, hashlib, statistics, csv
fichier=P('Trois-survols.mp4')
metadonnees=json.loads(P('Mesures/trois-survols.json').read_text())
def controle(p):
    assert hashlib.sha256(p.read_bytes()).hexdigest()==metadonnees[p.name]['sha256']
controle(fichier)
table=[]
for i in range(3):
    src=P('Drone-V%d.mp4'%(54+i));controle(src)
    filtre=(f'[0:v]trim=start_frame={144*i}:end_frame={144*i+144},setpts=PTS-STARTPTS,setsar=1[a];'
           '[1:v]scale=960:540:flags=lanczos,setsar=1,format=yuv420p,setpts=PTS-STARTPTS[b];'
           '[a][b]ssim=stats_file=-:shortest=1')
    p=sp.check_output(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-threads','2','-i',str(fichier),'-threads','2','-i',str(src),'-filter_complex_threads','2','-filter_complex',filtre,'-an','-f','null','-']).decode()
    valeurs=[(int(n),float(v)) for n,v in re.findall(r'n:(\d+).*?All:([0-9.]+)',p)]
    assert [n for n,_ in valeurs]==list(range(1,145))
    table.extend((src.name,n,144*i+n,v)for n,v in valeurs)
    u=[v for n,v in valeurs]
    print(src.name, 'SSIM à la même taille', round(statistics.mean(u),5), 'minimum',min(u))
    assert statistics.mean(u)>.95 and min(u)>.91
with P('Mesures/lecture-montage.csv').open('w',newline='')as f:
    w=csv.writer(f)
    w.writerow(['fichier','image_source','image_montage','SSIM'])
    w.writerows(table)
