"""L'écart horizontal entre silhouettes hautes complète les tirs verticaux au pied de Gabriel."""
from pathlib import Path as P
import json,numpy as np
a=np.genfromtxt('Mesures/rayons-gabriel.csv',skip_header=1,delimiter=',')
p=a[:,0]
bilan={}
for nom,lo,hi in [('tout',0,358),('libre',24,294),('nord',24,104),('ouest',108,294)]:
    z=a[(p>=lo)&(p<=hi)]
    stats={}
    for ref,col in [('cmn',7),('ign',4)]:
        s=z[np.isfinite(z[:,col])]
        def mesure(j):
            e=s[:,j]-s[:,col]
            return dict(n=len(e),med=round(float(np.median(e)),3),abs=round(float(np.median(abs(e))),3),p90=round(float(np.percentile(abs(e),90)),3))
        stats[ref]=dict(avant=mesure(6),apres=mesure(8))
    bilan[nom]=stats
print(bilan['libre'])
P('Mesures/bilan-rayons.json').write_text(json.dumps(bilan,indent=1))

