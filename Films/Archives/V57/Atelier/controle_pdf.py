import fitz
from pathlib import Path
p=fitz.open('Mont-V57.pdf')
assert len(p)==25 and len(p.get_toc())==24
print('Pages',len(p))
for i,s in enumerate(p):
 b=s.get_text('words')
 assert all(x[0]>0 and x[2]<980 and x[3]<650 for x in b)
 assert all(x[4]!='Grand-Ile' for x in b) and (i!=1 or s.get_images())
 z=s.get_pixmap(matrix=fitz.Matrix(.243,.243))
 z.save('cache/page%02d.png'%i)
print('Sommaire',len(p.get_toc()))
