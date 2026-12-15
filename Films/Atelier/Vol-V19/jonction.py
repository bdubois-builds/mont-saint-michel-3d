"""Assembler les fichiers mp4 H.265 dans leur ordre, sans réencoder les images."""
import subprocess as sp,hashlib,sys,json
from pathlib import Path
lots=[(0,324),(324,576),(576,816),(816,1152),(1152,1440),(1440,1656),(1656,1800),(1800,1944),(1944,2016),(2016,2160)]
def controle(file,n):
    cmd=['ffprobe','-loglevel','error','-select_streams','v:0','-of','json','-show_streams',str(file)]
    a=json.loads(sp.check_output(cmd))['streams'][0]
    assert (a['codec_name'],a['width'],a['height'],a['pix_fmt'],a['avg_frame_rate'],int(a['nb_frames']))==('hevc',2560,1072,'yuv420p10le','24/1',n),a
    assert a['color_space']=='bt709'
    return a
def joindre(rep,dst):
    rep=Path(rep)
    catalogue=rep/'ordre.txt'
    opts=[]
    for a,b in lots:
        f=rep/f'plan{a:04d}.mp4'
        controle(f,b-a)
        assert hashlib.sha256(f.read_bytes()).hexdigest()==f.with_suffix('.sha256').read_text().split()[0]
        opts+=["file '"+f.name+"'"]
    catalogue.write_text('\n'.join(opts)+'\n')
    sp.run(['ffmpeg','-hide_banner','-loglevel','warning','-f','concat','-safe','1','-i',str(catalogue),'-map','0:v:0','-c','copy','-an','-movflags','+faststart','-tag:v','hvc1','-metadata','title=Mont-Saint-Michel | Entre la pierre et la lumière | V19','-metadata','artist=Projet Mont-Saint-Michel 3D, bdubois-builds','-metadata','comment=Maquette remaniée. Drones-Center / CMN, CC BY 4.0. IGN, Licence Ouverte. © contributeurs OpenStreetMap, ODbL. Poly Haven. Crédits et sources dans le dossier de montage.','-metadata','copyright=CC BY 4.0 dans la limite des droits détenus.','-n',str(dst)],check=True)
    a=controle(dst,2160);assert float(a['duration'])==90.
if __name__=='__main__':joindre(sys.argv[1],sys.argv[2])
