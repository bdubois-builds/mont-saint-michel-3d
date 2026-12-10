# -*- coding: utf-8 -*-
import csv,re,os,json,math,sys
sys.path.insert(0,'/workspace/msm-refs-par-zone/tools')
from registry import P
R='/workspace/msm-refs-par-zone'
REF='/workspace/msm-references'
A='abbaye/exterieur/';I='abbaye/interieur/';G='portes-chatelet-grand-degre/';M='remparts/';V='village/';S='site/'
def rx(p,t): return re.search(p,t,re.I)
out=[]  # dict(source, key, part, role, conf, flag)
def add(src,key,part,role='primaire',conf='tag',flag=''):
    assert part in P,part
    out.append(dict(source=src,key=key,part=part,role=role,conf=conf,flag=flag))

# ---------- Commons ----------
OVR_AED={ # abbaye-exterieur-divers : idx -> ([parts],flag) ; classement a l'oeil (planches de verification)
 1:([A+'merveille-faces'],'Dortoir (titre) - mur a porte cintree ; face a confirmer'),2:([A+'merveille-faces'],''),3:([A+'fleche-tour-croisee'],''),
 4:(['documents/details-decor'],'blason'),5:([A+'fleche-tour-croisee'],''),6:([A+'vues-generales-abbaye'],'passage a tourelle/escalier, a identifier'),
 7:(['documents/plans-gravures'],'plan Corroyer'),8:([I+'eglise-nef'],'interieur mal classe ; nef ou chaeur a confirmer'),
 9:([A+'merveille-faces'],'contreforts moussus vus d\'en bas'),10:([A+'merveille-faces'],'a confirmer'),11:([A+'merveille-faces'],'passerelle entre contreforts, a confirmer'),
 12:([A+'vues-generales-abbaye'],'tour romane + porte, bras de transept ? a confirmer'),13:([G+'grand-degre'],'escalier voute ; a confirmer'),
 14:([I+'cloitre'],'galerie du cloitre'),15:([A+'fleche-tour-croisee'],''),16:([A+'vues-generales-abbaye'],''),17:([A+'merveille-faces'],'basse resolution'),
 18:([S+'bois-nord-rochers'],'rocher sous les remparts ; secteur a confirmer'),19:([A+'vues-generales-abbaye'],'cap NO'),
 20:([A+'tourelle-escalier',A+'fleche-tour-croisee'],'tourelle ronde a toit conique visible a la base de la tour ; excellente'),
 21:([S+'bois-nord-rochers',A+'merveille-faces'],'rocher + mur ; secteur a confirmer'),22:([A+'fleche-tour-croisee'],'silhouette de la fleche'),
 23:([A+'merveille-faces'],''),24:([A+'chevet-arcs-boutants'],'details de pinacles/gargouilles'),25:([A+'vues-generales-abbaye'],'abbaye vue depuis les remparts'),
 26:([A+'merveille-faces'],'face nord vue de la mer (tag Tombelaine)'),27:([A+'merveille-faces',S+'bois-nord-rochers'],'mur sur rocher + escalier ; a confirmer'),
 28:([A+'vues-generales-abbaye'],''),29:([A+'merveille-faces'],'a confirmer'),30:([A+'vues-generales-abbaye'],''),31:([A+'merveille-faces'],''),
 32:([V+'maisons-remarquables'],'maison a encorbellement'),33:([A+'vues-generales-abbaye'],''),34:([A+'fleche-tour-croisee'],''),
 35:([A+'fleche-tour-croisee'],'tour a tourelle ? a confirmer'),36:([A+'vues-generales-abbaye'],''),
 37:([A+'merveille-faces'],''),38:([A+'merveille-faces'],'a confirmer'),39:([A+'vues-generales-abbaye'],''),40:([A+'vues-generales-abbaye'],''),
 41:([A+'merveille-faces'],'batiment a fenetres romanes ; logis/Aquilon ? a confirmer'),42:([A+'merveille-faces'],''),
 43:([A+'pignon-nord'],'pignon vu a travers les arbres ; candidat, a confirmer'),44:([A+'tourelle-escalier',A+'fleche-tour-croisee'],'tour + tourelle ; candidat a confirmer'),
 45:([G+'grand-degre'],'escalier entre murs ; a confirmer'),46:([A+'merveille-faces'],''),47:([A+'vues-generales-abbaye'],'contre-jour'),
 48:([A+'vues-generales-abbaye'],''),49:([A+'chevet-arcs-boutants'],'noir et blanc, chevet/nef vus d\'en bas ; a confirmer'),
 50:([A+'vues-generales-abbaye'],'batiment roman colore ; a identifier'),51:([V+'toits-du-bourg',A+'vues-generales-abbaye'],'maisons du bourg et abbaye'),
 52:([A+'nef-flancs'],'portail roman ; porte nord/sud a confirmer'),53:([A+'toitures-vues-hautes'],'toits d\'ardoise et tour'),
 54:([M+'chemin-de-ronde'],'tour ronde ; nom de la tour a identifier'),55:([A+'merveille-faces'],'long mur face a la mer'),
 56:([A+'tourelle-escalier',A+'fleche-tour-croisee'],'tour + tourelle ; candidat a confirmer'),57:([A+'merveille-faces'],'contrefort vu d\'en bas'),
 58:([G+'chatelet'],'entree ; fisheye ; a confirmer'),59:([A+'merveille-faces'],'tour jaune ; a confirmer'),60:([A+'vues-generales-abbaye'],''),
 61:([A+'merveille-faces'],''),62:([A+'facade-ouest-terrasse'],'portail gothique + tour ; a confirmer'),63:([A+'vues-generales-abbaye'],''),
 64:([A+'vues-generales-abbaye'],'cap O'),65:([A+'vues-generales-abbaye'],''),66:([A+'merveille-faces'],'a confirmer'),67:([A+'vues-generales-abbaye'],''),
 68:([A+'vues-generales-abbaye'],'avec tour de rempart'),69:([A+'vues-generales-abbaye'],'vue lointaine cap NO'),70:([A+'vues-generales-abbaye'],''),71:([A+'vues-generales-abbaye'],'a confirmer'),
}
def commons(rows):
    for r in rows:
        key=r['filename']; slug=r['location_slug']; sub=r['sub_location']; feat=r['notable_features']; title=r['title']; desc=r['description']
        idx=int(re.search(r'_(\d+)\.',key).group(1)); txt=' '.join([title,desc[:400],feat,sub])
        low=txt.lower()
        a=lambda p,role='primaire',conf='tag',flag='':add('commons',key,p,role,conf,flag)
        if slug=='exterieur-vue-baie':
            if rx(r'gr[eè]ve|estran',sub): a(S+'greve-chaussee-passerelle')
            else: a(S+'vues-lointaines-baie')
        elif slug=='aerien': a(S+'vues-aeriennes')
        elif slug=='nuit': a(S+'nuit')
        elif slug=='passerelle-barrage': a(S+'greve-chaussee-passerelle')
        elif slug=='village-portes-entree':
            if rx(r'Roy',sub): a(G+'porte-du-roy'); a(M+'tour-du-roi','secondaire','tag','porte et tour voisines')
            else: a(G+'avancee-boulevard')
        elif slug=='village-grande-rue':
            if sub.startswith('Toits'): a(V+'toits-du-bourg')
            elif sub.startswith('Bourg de nuit'): a(V+'grande-rue','primaire','tag','rue non precisee'); a(S+'nuit','secondaire')
            elif rx(r'Tiphaine|Poulard|presbyt|Artichaut|Truie|Vieux logis',sub): a(V+'maisons-remarquables'); a(V+'grande-rue','secondaire')
            elif sub.startswith('Bourg : ruelles'): a(V+'ruelles-escaliers','primaire','tag','emplacement exact a confirmer')
            elif sub.startswith('Bourg (rue'):
                if rx(r'roof|toit|rampart|rempart|view from|vue sur',low): a(V+'toits-du-bourg','primaire','titre','vue de dessus/depuis remparts')
                elif rx(r'stair|escalier|steps|alley|ruelle|venelle|lane',low): a(V+'ruelles-escaliers','primaire','titre')
                else: a(V+'grande-rue','primaire','tag','rue ou facade non precisee')
            elif rx(r'venelle|ruelle|escalier|stair|steps|alley',title.lower()): a(V+'ruelles-escaliers','primaire','titre'); a(V+'grande-rue','secondaire')
            else: a(V+'grande-rue')
            if r['time_of_day'].startswith('nuit') and not sub.startswith('Bourg de nuit'): a(S+'nuit','secondaire')
        elif slug=='village-saint-pierre-cimetiere': a(V+'saint-pierre-cimetiere')
        elif slug=='remparts-tours':
            m=[('Boucle','tour-boucle'),('Gabriel','tour-gabriel'),('Reine','tour-de-la-reine'),('du Nord','tour-du-nord'),('Libert','tour-de-la-liberte'),('Basse','tour-basse'),('Roy','tour-du-roi'),('Arcade','tour-de-l-arcade'),('Fanils','enceinte-fanils')]
            for k,p in m:
                if k in sub: a(M+p); break
            else: a(M+'chemin-de-ronde','primaire','tag' )
        elif slug=='jardins': a(V+'jardins')
        elif slug=='chapelle-saint-aubert': a(V+'chapelle-saint-aubert')
        elif slug=='montee-chatelet-grand-degre':
            if 'Belle-Chaise' in sub: a(G+'belle-chaise-salle-des-gardes')
            elif 'Citerne' in sub: a(I+'aumonerie-citerne')
            elif sub.startswith('Ch\u00e2telet') and 'Degr' not in sub: a(G+'chatelet')
            elif sub.startswith('Ch\u00e2telet / Grand'): a(G+'chatelet'); a(G+'grand-degre','secondaire')
            else: a(G+'grand-degre','primaire','tag','Cour/escaliers a confirmer' if 'confirmer' in sub else '')
        elif slug=='terrasse-ouest-facade': a(A+'facade-ouest-terrasse')
        elif slug=='abbatiale-exterieur-fleche':
            n=idx
            if n in (26,30,33): a(A+'pignon-nord','primaire','visuel','pignon nord a rose vu depuis le cloitre'); a(A+'transept-nord','secondaire','visuel')
            elif n in (21,36): a(A+'nef-flancs','primaire','visuel','flanc nord de la nef vu depuis le cloitre'); a(A+'transept-nord','secondaire','visuel')
            elif n in (10,11,16): a(A+'nef-flancs','primaire','titre','cote nord vu du cloitre ; a verifier'); a(A+'transept-nord','secondaire','titre')
            elif n in (29,32): a(A+'nef-flancs','primaire','visuel','porte nord')
            elif n in (25,35,38): a(A+'nef-flancs','primaire','visuel','facade/porte sud')
            elif n==20: a(A+'tourelle-escalier','primaire','visuel','tourelle ronde a toit conique a la base de la tour (clocher sud-ouest)'); a(A+'fleche-tour-croisee','secondaire','visuel')
            elif n==15: a(A+'fleche-tour-croisee','primaire','titre','clocher nord-ouest'); a(A+'tourelle-escalier','secondaire','visuel','tourelle a confirmer')
            elif n in (81,82): a(A+'transept-nord','primaire','tag','vu depuis le cloitre (video Commons)'); a(A+'fleche-tour-croisee','secondaire')
            elif n in (41,42,43): a(A+'chevet-arcs-boutants','primaire','tag','video Commons'); a(A+'fleche-tour-croisee','secondaire')
            elif n in (39,40): a(A+'vues-generales-abbaye')
            elif 'chevet' in feat or 'arcs-boutants' in feat: a(A+'chevet-arcs-boutants','primaire','tag'); 
            elif 'flèche' in feat or 'statue' in feat: a(A+'fleche-tour-croisee')
            else: a(A+'vues-generales-abbaye','primaire','tag','sans element precis')
        elif slug=='abbaye-exterieur-divers':
            ps,fl=OVR_AED[idx]
            for k,p in enumerate(ps): a(p,'primaire' if k==0 else 'secondaire','visuel',fl)
        elif slug=='merveille-exterieur':
            a(A+'merveille-faces','primaire','tag','face nord (tag Merveille) ; orientation non verifiee' if idx>15 else '')
            if 'jardin' in feat: a(V+'jardins','secondaire')
        elif slug=='abbatiale-interieur':
            if 'Nef' in sub: a(I+'eglise-nef')
            elif 'Transept' in sub: a(I+'transept-croisee')
            elif 'Mobilier' in sub or 'Orgue' in sub: a(I+'eglise-mobilier-details')
            elif 'Chœur' in sub and 'nef' in sub: a(I+'choeur-deambulatoire','primaire','tag','choeur ET nef'); a(I+'eglise-nef','secondaire')
            elif 'Chœur' in sub: a(I+'choeur-deambulatoire')
            else:
                if rx(r'choir|ch[oœ]ur|gothic|chevet|ambulat|apse|rayonn',low): a(I+'choeur-deambulatoire','primaire','titre','intérieur non précisé -> choeur par mots-cles')
                elif rx(r'nave|nef|romanesque|romane',low): a(I+'eglise-nef','primaire','titre')
                else: a(I+'eglise-nef','primaire','tag','interieur non precise ; nef ou choeur ?')
        elif slug=='merveille-cloitre': a(I+'cloitre')
        elif slug=='merveille-refectoire': a(I+'refectoire')
        elif slug=='merveille-salle-des-chevaliers': a(I+'salle-des-chevaliers')
        elif slug=='fondations-salle-des-hotes': a(I+'salle-des-hotes')
        elif slug=='fondations-crypte-gros-piliers': a(I+'crypte-gros-piliers')
        elif slug=='abbaye-autres-salles':
            if 'Notre-Dame-sous-Terre' in sub: a(I+'crypte-notre-dame-sous-terre')
            elif 'Saint-Martin' in sub or 'Saint-Étienne' in sub: a(I+'crypte-saint-martin')
            elif 'Promenoir' in sub: a(I+'promenoir-des-moines')
            elif 'Aumônerie' in sub: a(I+'aumonerie-citerne')
            elif 'Grande roue' in sub: a(I+'grande-roue-poulain')
            else: a(I+'salles-diverses','primaire','tag',('salle non identifiee' if 'confirmer' in sub else ''))
        else: raise Exception(slug)

# ---------- Panoramax ----------
def panoramax():
    idx=json.load(open(R+'/_sources/pano_index.json'))
    vues={v['photo']:v for v in json.load(open(R+'/_sources/pano_vues.json'))}
    for e in idx:
        key='panoramax_%s_%s.jpg'%(e['id'],e['photo'][:8])
        z=e['zone'];v=vues.get(e['photo'],{});voie=v.get('voie','')
        a=lambda p,role='primaire',conf='tag',flag='':add('panoramax',key,p,role,conf,flag)
        if z in('grande-rue-basse','haut'): a(V+'grande-rue','primaire','tag','zone du releve : '+z)
        elif z=='remparts':
            if 'Libert' in voie: a(M+'tour-de-la-liberte'); a(M+'chemin-de-ronde','secondaire')
            else: a(M+'chemin-de-ronde','primaire','tag','zone du releve : remparts/Barbacane')
        elif z=='entree':
            if 'Roy' in voie: a(G+'porte-du-roy')
            else: a(G+'avancee-boulevard')
        elif z=='silhouette': a(V+'toits-du-bourg','primaire','tag','vue depuis la baie'); a(S+'vues-lointaines-baie','secondaire')
        elif z=='venelles': a(V+'ruelles-escaliers')
        else: raise Exception(z)

# ---------- Frames video (YouTube) ----------
def video():
    rows=list(csv.DictReader(open('/workspace/msm-video-refs/frames.csv')))
    for r in rows:
        zone=r['zone'][:2]; v=r['video_key']; t=float(r['t_sec']); key=r['zone']+'/'+r['file']
        a=lambda p,role='primaire',flag='':add('video-youtube',key,p,role,'plage-video',flag)
        def many(ps,flag=''):
            for k,p in enumerate(ps): a(p,'primaire' if k==0 else 'secondaire',flag)
        if zone=='01':
            if v=='gopro':
                if t<30: many([A+'fleche-tour-croisee',A+'nef-flancs'],'drone FPV fisheye ; flanc a confirmer')
                elif 60<t<61.5: many([A+'tourelle-escalier',A+'chevet-arcs-boutants'],'tourelle conique visible ; a confirmer')
                elif t<60: many([A+'merveille-faces'],'batiments/murs sous l\'abbaye ; a confirmer')
                else: many([A+'chevet-arcs-boutants',A+'fleche-tour-croisee'],'FPV fisheye')
            elif v=='dsnap':
                if t>=90: many([A+'tourelle-escalier',A+'fleche-tour-croisee',A+'nef-flancs'],'flanc sud de la nef, petite tourelle a la base de la tour')
                else: many([A+'fleche-tour-croisee',A+'nef-flancs',A+'chevet-arcs-boutants'],'drone ; couleurs tres etalonnees')
            elif v=='wanaii':
                if t<95: many([A+'pignon-nord',A+'transept-nord',A+'transept-sud'],'pignon a rose ; nord ou sud A CONFIRMER')
                else: many([A+'chevet-arcs-boutants',A+'fleche-tour-croisee'],'drone')
        elif zone=='02':
            many([A+'toitures-vues-hautes'+''],'')
            if v=='gopro' and 96<t<98: a(A+'merveille-faces','secondaire','cour vue d\'en haut ; a confirmer')
            if v in('dsnap','mti','gopro'): a(S+'vues-aeriennes','secondaire','')
        elif zone=='03':
            a(V+'toits-du-bourg')
            if v in('mti','wanaii','gopro') and (v!='gopro' or t<60 or t>85) : a(M+'remparts-cote-mer','secondaire','')
            a(S+'vues-aeriennes','secondaire','') if v in('mti','dsnap') else None
        elif zone=='04':
            a(M+'chemin-de-ronde')
            if v in('mb10','gopro') or (v=='h6zp'): a(V+'ruelles-escaliers','secondaire','')
        elif zone=='05':
            if v=='qfp2' and t<485: a(M+'chemin-de-ronde',flag='vues de rempart')
            elif v=='gopro': a(V+'grande-rue'); a(V+'ruelles-escaliers','secondaire')
            else: a(V+'grande-rue')
        elif zone=='06':
            if (v=='ovri' and t<141) or (v=='h6zp' and t<1006): many([G+'avancee-boulevard'],'portes d\'entree ; Roy/Boulevard a confirmer')
            else: many([G+'grand-degre',G+'chatelet'],'montee Grand Degre ; Chatelet a confirmer')
        elif zone=='07':
            if (v=='mb10' and t>=580) or (v=='ovri' and t>=540 and t<560): many([V+'saint-pierre-cimetiere',V+'ruelles-escaliers'],'zone Saint-Pierre a confirmer')
            else: many([V+'ruelles-escaliers'],'ruelles hautes / murs de soutenement')
        elif zone=='08': a(A+'facade-ouest-terrasse')
        elif zone=='09': many([I+'eglise-nef',I+'choeur-deambulatoire'],'interieur eglise, nef ou choeur a confirmer')
        elif zone=='10':
            if v=='h6zp':
                if t<2330: a(I+'cloitre')
                elif t<2380: a(I+'refectoire',flag='plage approximative')
                else: many([I+'salle-des-chevaliers',I+'salle-des-hotes'],'salle voutee d\'ogives ; laquelle a confirmer')
            elif v=='ovri': a(I+'cloitre')
            elif v=='qfp2':
                if t<235: a(I+'cloitre')
                elif t<250: a(I+'refectoire',flag='plage approximative')
                else: many([I+'salle-des-chevaliers',I+'salle-des-hotes'],'a confirmer')
        elif zone=='11':
            if (v=='h6zp' and 2575<t<2645) or (v=='qfp2' and 270<t<290): many([I+'grande-roue-poulain',I+'salles-diverses'],'roue / salles basses')
            else: many([I+'salles-diverses'],'crypte ou salle basse a identifier')
        elif zone=='12':
            a(S+'greve-chaussee-passerelle')
            if v=='hobby': a(S+'vues-aeriennes','secondaire','')
        elif zone=='13':
            if v=='ovri' and t<2200:
                many([S+'bois-nord-rochers'],'sentier au pied des remparts/Merveille ; secteur a confirmer')
                if 2178<t<2192: a(A+'merveille-faces','secondaire','contreforts vus d\'en bas ; a confirmer')
            elif v=='h6zp': a(A+'vues-generales-abbaye')
            else: a(M+'chemin-de-ronde')

if __name__=='__main__':
    rows=list(csv.DictReader(open(REF+'/manifest.csv')))
    commons(rows); panoramax(); video()
    with open(R+'/tools/assignments.csv','w',newline='') as fh:
        w=csv.DictWriter(fh,fieldnames=['source','key','part','role','conf','flag']);w.writeheader();w.writerows(out)
    import collections
    c=collections.Counter((o['part']) for o in out)
    print(len(out),len(c))
    for k,v in sorted(c.items()):print(v,k)
    miss=[p for p in P if p not in c];print('vides:',miss)
