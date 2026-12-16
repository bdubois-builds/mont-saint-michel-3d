from calage import *
def generer():
    d=lire('Etude.json')
    for r in list(csv.reader((D/'Portées.csv').open(encoding='utf-8-sig')))[1:]:
        v=d['plans'][r[0]];v['largeur']=float(r[4]);v['originaux']=[]
        for nom,q,z in v['points']:v['originaux'].append(pt(np.linalg.inv(rotation(r[0])),q).tolist())
    def enc(t):return json.dumps(t,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
    t=(D/'Atelier'/'lecteur.html').read_text().replace('@@DATA@@',enc(d)).replace('@@LINES@@',enc({k:R['traces'][k] for k in ['Haut','Bas','Axe']}))
    root='https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/Interieurs/Transept'
    t=t.replace('@@ZIP@@',root+'-Atelier.zip')
    (D/'Comparer.html').write_text(t.replace('@@ROOT@@',''))
    (D/'calculs').mkdir(exist_ok=True)
    (D/'calculs'/'transept.html').write_text(t.replace('@@ROOT@@',root+'/'))
if __name__=='__main__':generer()
