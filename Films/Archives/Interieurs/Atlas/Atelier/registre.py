"""Mesures, sources et dessins de l'atlas. Les images de travail sont relues dans les archives du dépôt."""
from mesures import *
from sources import rev,repo
from urllib.parse import quote
from functools import lru_cache
from PIL import Image
import io,base64
from collections import Counter
web='https://bdubois-builds.github.io/mont-saint-michel-3d/atlas.html'
lien='https://github.com/'+repo+'/tree/main/Films/Archives/Interieurs/Atlas'
raw='https://raw.githubusercontent.com/'+repo+'/main/Films/Archives/Interieurs/Atlas/'
def lignes(f):
    with (p/f).open(encoding='utf-8-sig') as ff:return list(csv.DictReader(ff))
def ecrire(n,rows):
    with (p/n).open('w',encoding='utf-8-sig') as ff:csv.writer(ff).writerows(rows)
def fmt(x,n=2):return f'{x:.{n}f}'.replace('.',',')
def point(k,o):return np.r_[*planches[k][o],1]@calage(k)[0]
def pli(k,o):
    return k.startswith('G') and (o.startswith(('PR','AQ')) or planches[k][o][1]>1162)
def dispersion(k,o):
    a=appuis(k)
    return [np.linalg.norm(np.r_[*planches[k][o],1]@calage(k,[v for v in a if v!=x])[0]-model[o]) for x in a]
def bilan(k):
    e=analyse(k)
    fit=[np.linalg.norm(e[o]) for o in appuis(k)]
    test=[np.linalg.norm(d) for o,d in e.items() if o not in appuis(k) and not pli(k,o)]
    return len(test),np.median(test),max(test),np.sqrt(np.mean(np.square(fit)))
# Coupes. Coordonnée pixel de l'axe du support central, sens du nord, niveaux bas / médian / haut.
profils={'C58':('Hotes',673,1,34.5,[1572,1309,985]),'C59':('Ouest',955,-1,34.9,[1553,1249,975]),
         'G134E':('Hotes',3979,1,68.2,[2734,2231,1611]),'G134O':('Ouest',1961,-1,68.2,[2799,2208,1641])}
sol={'Hotes':[-7.57,0.,9.],'Ouest':[-7.57,.99,9.]}
def coupe(k):
    n,x,s,r,ys=profils[k]
    return np.array([[s/r,0],[0,-1/r],[(3.47 if n=='Hotes' else .15)-s*x/r,sol[n][1]+ys[1]/r]])
def hauteurs(k):
    n,x,s,r,ys=profils[k]
    return -np.diff(ys)/r,np.diff(sol[n])
def ident(k):return k[:4] if k.startswith('G134') else k
sources={r['Repère']:r for r in lignes('Provenance.csv')}
def url(k):return 'https://github.com/'+repo+'/blob/'+rev+'/'+quote(sources[ident(k)]['Chemin Git'])
niveaux=['Soubassements','Étage intermédiaire','Cloître et église']
nomplan=['Bas','Milieu','Haut']
ajout=['Cellier','Chevaliers','Cloitre']
def titre(k):
    if k in profils:return ('Bâtiment est' if profils[k][0]=='Hotes' else 'Bâtiment ouest')
    return niveaux[niveau[k]]
def leg(k):
    if k.startswith('D'):return 'Corroyer · 1873 · 28 Fi '+k[1:]
    if k.startswith('C'):return 'Corroyer · 1877 · fig. '+k[1:]
    if k.startswith('G134'):return 'Gout · 1910 · pl. XXI'
    return 'Gout · 1910 · p. '+k[1:]+'–'+str(int(k[1:])+1)+' du PDF'
def clegeo(k):return profils[k][0] if k in profils else nomplan[niveau[k]]
@lru_cache(None)
def geom(n):
    if n=='Profil-V04':return json.loads((p/'Profil-V04.json').read_text())
    return json.loads((p/'Geometrie'/(n+'.json')).read_text())
def cadre(k):
    if k in profils:return (-13.,-8.7,13.,21.)
    return (-44.,-51.,54.,15.)
def mat(k):return coupe(k) if k in profils else calage(k)[0]
def zones(k):
    # La limite de lecture des deux feuilles de Gout passe au raccord du papier.
    if k=='C16':
        return [('B',784,949,'Trente-Cierges'),('V',772,1113,'Avant-salle'),('T',549,882,'Témoin dans les Chevaliers')]
    if k=='G392':return [('4',770,1071,'Trente-Cierges')]
    return []
def info(k):
    if k in profils:
        arch,mod=hauteurs(k)
        return 'Du sol bas au sol médian, '+fmt(arch[0])+' m sur la coupe et '+fmt(mod[0])+' m dans Blender. Du niveau médian au niveau haut, '+fmt(arch[1])+' m et '+fmt(mod[1])+' m. Les plans de coupe peuvent différer.'
    if niveau[k]==2:
        return 'Le centre du portail se trouve à '+fmt(normes(k,'PO')[0])+' m de sa position dans Blender après calage sur le préau. Les deux angles côté sud méritent un relevé complémentaire.'
    if k.startswith('G'):
        return 'La coupure du papier interrompt la trame des piles. Le tracé au-delà de la ligne pointillée reste indicatif. Les repères du second feuillet sont exclus des statistiques.'
    if niveau[k]==0:
        return 'Les douze piles du Cellier répondent aux deux files de la maquette. Sur les six supports de l’Aumônerie, la distance médiane est de '+fmt(np.median(normes(k,'AU')))+' m.'
    return 'Après calage sur les Chevaliers, l’écart médian des six supports des Hôtes est de '+fmt(np.median(normes(k,'HO')))+' m.'+(' B et V indiquent les sondages de la chapelle et de son avant-salle. T indique le témoin dans les Chevaliers.' if k=='C16' else ' La feuille de 1873 permet un second contrôle de la trame.')
ordre=['C17','D137','C16','D148','G392','C15','D136','G388','G134E','C58','G134O','C59']
@lru_cache(None)
def photo(k):
    im=Image.open(p/'Archives'/(ident(k)+'.jpg'))
    if k.startswith('G') and k in niveau:im=im.transpose(Image.Transpose.ROTATE_270)
    w,h=im.size
    if k=='G134E':box=(3270,215,4745,3070)
    elif k=='G134O':box=(830,203,2760,3095)
    elif k in profils:box=(240,245,1420,1910)
    else:box=(0,0,w,h)
    im=im.crop(box);im.thumbnail((1900,2150))
    buf=io.BytesIO();im.convert('RGB').save(buf,'JPEG',quality=88,optimize=True)
    return box,buf.getvalue()
def cadre_image(k):
    (a,b,c,d),image=photo(k)
    M=mat(k)
    return np.array([[a,b,1],[c,b,1],[a,d,1]])@M
def registre():
    fichier()
    cc=lignes('Controles.csv')
    for row in cc:
        if pli(row['Feuille'],row['Point']):row['Usage']='Au-delà du pli'
    ecrire('Controles.csv',[list(cc[0])]+[list(r.values()) for r in cc])
    ecrire('Synthese.csv',[['Plan','Appuis','Témoins retenus','Écart médian (m)','Écart maximal (m)','Erreur quadratique sur appuis (m)','px par mètre','Méthode']]+[[k,4,*np.round(bilan(k),3),round(calage(k)[1],3),'Échelle graphique' if baremes[k] else 'Échelle ajustée'] for k in niveau])
    ecrire('Niveaux.csv',[['Coupe','Bâtiment','Intervalle','Pixel initial','Pixel final','px par m','Archives (m)','Modèle (m)','Archives moins modèle (m)']]+[[k,'Est' if n=='Hotes' else 'Ouest',['Bas au milieu','Milieu en haut'][i],y[i],y[i+1],r,round(a,3),round(m,3),round(a-m,3)] for k,(n,x,s,r,y) in profils.items() for i,(a,m) in enumerate(zip(*hauteurs(k)))])
    ecrire('Stabilite.csv',[['Plan','Point','Écart (m)','Minimum sur trois appuis (m)','Maximum sur trois appuis (m)']]+[[k,o,round(np.linalg.norm(v),3),round(min(dispersion(k,o)),3),round(max(dispersion(k,o)),3)] for k in niveau for o,v in analyse(k).items() if o not in appuis(k) and not pli(k,o)])
    manifest={x['git_path'].split('/')[-1]:x for x in lignes('Archives/Index.csv')}
    refs=[['Repère','Source','Auteur','Droits selon le registre du projet','Lien documentaire','Fichier dans le dépôt','Utilisation']]
    for k,v in sources.items():
        if not v['Chemin Git'].endswith('.jpg'):continue
        m=manifest.get(Path(v['Chemin Git']).name,{})
        if k=='POP514':
            m=dict(title='Plan au niveau du promenoir, après restauration',author='Emmanuel-Louis Mas',license='MPP, voir notice',page_url='https://pop.culture.gouv.fr/notice/memoire/AP56P00514')
        refs.append([k,m.get('title'),m.get('author'),m.get('license'),m.get('page_url'),url(k),'Superposition' if k in niveau or k in ['C58','C59','G134'] else 'Contexte'])
    ecrire('Bibliographie.csv',refs)
    pop=lignes('Archives/POP.csv')
    ecrire('Index-POP.csv',[['Identifiant','Sujet','Date','Auteur','Notice']]+[[r['ref'],r['legend'],r['date'],r['author'],r['notice_url']] for r in pop if any(s in r['legend'].lower() for s in ['plan','coupe','trente','aquilon','piliers','souter'])])
    print(Counter(q['Usage'] for q in cc))
    print('Notices sans titre',[r[0] for r in refs if not r[1]])
    for k in ordre:print(k,np.round(bilan(k),2) if k in niveau else np.round(hauteurs(k),2).tolist())
if __name__=='__main__':registre()
