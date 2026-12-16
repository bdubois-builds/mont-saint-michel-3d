import fitz,sys,itertools
from pathlib import Path
Path('calculs').mkdir(exist_ok=True)
d=fitz.open('Variante-Cryptes.pdf')
for i,p in enumerate(d):
 p.get_pixmap(matrix=fitz.Matrix(.77,.77)).save('calculs/p%d.png'%(i+1))
 spans=[s for b in p.get_text('dict',flags=0)['blocks'] for l in b.get('lines',[]) for s in l['spans'] if s['text'].strip()]
 for a,b in itertools.combinations(spans,2):
    q=fitz.Rect(a['bbox'])&fitz.Rect(b['bbox'])
    if q.width>5 and q.height>3.4:print('voir',i+1,a['text'][:22],b['text'][:22])
 for a in spans:
    r=fitz.Rect(a['bbox'])
    if r.x1>p.rect.width-12 or r.x0<10 or r.y1>p.rect.height-7:print('bord',i+1,a['text'])
print('PDF',len(d),'feuilles')
