"""État de comparaison. Lire uniquement le master Nord à son empreinte publiée."""
from parametres import *
from section import coupe
ouvre()
M=ref()
L={}
for j in [28,24]:
    pol=L[j]=[]
    T=avant(j)
    trace=piste(j)
    np.savetxt(p/f'Origine-{j}.csv',trace[:768 if j==28 else 1540,:3],header='est,nord,Z',comments='',delimiter=',',fmt='%.5f')
    for o in sorted(scene(0).objects,key=lambda x:x.name):
        if o.type!='MESH' or o.hide_render:continue
        if j==28:
            if not o.name.startswith('TC •'):continue
            g='chapelle' if any(c.name.startswith(tuple('TC • 0%d'%i for i in [4,5,6,7])) for c in o.users_collection) else 'acces'
        else:
            if not o.name.startswith(('SM •','CR • ')) or 'NS •' in o.name:continue
            g='chapelle' if o.parent==scene(0).objects[SM] else 'acces'
        v,t=geometrie(o,M,True)
        l=coupe(v,t,2,71.65 if j==28 else 73.018,(0,1),(-18,8,9,22) if j==28 else (-19,-22,16,-5))
        if l:pol.append([g,o.name,l])
(p/'Origine.json').write_text(json.dumps(L,ensure_ascii=False,separators=(',',':')))

