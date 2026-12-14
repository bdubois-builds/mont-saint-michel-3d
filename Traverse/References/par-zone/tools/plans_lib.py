#!/usr/bin/env python3
"""Sources complémentaires (plans, coupes, élévations, cartes, orthophotos) : registre + application idempotente.
Usage : python3 plans_lib.py apply
Les items sont dans plans_items.json ; chaque item : id, source, kind, title, author, license, license_url, page_url,
image_url, date, file (chemin relatif à R/_plans_store, '' si référence URL seule), parts [[partie, role]], note, width, height."""
import json,os,csv,re,sys
from PIL import Image, ImageDraw
R='/workspace/msm-refs-par-zone'; T=R+'/tools'; STORE=R+'/_plans_store'
GP='Traverse/References/par-zone/'
BT=chr(96)
S=json.load(open(T+'/summary.json'))
def load(): return json.load(open(T+'/plans_items.json')) if os.path.exists(T+'/plans_items.json') else []
def save(items): json.dump(items,open(T+'/plans_items.json','w'),ensure_ascii=False,indent=1)
def put(items,it):
    items=[x for x in items if x['id']!=it['id']]; items.append(it); return items
def fname(it): return os.path.basename(it['file']) if it.get('file') else ''
def apply():
    items=load()
    srcs=set(i['source'] for i in items)
    byp={}
    for it in items:
        for part,role in it['parts']: byp.setdefault(part,[]).append((it,role))
    for part,lst in byp.items():
        d=R+'/'+part+'/plans'; os.makedirs(d,exist_ok=True)
        for it,role in lst:
            if not it.get('file'): continue
            dst=d+'/'+fname(it)
            if os.path.exists(dst): os.remove(dst)
            os.link(STORE+'/'+it['file'],dst)
            for ex in it.get('extra',[]):
                d2=d+'/'+os.path.basename(ex)
                if os.path.exists(d2): os.remove(d2)
                os.link(STORE+'/'+ex,d2)
    def rows_for(part,lst):
        out=[]
        for it,role in lst:
            has=bool(it.get('file')) and it.get('in_git',True)
            lp=part+'/plans/'+fname(it) if it.get('file') else ''
            out.append(dict(part=part,role=role,confidence=it.get('confidence','légende'),flag=it.get('note',''),
              source=it['source'],library_path=lp,git_path=(GP+lp) if has else '',in_git='oui' if has else 'non',
              title=it['title'],author=it.get('author',''),license=it.get('license',''),license_url=it.get('license_url',''),page_url=it.get('page_url',''),image_url=it.get('image_url',''),
              video_url='',timestamp='',date_taken=it.get('date',''),gps=it.get('gps',''),blender_x='',blender_y='',cam_sector='',cam_dist_m='',heading='',view_type=it['kind'],
              sub_location=it.get('sub',''),width=it.get('width',''),height=it.get('height','')))
        return out
    gcols=list(csv.DictReader(open(R+'/manifest.csv',encoding='utf-8')).fieldnames)
    for part,lst in byp.items():
        p=R+'/'+part+'/manifest_partie.csv'
        rd=csv.DictReader(open(p,encoding='utf-8')) if os.path.exists(p) else None; cols=(rd.fieldnames if rd else None) or gcols; rows=list(rd) if rd else []
        rows=[r for r in rows if r['source'] not in srcs]+rows_for(part,lst)
        w=csv.DictWriter(open(p,'w',newline='',encoding='utf-8'),fieldnames=cols,extrasaction='ignore'); w.writeheader(); w.writerows(rows)
    gp=R+'/manifest.csv'; rows=[r for r in csv.DictReader(open(gp,encoding='utf-8')) if r['source'] not in srcs]
    for part,lst in byp.items(): rows+=rows_for(part,lst)
    w=csv.DictWriter(open(gp,'w',newline='',encoding='utf-8'),fieldnames=gcols,extrasaction='ignore'); w.writeheader(); w.writerows(rows)
    for part,lst in byp.items():
        L=['<!-- PLANS-BEGIN -->','## Plans, coupes, élévations et autres sources (sources complémentaires)','']
        nprim=sum(1 for _,r in lst if r=='primaire')
        L.append('%d document(s), dont %d en rôle primaire. Dossier %splans/%s (liens physiques vers %s_plans_store/%s). Échelle : les planches de Corroyer portent une échelle graphique (barre en mètres) imprimée ; rien n est recalé ici, mesure sur la barre avant de t en servir et recoupe avec le LiDAR pour les hauteurs.'%(len(lst),nprim,BT,BT,BT,BT))
        L.append('')
        L.append('| Réf. | Type | Rôle | Source | Titre | Fichier | Licence |'); L.append('|---|---|---|---|---|---|---|')
        for it,role in sorted(lst,key=lambda x:(x[1]!='primaire',x[0]['source'],x[0]['id'])):
            f=('plans/'+fname(it)) if it.get('file') and it.get('in_git',True) else ('local seulement : '+it['file'] if it.get('file') else 'référence URL seule')
            L.append('| %s | %s | %s | %s | %s | %s | %s |'%(it.get('ref',it['id']),it['kind'],role,it['source'],it['title'].replace('|','/'),f,it.get('license','')))
        L.append('<!-- PLANS-END -->'); L.append('')
        p=R+'/'+part+'/README.md'; t=open(p,encoding='utf-8').read()
        t=re.sub(r'<!-- PLANS-BEGIN -->.*?<!-- PLANS-END -->\n*','',t,flags=re.S)
        blk='\n'.join(L)
        if '\n## Fichiers' in t: t=t.replace('\n## Fichiers','\n'+blk+'\n## Fichiers',1)
        else: t=t.rstrip()+'\n\n'+blk
        open(p,'w',encoding='utf-8').write(t)
    for part,lst in byp.items():
        fl=[(it,role) for it,role in sorted(lst,key=lambda x:(x[1]!='primaire',x[0]['id'])) if it.get('file') and it.get('in_git',True)][:24]
        if not fl: continue
        tw=260; cols=6; th=int(tw*1.1)+18
        Sh=Image.new('RGB',(cols*tw,((len(fl)+cols-1)//cols)*th),'white'); d=ImageDraw.Draw(Sh)
        for k,(it,role) in enumerate(fl):
            im=Image.open(STORE+'/'+it['file']); im.thumbnail((tw-4,th-20)); x=(k%cols)*tw; y=(k//cols)*th
            Sh.paste(im,(x+2,y+18)); d.text((x+3,y+3),('%s%s'%(it.get('ref',it['id']),'*' if role!='primaire' else ''))[:40],fill='red')
        Sh.convert('RGB').save(R+'/'+part+'/plans/contact_sheet_plans.jpg',quality=75)
    idx=R+'/INDEX.md'; t=open(idx,encoding='utf-8').read()
    t=re.sub(r'<!-- PLANS-INDEX-BEGIN -->.*?<!-- PLANS-INDEX-END -->\n*','',t,flags=re.S)
    prim={p:sum(1 for it,r in l if r=='primaire' and it['kind']!='photo') for p,l in byp.items()}
    tot={p:sum(1 for it,r in l if it['kind']!='photo') for p,l in byp.items()}
    newph={p:sum(1 for it,r in l if it['kind']=='photo' and 'confirmer' not in it.get('note','') and 'examiner' not in it.get('note','') and 'identifier' not in it.get('note','')) for p,l in byp.items()}
    def vph(n):
        return 'bon' if n>=12 else ('partiel' if n>=2 else 'aucun')
    def v1(p): return vph(S[p]['sure']+newph.get(p,0))
    def v2(p):
        v=v1(p); n=prim.get(p,0)
        up={'aucun':'partiel','partiel':'bon','bon':'bon'}
        return up[v] if n>=3 else v
    nb0={v:sum(1 for s in S.values() if s['verdict']==v) for v in('bon','partiel','aucun')}
    nbp={v:sum(1 for p in S if v1(p)==v) for v in('bon','partiel','aucun')}
    nb1={v:sum(1 for p in S if v2(p)==v) for v in('bon','partiel','aucun')}
    L=['<!-- PLANS-INDEX-BEGIN -->','## Sources complémentaires : plans, coupes, élévations, cartes, photos (9 déc. 2026)','',
       'Ajouts : planches de Corroyer (1877, domaine public), album Corroyer / Delmaet et Durandelle (1876), plans anciens, plan-relief, nouvelles photos Commons. Détail par partie dans %s<partie>/plans/%s et %s<partie>/README.md%s. Les documents sont dans %smanifest.csv%s (source différente de commons / panoramax / youtube ; colonne view_type : plan, coupe, élévation, vue, carte, photo, photo-maquette). À demander : %sdocuments/A_DEMANDER.md%s. Chronométrage : %sdocuments/TIMING_sources.md%s.'%((BT,)*10),'',
       '**Couverture.** Avant : bon %d, partiel %d, aucun %d (photos seulement). **Après ajout des nouvelles photos Commons** (mêmes seuils) : bon %d, partiel %d, aucun %d. **Avec documents** (règle : +1 niveau si la partie a au moins 3 documents primaires non photographiques : plan, coupe, élévation, vue, carte ; aide à la modélisation, pas couverture photographique) : bon %d, partiel %d, aucun %d.'%(nb0['bon'],nb0['partiel'],nb0['aucun'],nbp['bon'],nbp['partiel'],nbp['aucun'],nb1['bon'],nb1['partiel'],nb1['aucun']),'',
       '| Partie | Verdict avant | + photos ajoutées | Documents (primaires / total) | Verdict après photos | Verdict avec documents | Lacune |','|---|---|---:|---:|---|---|---|']
    for p in S:
        if p in byp: L.append('| [%s](%s/README.md) | %s | %d | %d / %d | %s | %s%s | %s |'%(p,p,S[p]['verdict'],newph.get(p,0),prim.get(p,0),tot.get(p,0),v1(p),v2(p),' ↑' if v2(p)!=S[p]['verdict'] else '','oui' if S[p]['gap'] else ''))
    L.append('<!-- PLANS-INDEX-END -->'); L.append('')
    blk='\n'.join(L)
    t=t.replace('\n## Ce qui manque vraiment','\n'+blk+'\n## Ce qui manque vraiment',1)
    json.dump(dict(avant=nb0,apres_photos=nbp,avec_documents=nb1,detail={p:dict(avant=S[p]['verdict'],photos=v1(p),docs=v2(p),new_photos=newph.get(p,0),docs_primaires=prim.get(p,0)) for p in S}),open(T+'/coverage_after.json','w'),ensure_ascii=False,indent=1)
    open(idx,'w',encoding='utf-8').write(t)
    print('items',len(items),'parties',len(byp),'avant',nb0,'apres photos',nbp,'avec docs',nb1)
if __name__=='__main__' and sys.argv[1:]==['apply']: apply()
