from pathlib import Path as P
import hashlib,os,json,shutil,sys,csv,re
out=P('.') if P('Donnees/Vues.json').exists() else P('Livre')
baseURL='https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/V59/'
def h(p):
 with P(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def lire(p):return json.loads(P(p).read_text())
def ecrire(p,d):
 p=P(p)
 p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(json.dumps(d,indent=1,ensure_ascii=False)+'\n')
def copie(p,d=None):
 p=P(p);d=out/(p if d is None else d)
 d.parent.mkdir(parents=True,exist_ok=True)
 if d.exists():
  assert h(p)==h(d),p
 else:os.link(p,d)
def csv_table(p,lignes,champs=None):
 p=out/p;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('w',encoding='utf-8-sig',newline='')as f:
  w=csv.DictWriter(f,fieldnames=champs or list(lignes[0]),extrasaction='ignore');w.writeheader();w.writerows(lignes)
def sources():
 v=P('../Accords-V58/Livre')
 copie(v/'DROITS.md','DROITS.md')
 for p in (v/'Droits').iterdir():
  if p.is_file():copie(p,p.relative_to(v))
 copie('Bureau/restaurer.py','telecharger.py')
 copie('Controle/Fusions.json')
 copie('References/Positions.csv','Donnees/Positions.csv')
 rows=list(csv.DictReader(open('References/Inventaire.csv',encoding='utf-8-sig')))
 csv_table('Donnees/Corpus.csv',rows,['id','theme','nature','localisation','titre','auteur','licence','conditions','source','timecode','date','sha256','lecture','prudence'])
 tab=lire('Bureau/temoins.json')
 refs={p['src']:p for ps in tab.values()for p in ps}
 ecrire(out/'Donnees/Photographies.json',sorted(refs.values(),key=lambda r:r['src']))
 assert sorted(str(p.relative_to(out))for p in (out/'References').glob('*.jpg'))==sorted(refs)
 doc=['# Le village · Crédits des photographies','','Les photographies sont indépendantes des maillages. Les aperçus sont redimensionnés et recompressés. Les photographies et leurs aperçus restent sous les licences des auteurs. Les fichiers reçus, leurs empreintes et les liens vers les originaux sont détaillés dans Donnees/Photographies.json.','']
 for n in sorted(refs):
  r=refs[n];assert h(out/n)==r['sha256'],n
  doc.append(f"- {P(n).stem} · [{r['titre']}]({r['url'].replace(')','%29').replace('(','%28')}) · {r['auteur']} · [{r['licence']}]({r['licence_url']})")
 doc+=['','## Films étudiés','','Les images des films ne sont pas intégrées à cette édition. Leurs photogrammes ont servi à examiner les pentes, les pignons, les souches, les escaliers et les jardins.','']
 for r in rows:
  if r['id'] in ('P224','P443'):
   doc.append(f"- [{r['titre'].split(' @')[0]}]({r['source'].replace(')','%29').replace('(','%28')}) · {r['auteur']} · [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/)")
 doc+=['','Les positions de rue proviennent des prises Panoramax et des notices du projet. Les identifiants, auteurs et liens sont consignés dans Donnees/Positions.csv. Le repère local correspond au Lambert-93, avec origine en (367760, 6846810). Le sens du cap est indicatif. Les axes publics restent sous ODbL, [© contributeurs OpenStreetMap](https://www.openstreetmap.org/copyright). Voir aussi les mentions IGN, Poly Haven et les crédits des maquettes antérieures dans Droits.','']
 (out/'Droits/Village.md').write_text('\n'.join(doc))
def releves():
 f=lire('Controle/ravalement.json')['maisons'];t=lire('Controle/toits.json')['details']
 tab=[]
 for k,v in sorted(t.items()):
  a=f.get(v['source'],{})
  tab.append(dict(id=k,nom=v['source'],couverture='ardoise antérieure' if v['pureau_V30'] else 'ardoise V59' if v.get('ardoises') else 'zinc',
      zinc_m2=v['zinc_m2'],ardoise_m2=v['ardoise_m2'],ardoises_v59=v.get('ardoises',0),**{n:a.get(n,0)for n in 'mesures rejets voilages jardinieres barres petits_chassis'.split()}))
 csv_table('Donnees/Maisons.csv',tab)
 a=lire('Controle/voies.json')['audit']
 csv_table('Donnees/Rues.csv',a['releve'],'id nom type longueur_m points support_axe support_proche support_axe_et_2_cotes ecart_median_m ecart_max_m'.split())
 for n in ['voies','toits','ravalement','pans','logis','auberge','eglise']:
  copie('Controle/'+n+'.json')
 copie('Controle/Demeures.blend','Village/Scenes/Demeures.blend')
 for p in sorted(P('Atelier').iterdir()):
  if p.suffix in ('.py','.json') and p.name!='essai.py':copie(p)
if __name__=='__main__' and out!=P('.'):
 sources();releves()
