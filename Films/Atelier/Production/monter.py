"""Assemble verified ProRes edits, add the titles, mix in the mastered WAV, then export for playback."""
from pathlib import Path
import argparse,hashlib,json,subprocess as sp
import sys
from tempfile import TemporaryDirectory
def run(cmd):sp.run(list(map(str,cmd)),check=True)
def probe(path):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(path)]))
def checksum(path):
    with open(path,'rb') as f:
        h=hashlib.sha256()
        for chunk in iter(lambda:f.read(2**20),b''):h.update(chunk)
    return h.hexdigest()
def assemble(base, film, destination=None):
    base = Path(base).resolve()
    destination = base if destination is None else Path(destination).resolve()
    if film == 'drone':
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'Edition-ambiances'))
        from edition_ambiances import edit
        return edit(base, destination)
    if film != 'lent':
        raise ValueError(f'Film inconnu : {film}')
    destination.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination, prefix='.montage-') as temporary:
        return assemble_contemplatif(base, destination, Path(temporary))


def assemble_contemplatif(base, destination, temporary):
    name = 'Sous-le-choeur'
    film = 'lent'
    durations = [10, 13, 13, 14, 15, 19]
    edit=base/'Montage';records=base/'Atelier'/'lots'
    planfiles=sorted(records.glob(f'{film}-*.json'))
    takes=[json.loads(p.read_text()) for p in planfiles if not p.name.startswith('.')]
    total=sum(durations);clips=[]
    for shot,length in enumerate(durations,1):
        next_frame=1
        for take in sorted((t for t in takes if t['shot']==shot),key=lambda t:t['first']):
            assert take['first']==next_frame,(film,shot,take['first'],next_frame)
            next_frame=take['last']+1
            f=base/'Plans'/(take['stem']+'.mov')
            assert f.stat().st_size==take['files'][f.name]['octets']
            assert checksum(f)==take['files'][f.name]['sha256']
            clips.append(f)
        assert next_frame==24*length+1,(film,shot,next_frame,length)
    w,h=takes[0]['width'],takes[0]['height']
    assert all((t['width'],t['height'])==(w,h) for t in takes)
    titles=edit/'titres'/f'{w}x{h}'
    cuts=edit/(name+'.ffconcat')
    cuts.write_text('ffconcat version 1.0\n'+''.join("file '../Plans/"+f.name+"'\n" for f in clips))
    graph=(titles/(name+'.ffgraph')).read_text().replace('overlay=format=auto','overlay=format=yuv422p10').replace('format=yuv420p[v]','format=yuv422p10le[v]')
    master=destination/(name+'-Master.mov');temp=temporary/(name+'-encodage.mov')
    common=['ffmpeg','-hide_banner','-loglevel','warning','-nostdin','-y']
    wave=base/'Audio'/(name+'.wav')
    run(common+['-threads','3','-f','concat','-safe','0','-i',cuts,
                '-loop','1','-framerate','24','-i',titles/(name+'-titre.png'),
                '-loop','1','-framerate','24','-i',titles/(name+'-fin.png'),'-i',wave,
                '-filter_complex_threads','3','-filter_complex',graph,'-map','[v]','-map','3:a:0','-t',str(total),
                '-c:v','prores_ks','-profile:v','3','-threads','5','-pix_fmt','yuv422p10le',
                '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
                '-c:a','pcm_s24le','-ar','48000','-metadata','title='+name.replace('-',' '),temp])
    streams=probe(temp)['streams'];assert int(streams[0]['nb_frames'])==24*total and streams[1]['channels']==2
    final=destination/(name+'.mp4');tmp=temporary/(name+'-encodage.mp4')
    run(common+['-threads','4','-i',temp,'-map','0:v','-map','0:a','-c:v','libx264','-profile:v','high','-level','4.1','-crf','16','-preset','medium','-threads','6','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','320k','-movflags','+faststart',tmp])
    streams=probe(tmp)['streams']
    assert int(streams[0]['nb_frames'])==24*total and abs(float(streams[1]['duration'])-total)<.035
    temp.replace(master)
    tmp.replace(final)
    print(name,total,'s',final.stat().st_size,'octets',checksum(final),flush=True)
if __name__=='__main__':
    parser = argparse.ArgumentParser(description="Assembler Sous le chœur ou Vol sacré — ambiances.")
    parser.add_argument('base', type=Path, help='Dossier Films du projet restauré.')
    parser.add_argument('film', choices=['drone','lent'])
    parser.add_argument('--sortie', type=Path, help='Dossier de sortie. Par défaut, les exports vont dans le dossier Films.')
    args = parser.parse_args()
    try:
        assemble(args.base, args.film, args.sortie)
    except (FileNotFoundError, FileExistsError, ValueError) as error:
        parser.exit(1, f'{error}\n')
