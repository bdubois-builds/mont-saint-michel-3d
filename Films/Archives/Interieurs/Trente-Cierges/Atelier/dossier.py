"""Établir l'inventaire, les dessins et le dossier des sources."""
from pathlib import Path
import json,csv,sys,math
import numpy as np
import ezdxf
from PIL import Image
from urllib.parse import quote
from sources import rev,repo
base=Path(__file__).resolve().parents[1]
data=json.loads((base/'Sections.json').read_text())
def lire(p):
    with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def ecrire(p,cols,rows):
    with p.open('w',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(cols);w.writerows(rows)
def deposer(n,doc):(base/n).write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n')
def catalogue(ref,atlas,cloitre):
    hist=lire(atlas/'Bibliographie.csv')
    reg={Path(r['libpath']).name:r for k in ('manifest','cachots') for r in lire(ref/(k+'.csv'))}
    result=[]
    for row in lire(ref/'Empreintes.csv'):
        f=row['Document']
        if not f.endswith('.jpg'):continue
        code=Path(f).stem.split('_')[0] if not f.startswith('abbaye-') else f[-7:-4]
        if f=='pl8.jpg':code='VIII'
        p=row['Fichier source']
        if len(f)<10 and f!='pl8.jpg':
            r=next(r for r in hist if r['Repère']==code)
            ti,au,lic,href,lr=(r['Source'],r['Auteur'],r['Droits selon le registre du projet'],r['Lien documentaire'],'')
            objet={'C16':'Plan de référence pour la distribution et le chevet','D148':'Comparaison du niveau bas','G392':'Plan après restauration. Pli proche de l’avant-salle'}.get(code,'Contexte des niveaux adjacents')
        else:
            r=reg[Path(p).name]
            ti,au,lic,href,lr=[r[a] for a in ['title','author','license','page_url','license_url']]
            objet='Intérieur, lumière et mobilier'
            if code=='VIII' or code.startswith('wce26'):objet='Décor du doubleau'
            if code.startswith('wce27'):objet='Sols et fragments'
            if code.startswith('wce24'):objet={'wce246':'Avant-salle, corbeille et voûtes','wce240':'Vierge assise et enfant'}.get(code,'Cachots, contexte de comparaison uniquement')
        result.append([code,ti,au,lic,lr,href,objet,'https://github.com/'+repo+'/blob/'+rev+'/'+quote(p),row['SHA-256']])
    result.append(['T2','Le Mont-Saint-Michel, t. II, p. 479–480 et fig. 311','Paul Gout','Domaine public','','https://archive.org/details/lemontsaintmiche02gout','Voûtes, ancien escalier, éclairage indirect et soupirail','',''])
    ecrire(base/'References.csv',['Repère','Titre','Auteur','Droits déclarés','Licence','Notice','Usage','Fichier du fonds','SHA-256'],result)
    dep=json.loads((cloitre/'Passages.json').read_text())
    q=dict(id='PM-TC',depart='Vestibule du promenoir',arrivee='Notre-Dame des Trente-Cierges',etat='Ouvert dans les scènes 00 et 28',description='Depuis le vantail MV, contourner la colonne par le nord et emprunter le berceau vers l’est. Retour sud fermé. Sol de modèle à 70,35 m.',suite='Confirmer le tracé exact du passage, la distribution de l’ancien degré et les prises de jour sur relevé.',source='Corroyer 1877 fig. 16, AD50 28 Fi 148, Gout t. II p. 479–480 et pl. XXXV.',controle=dict(scene=28,repere='TC • Repère de la colonne',seuils=[[-2.435,1.764,0],[-1.8,1.756,0],[2.12,1.27,0],[6.97,.591,0],[13.59,-1.518,0]]))
    assert not any(z['id']==q['id'] for z in dep['passages'])
    dep['passages'].append(q)
    deposer('Passages.json',dep)
    a=json.loads((atlas/'Matrices.json').read_text())
    deposer('Matrices-Atlas.json',{c:a[c] for c in ('C16','D148','G392')})
    profil=[['Sol TC','70.35','Z du master, hors nivellement officiel'],['Avant-salle','3.92 × 6.42','Entre nus, quatre voûtes sur colonne'],['Portail ouest','1.11','Sous les claveaux du vestibule MV'],['Colonne','0.16 / 0.11','Coordonnées X et Y locales'],['Avant-salle, clefs','4.05','Arase théorique du voûtain'],['Chapelle','8.32 × 6.24','Rectangle intérieur hors sanctuaire'],['Arc peint','5.634','Diamètre théorique de douelle'],['Clef du doubleau','6.035','Hauteur à l’axe'],['Voûtes de la nef','6.395','Hauteur nominale'],['Abside','1.91','Rayon intérieur'],['Chevet','18.63','X à l’axe du demi-cercle'],['Emmarchement','0.187','Dessus des carreaux'],['Verrière','0.79','Largeur du verre, maquette'],['Passage est','1.354','Sous l’arc occidental de la chapelle']]
    ecrire(base/'Cotes.csv',['Élément','Valeur de modèle (m)','Sens de la cote'],profil)
def plans():
    d=base/'Plans';d.mkdir(exist_ok=True)
    for n,bloc in data['sections'].items():
        doc=ezdxf.new('R2010',units=ezdxf.units.M)
        doc.header['$MEASUREMENT']=1
        m=doc.modelspace()
        for k,nm,lines in bloc:
            nom='TC_'+k
            if nom not in doc.layers:doc.layers.add(nom,color={'00':8,'07':30,'05':5}.get(k,7))
            for li in lines:m.add_lwpolyline(li,dxfattribs={'layer':nom})
        if n=='Plan':
            doc.layers.add('Trajectoire_XY',color=1)
            m.add_lwpolyline([(float(r['X']),float(r['Y'])) for r in lire(base/'Trajectoire.csv')],dxfattribs={'layer':'Trajectoire_XY'})
        a,b,c,e=data['axes'][n][3];doc.set_modelspace_vport(max(e-b,(c-a)*.70)*1.1,center=((a+c)/2,(b+e)/2))
        doc.saveas(d/(n+'.dxf'))
        assert not ezdxf.readfile(d/(n+'.dxf')).audit().errors
        print(n,len(m))
def archives(ref):
    # Rééchantillonnage des planches dans le repère TC par les appuis de l'atlas.
    d=base/'Plans'
    cal=json.loads((base/'Matrices-Atlas.json').read_text())
    p=np.array(data['local_HT'])[[0,1,3]][:,[0,1,3]].T
    for k in cal:
        M=np.array([[.0125,0,0],[0,-.0125,0],[-5.8,5.2,1.]])@p@np.linalg.inv(np.column_stack((cal[k]['vers_HT'],[0,0,1])))
        im=Image.open(ref/(k+'.jpg'))
        if cal[k]['quart_horaire']:im=im.transpose(Image.Transpose.ROTATE_270)
        im=im.convert('RGB').transform((2048,896),Image.Transform.AFFINE,tuple(M.T[:2].ravel()),Image.Resampling.BICUBIC)
        im.save(d/(k+'.jpg'),quality=94,subsampling=0)
if __name__=='__main__':
    ref,atlas,cloitre=map(Path,sys.argv[1:4])
    catalogue(ref,atlas,cloitre)
    plans()
    archives(ref)
