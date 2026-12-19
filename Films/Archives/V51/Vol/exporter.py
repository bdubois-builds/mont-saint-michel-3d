from pathlib import Path
import json,shutil,sys
A=Path(__file__).resolve().parent
sys.path.insert(0,str(A.parent/'Atelier'))
from piste import REPERES
(A/'arrets').mkdir(exist_ok=True)
s=[]
for f,(nom,texte)in REPERES.items():
    for k,b in [(50,'reference'),(51,'vues')]:
        src=A/b/f'{f:04d}.jpg'
        dst=A/'arrets'/f'{k:03d}-{f:04d}.jpg'
        assert src.is_file()
        shutil.copyfile(src,dst)
    s.append([f,nom,texte])
(A/'Revoir.html').write_text((A/'lecteur.html.in').read_text().replace('__REPERES__',json.dumps(s,ensure_ascii=False)))

