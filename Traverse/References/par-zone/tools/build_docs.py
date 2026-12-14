# -*- coding: utf-8 -*-
import csv,os,json,math,re,sys,collections,hashlib
sys.path.insert(0,'/workspace/msm-refs-par-zone/tools')
from registry import P
from PIL import Image,ImageDraw
R='/workspace/msm-refs-par-zone'
items=json.load(open(R+'/tools/items.json'))
BYP=collections.defaultdict(list)
for it in items: BYP[it['part']].append(it)
SECT=['N','NE','E','SE','S','SO','O','NO']
TH=R+'/_cache/th320';os.makedirs(TH,exist_ok=True)
def thumb(path):
    h=hashlib.md5(path.encode()).hexdigest()+'.jpg';f=TH+'/'+h
    if not os.path.exists(f):
        try:
            im=Image.open(path);im.draft('RGB',(640,400));im=im.convert('RGB');im.thumbnail((320,200));im.save(f,quality=80)
        except Exception as e: return None
    return f
def mp(it):
    s=it.get('orig_size','') or ''
    m=re.match(r'(\d+)\D+(\d+)',s)
    if m: return int(m.group(1))*int(m.group(2))/1e6
    return (it.get('w',0)*it.get('h',0))/1e6
def uncertain(it): return 'confirmer' in it['flag'] or 'a verifier' in it['flag'] or 'a trier' in it['flag'] or 'candidat' in it['flag'] or 'a identifier' in it['flag']
def score(it):
    s={'primaire':3,'secondaire':0}[it['role']]
    s+={'visuel':2,'tag':1.5,'titre':1,'plage-video':0.3}[it['conf']]
    if it['src_kind']=='video-youtube':
        try: s+=math.log10(max(float(it.get('sharp',50)),10))-1
        except: pass
        s-=0.8
    else: s+=math.log10(max(mp(it),0.1))+1
    if it['heading']: s+=0.5
    if it['sector']: s+=0.5
    if uncertain(it): s-=1.5
    if 'excellente' in it['flag']: s+=1.5
    if it['src_kind']=='commons-video': s-=1
    return s
def why(it):
    w=[]
    w.append('tag primaire' if it['role']=='primaire' else 'tag secondaire')
    w.append({'visuel':"verifie a l'oeil",'tag':'tag du manifest','titre':'titre/description','plage-video':'plage horaire de video'}[it['conf']])
    if it['src_kind'] in('commons','commons-video'): w.append('%.1f Mpx'%mp(it))
    if it['heading']: w.append('cap '+it['heading'].split(' ')[0])
    if it['sector']: w.append('prise de vue depuis le %s (GPS, %s m)'%(it['sector'],it['dist']))
    if it['src_kind']=='video-youtube': w.append('image video nette (lapvar %s) a %s'%(it.get('sharp',''),it['timestamp']))
    if it['src_kind']=='panoramax': w.append('vue de rue Panoramax CC BY-SA')
    if it['flag']: w.append('note : '+it['flag'])
    return ', '.join(w)
def verdict(its):
    ph=[i for i in its if i['src_kind'] in('commons','panoramax')]
    cert=[i for i in ph if not uncertain(i)]
    vid=[i for i in its if i['src_kind'] in('video-youtube','commons-video')]
    n=len(cert)
    v='bon' if n>=12 else ('partiel' if n>=2 else 'aucun')
    return v,len(ph),n,len(vid)
def best5(its):
    ranked=sorted(its,key=score,reverse=True);pick=[];seen=collections.Counter()
    for it in ranked:
        k=it['sector'] or it['heading'] or it['src_kind']
        if seen[k]>=2 and len(ranked)>12: continue
        pick.append(it);seen[k]+=1
        if len(pick)==5:break
    return pick
def sheet(its,out,cols=6,maxn=36):
    its=sorted(its,key=score,reverse=True)[:maxn]
    if not its:
        if os.path.exists(out): os.remove(out)
        return 0
    rows=(len(its)+cols-1)//cols
    S=Image.new('RGB',(cols*320,rows*214),(20,20,20));d=ImageDraw.Draw(S)
    for k,it in enumerate(its):
        f=thumb(it['origin'])
        x,y=(k%cols)*320,(k//cols)*214
        if f:
            im=Image.open(f);S.paste(im,(x,y+14))
        tag={'commons':'C','commons-video':'Cv','panoramax':'P','video-youtube':'V'}[it['src_kind']]
        d.text((x+3,y+1),'%d %s%s%s %s'%(k+1,tag,'*' if it['role']=='secondaire' else '','?' if uncertain(it) else '',os.path.basename(it['libpath'])[:34]),fill=(255,255,0))
    S.save(out,quality=82);return len(its)
BT=chr(96)
def c(s): return BT+s+BT
REPO={
 'abbaye/exterieur/chevet-arcs-boutants':['renders/abbatiale_chevet_model19.jpg'],
 'abbaye/exterieur/fleche-tour-croisee':['pairs/17_abbatiale_clocher-fleche.jpg'],
 'abbaye/exterieur/pignon-nord':['pairs/20_merveille_cloitre-pignon-transept.jpg','pairs/04_ext_nord-ouest.jpg'],
 'abbaye/exterieur/transept-nord':['pairs/20_merveille_cloitre-pignon-transept.jpg'],
 'abbaye/exterieur/nef-flancs':['pairs/04_ext_nord-ouest.jpg','pairs/20_merveille_cloitre-pignon-transept.jpg'],
 'abbaye/exterieur/facade-ouest-terrasse':['pairs/03_ext_ouest.jpg','pairs/12_terrasse_facade-ouest.jpg','pairs/13_terrasse_parvis-escalier.jpg','pairs/14_terrasse_vers-la-baie.jpg','renders/ext_ouest_flanc-occidental.jpg'],
 'abbaye/exterieur/merveille-faces':['pairs/21_merveille_ext-nord.jpg','renders/merveille_ext-nord_model10.jpg','renders/ext_nord_pleine-mer.jpg'],
 'abbaye/exterieur/vues-generales-abbaye':['pairs/01_ext_baie-sud.jpg','pairs/02_ext_aerien-sud-est.jpg'],
 'abbaye/interieur/eglise-nef':['pairs/15_abbatiale_nef-romane.jpg'],'abbaye/interieur/choeur-deambulatoire':['pairs/16_abbatiale_choeur-gothique.jpg'],
 'abbaye/interieur/cloitre':['pairs/18_merveille_cloitre-galerie.jpg','pairs/19_merveille_cloitre-quinconce.jpg'],
 'abbaye/interieur/refectoire':['renders/merveille_refectoire.jpg'],'abbaye/interieur/crypte-gros-piliers':['pairs/09_fondations_gros-piliers.jpg'],
 'abbaye/interieur/salle-des-hotes':['pairs/10_fondations_salle-des-hotes-cheminees.jpg','pairs/11_fondations_salle-des-hotes-nefs.jpg'],
 'portes-chatelet-grand-degre/chatelet':['pairs/23_montee_chatelet.jpg'],'portes-chatelet-grand-degre/grand-degre':['pairs/24_montee_grand-degre-marches.jpg'],
 'portes-chatelet-grand-degre/belle-chaise-salle-des-gardes':['pairs/25_montee_salle-des-gardes.jpg'],'portes-chatelet-grand-degre/porte-du-roy':['pairs/06_village_porte-du-roy.jpg'],
 'village/grande-rue':['pairs/05_village_grande-rue.jpg'],'remparts/tour-gabriel':['pairs/07_village_tour-gabriel.jpg'],'village/saint-pierre-cimetiere':['pairs/08_village_saint-pierre.jpg'],
}
RUE={
 'village/grande-rue':['Grande-Rue-photo-avant-apres.jpg','haut-photo-avant-apres.jpg','zones/haut','zones/maisons'],
 'portes-chatelet-grand-degre/avancee-boulevard':['entree-photo-avant-apres.jpg','avancee-avant-apres.jpg','zones/entree','zones/avancee'],
 'portes-chatelet-grand-degre/porte-du-roy':['entree-photo-avant-apres.jpg','zones/entree'],
 'remparts/chemin-de-ronde':['remparts-photo-avant-apres.jpg','zones/remparts'],'remparts/enceinte-fanils':['fanils-avant-apres.jpg','zones/fanils'],
 'village/ruelles-escaliers':['venelles-avant-apres.jpg','zones/venelles'],'village/toits-du-bourg':['silhouette-photo-avant-apres.jpg','zones/silhouette'],
 'village/maisons-remarquables':['maisons-avant-apres.jpg','zones/maisons','zones/interieurs-a','zones/interieurs-b','zones/interieurs-existants'],
 'abbaye/interieur/grande-roue-poulain':['poulain-avant-apres.jpg','zones/poulain'],'abbaye/exterieur/facade-ouest-terrasse':['ouest-avant-apres.jpg','zones/ouest'],
}
LIDAR=json.load(open(R+'/tools/lidar_notes.json')) if os.path.exists(R+'/tools/lidar_notes.json') else {}
def directions(its,part):
    if part.startswith('abbaye/interieur'): return "Intérieur : les directions de prise de vue ne sont pas géolocalisables (GPS Commons inutilisable en intérieur). Les vues sont rattachées à un sous-lieu (colonne sub_location du manifest)."
    sec=collections.Counter(i['sector'] for i in its if i['sector'])
    hd=collections.Counter(i['heading'].split(' ')[0] for i in its if i['heading'] and i['src_kind']!='panoramax')
    L=[]
    if sec: L.append('Secteur de la caméra par rapport au Mont (GPS Commons/Panoramax, caméra à plus de 60 m du centre ; indicatif, GPS à ±10–50 m) : '+', '.join('%s:%d'%(k,sec[k]) for k in SECT if sec[k]))
    if hd: L.append('Caps EXIF connus : '+', '.join('%s:%d'%(k,v) for k,v in hd.most_common()))
    nv=sum(1 for i in its if i['src_kind']=='video-youtube')
    if nv: L.append("Images vidéo (%d) : orientation inconnue, déduite à l'œil ; voir la colonne flag du manifest."%nv)
    if sec:
        miss=[k for k in SECT if not sec[k]]
        L.append('**Secteurs sans photo GPS : '+(', '.join(miss) if miss else 'aucun')+'**')
    elif not hd: L.append('**Aucune donnée directionnelle (ni GPS ni cap).**')
    return '\n\n'.join(L)
def sub(part,it): return it['libpath'][len(part)+1:]
def build():
    man=[];summary={}
    for part,meta in P.items():
        its=BYP.get(part,[])
        d=os.path.join(R,part);os.makedirs(d,exist_ok=True)
        v,nph,ncert,nvid=verdict(its)
        cnt=collections.Counter(i['src_kind'] for i in its)
        n_sheet=sheet(its,d+'/contact_sheet.jpg')
        cc=[i for i in its if i['src_kind'] in('commons','panoramax')]
        sheet(cc,d+'/contact_sheet_cc.jpg')
        b5=best5([i for i in its if i['role']=='primaire'] or its)
        L=[]
        L.append('# %s\n'%meta['titre'])
        L.append('%s — verdict de couverture : **%s**%s\n'%(c(part),v.upper(),' (lacune connue du modèle)' if meta['gap'] else ''))
        L.append(meta['desc']+'\n')
        L.append('## Contenu par source\n')
        L.append('| Source | Images | Remarque |\n|---|---:|---|')
        L.append('| Wikimedia Commons (CC) | %d | dossier commons/ |'%cnt['commons'])
        L.append('| Commons : images extraites de vidéos CC | %d | dossier commons/ ; usage interne, non versionné |'%cnt['commons-video'])
        L.append('| Panoramax (CC BY-SA) | %d | dossier panoramax/ ; URL dans le manifest |'%cnt['panoramax'])
        L.append('| Images de vidéos YouTube | %d | dossier video/ ; **jamais versionnées**, URL + horodatage dans le manifest |'%cnt['video-youtube'])
        L.append('\nPhotos exploitables (Commons + Panoramax, hors « à confirmer ») : **%d** sur %d ; incertaines : %d.\n'%(ncert,nph,nph-ncert))
        L.append('## 5 meilleures références\n')
        if b5:
            for k,it in enumerate(b5,1): L.append('%d. %s — %s'%(k,c(sub(part,it)),why(it)))
            L.append("\n_Sélection automatique (rôle, confiance du classement, résolution, cap/GPS, netteté) puis vérifiée sur la planche ; à revalider à l'œil avant de s'y fier._")
        else: L.append('_Aucune image._')
        L.append('\n## Directions couvertes / manquantes\n')
        L.append(directions(its,part)+'\n')
        L.append('## Problèmes connus du modèle pour cette partie\n')
        L.append((meta['pb'] or "Aucun problème signalé pour cette partie ; vérifier quand même à l'œil.")+'\n')
        ex=[]
        for f in REPO.get(part,[]): ex.append('- branche %s : %s (planche réf. / rendu)'%(c('references/photo-benchmark'),c('Traverse/References/photos/benchmark/'+f)))
        for f in RUE.get(part,[]):
            if f.startswith('zones/'): ex.append('- branche %s : %s'%(c('rue-fidelite-photos'),c('Traverse/Construction/Rue/%s/RAPPORT.md'%f)))
            else: ex.append('- branche %s : %s'%(c('rue-fidelite-photos'),c('Traverse/Controle/Rue/'+f)))
        if ex: L.append('## Comparaisons déjà dans le dépôt\n');L.extend(ex);L.append('')
        lid=sorted(os.listdir(d+'/lidar')) if os.path.isdir(d+'/lidar') else []
        L.append('## LiDAR / relevé\n')
        L.append(LIDAR.get(part,"Pas d'analyse LiDAR dédiée à cette partie (non listée comme lacune). Vue d'ensemble : "+c('site/vues-aeriennes/lidar/lidar_overview_topdown.png')+'.'))
        for f in lid:
            if f.endswith('.png'): L.append('\n![%s](lidar/%s)'%(f,f))
        L.append('')
        unc=[i for i in its if uncertain(i)]
        if unc:
            L.append('## Images à confirmer (%d)\n'%len(unc))
            for i in sorted(unc,key=lambda i:i['libpath'])[:40]: L.append('- %s : %s'%(c(sub(part,i)),i['flag']))
            if len(unc)>40: L.append('- … (%d autres dans manifest_partie.csv)'%(len(unc)-40))
            L.append('')
        L.append("## Fichiers\n\n- %s : %d meilleures images, toutes sources (usage local ; contient des images YouTube). %s : même planche sans YouTube (versionnée). Légende : numéro, C=Commons, Cv=Commons-vidéo, P=Panoramax, V=YouTube, * = rôle secondaire, ? = à confirmer.\n- %s : une ligne par image (licence, URL, horodatage).\n- Les fichiers de commons/, panoramax/, video/ sont des liens physiques vers les originaux (pas de copie)."%(c('contact_sheet.jpg'),n_sheet,c('contact_sheet_cc.jpg'),c('manifest_partie.csv')))
        open(d+'/README.md','w').write('\n'.join(L)+'\n')
        pm=[]
        for it in its:
            ing=it['src_kind'] in('commons','panoramax')
            pm.append(dict(part=part,role=it['role'],confidence=it['conf'],flag=it['flag'],source=it['src_kind'],library_path=it['libpath'],
              git_path=('Traverse/References/par-zone/'+it['libpath']) if ing else '',in_git='oui' if ing else 'non',
              title=it['title'],author=it['author'],license=it['license'],license_url=it['license_url'],page_url=it['page_url'],image_url=it['image_url'],
              video_url=it['video_url'],timestamp=it['timestamp'],date_taken=it['date'],gps=it['gps'],blender_x=it['bx'],blender_y=it['by'],
              cam_sector=it['sector'],cam_dist_m=it['dist'],heading=it['heading'],view_type=it['view_type'],sub_location=it['sub'],width=it.get('w',''),height=it.get('h','')))
        man.extend(pm)
        if pm:
            with open(d+'/manifest_partie.csv','w',newline='') as fh:
                w=csv.DictWriter(fh,fieldnames=list(pm[0].keys()));w.writeheader();w.writerows(pm)
        summary[part]=dict(verdict=v,photos=nph,sure=ncert,video=nvid,cnt=dict(cnt),total=len(its),unc=len(unc),titre=meta['titre'],gap=meta['gap'])
    with open(R+'/manifest.csv','w',newline='') as fh:
        w=csv.DictWriter(fh,fieldnames=list(man[0].keys()));w.writeheader();w.writerows(man)
    json.dump(summary,open(R+'/tools/summary.json','w'),ensure_ascii=False,indent=1)
    return summary
if __name__=='__main__':
    s=build()
    for k,v in s.items(): print(v['verdict'],v['sure'],v['photos'],v['video'],v['unc'],k)
