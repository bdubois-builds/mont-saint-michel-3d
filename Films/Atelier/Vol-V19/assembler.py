import json,math,itertools
from pathlib import Path
fichiers=['envol','ascension','village','nef','final']
poses=sum([json.loads((Path('cameras')/(k+'.json')).read_text()) for k in fichiers],[])
assert [p['frame'] for p in poses]==list(range(2088))
for k,g in itertools.groupby(poses,lambda p:p['shot']):
 a=list(g)
 print(k, a[0]['frame'],a[-1]['frame'],len(a))
for p in poses:
 assert all(map(math.isfinite,p['eye']+p['rotation']+[p['lens'],p['expo']])) and abs(sum(x*x for x in p['rotation'])-1)<.00001
Path('vol.json').write_text(json.dumps(poses,ensure_ascii=False,separators=(',',':')))
