from plans import *
from base64 import b64encode
import hashlib
url='https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/Interieurs/Variante-Cryptes'
def liens(html,pdf,zipf):
    return html.replace('@PDF@',pdf).replace('@ZIP@',zipf).replace('@REF@','https://bdubois-builds.github.io/mont-saint-michel-3d/transept.html')
cliches={28:{244:'L’arc du vestibule',275:'Le départ du degré',361:'Sous le berceau rampant',451:'La porte de la chapelle',568:'Les Trente-Cierges'},
24:{508:'Le palier du bas-chœur',598:'Le coude du passage',625:'L’entrée de Saint-Martin',838:'Le sanctuaire',1052:'Le départ vers l’ouest',1218:'Le retour entre les arcs',1295:'Vers la salle de la Roue'}}
if __name__=='__main__':
    data={}
    for j in [28,24]:
        a=trajet(j)
        ancien=[q for g,n,l in lire('Origine.json')[str(j)] for q in l]
        v=origine(j)[int(a[0,0])-1:int(a[-1,0]),:2]
        plan={g:[q for k,n,l in lire('Plans.json')[str(j)] if k==g for q in l] for g in ['chapelle','acces','greffe']}
        images=[[i,t,'data:image/jpeg;base64,'+b64encode((D/f'Rendus/{j}-{i:04d}.jpg').read_bytes()).decode()] for i,t in cliches[j].items()]
        data[j]=dict(avant=ancien,passe=arrondi(v[::2]),plan=plan,images=images,route=arrondi(np.c_[a[:,:7],abscisse(a),np.loadtxt(D/f"Visees-{j}.csv",delimiter=",",skiprows=1,usecols=[1,2])]))
    html=(D/'Atelier/lecteur.html').read_text().replace('@DATA@',json.dumps(data,ensure_ascii=False,separators=(',',':')))
    (D/'Parcours.html').write_text(liens(html,'Variante-Cryptes.pdf',url+'-Atelier.zip'))
    (D/'calculs').mkdir(exist_ok=True)
    (D/'calculs/variante-cryptes.html').write_text(liens(html,url+'/Variante-Cryptes.pdf',url+'-Atelier.zip'))

