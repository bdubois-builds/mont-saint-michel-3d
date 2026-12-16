"""Redécouper à l'identique les trois scans de Transept, révision 67fee9c."""
from pathlib import Path
import csv,json,hashlib
from parametres import SEEDS as reg
from PIL import Image
D=Path(__file__).resolve().parents[1]
A=D/'Documents'
T=D.parent/'Transept'
A.mkdir(exist_ok=True)
with (T/'Sources.csv').open(encoding='utf-8-sig') as f:
    reader=csv.DictReader(f);rows=[r for r in reader if r['Cote'] in reg]
assert len(rows)==3
with (A/'Sources.csv').open('w',encoding='utf-8',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=reader.fieldnames,lineterminator='\n')
    writer.writeheader();writer.writerows(rows)
for row in rows:
    code=row['Cote']
    p=T/'Documents'/(code+'.jpg')
    assert hashlib.sha256(p.read_bytes()).hexdigest()==row['SHA-256']
    im=Image.open(p)
    if code=='G392':im=im.transpose(Image.Transpose.ROTATE_270)
    im.crop(reg[code]['roi']).save(A/(code+'.png'))
    if code in ['G392','C16']:
        x,y,w,h=dict(G392=(345,1790,205,34),C16=(620,1841,720,78))[code]
        im.crop((x,y,x+w,y+h)).save(A/(code+'-regle.png'))
tab=json.loads((T/'Etude.json').read_text())
(A/'Etude.json').write_text(json.dumps(dict(ancrage=tab['ancrage'],plans={k:tab['plans'][k] for k in reg}),ensure_ascii=False,indent=2)+'\n')
