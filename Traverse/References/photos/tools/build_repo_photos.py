# build_repo_photos.py : remplit Traverse/References/photos/ dans le clone (manifestes, attributions, aperçus, planches, outils, benchmark)
import json, csv, os, shutil
R='/workspace/msm-references/'; D='/workspace/msm-repo/Traverse/References/photos/'
ZIP='msm-references-fullres.zip'; ROOT='msm-references-fullres/'
BT=chr(96)
os.makedirs(D,exist_ok=True)
m=json.load(open(R+'manifest.json'))
out=[]
for r in m:
    r=dict(r)
    r['preview']='previews/'+r['filename'][len('images/'):]
    r['release_asset']=ZIP
    r['release_path']=ROOT+r['filename']
    out.append(r)
json.dump(out,open(D+'manifest.json','w'),ensure_ascii=False,indent=1)
keys=list(out[0].keys())
with open(D+'manifest.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=keys); w.writeheader(); w.writerows(out)
def cell(s): return str(s).replace('|','\\|').replace('\n',' ')
L=['# Attributions des photos de référence','',
 'Chaque image du jeu (aperçu dans previews/, pleine résolution dans l’asset de release %s) est listée ci-dessous avec son auteur, sa licence et sa source. Les licences CC BY et CC BY-SA imposent de créditer l’auteur, d’indiquer la licence et de signaler les modifications (ici : redimensionnement et recompression JPEG). Les œuvres dérivées d’images CC BY-SA doivent être partagées sous la même licence.'%ZIP,'',
 'Les 89 images marquées « vidéo source » sont des images extraites de 2 vidéos Wikimedia Commons (CC BY 3.0), créditées à l’auteur de la vidéo, avec l’horodatage de l’extrait.','',
 '| Fichier | Auteur | Licence | Source |','|---|---|---|---|']
for r in out:
    s=r['video_url'] or r['source_url']
    if r['video_url'] and r['video_timestamp']: s+=' (t = %s)'%r['video_timestamp']
    lic=r['license']; lu=r.get('license_url','')
    L.append('| %s%s%s | %s | %s | %s |'%(BT,r['filename'][len('images/'):],BT,cell(r['author']),('[%s](%s)'%(cell(lic),lu)) if lu else cell(lic),s))
open(D+'ATTRIBUTION.md','w').write('\n'.join(L)+'\n')
for sub in ['previews','contact_sheets','tools','benchmark']:
    if os.path.exists(D+sub): shutil.rmtree(D+sub)
shutil.copytree(R+'previews',D+'previews'); shutil.copytree(R+'contact_sheets',D+'contact_sheets')
shutil.copytree(R+'tools',D+'tools',ignore=shutil.ignore_patterns('__pycache__'))
shutil.copytree(R+'benchmark/tools',D+'tools/benchmark',ignore=shutil.ignore_patterns('__pycache__'))
B=D+'benchmark/'; os.makedirs(B)
for f in ['BENCHMARK_RESULTS.md','benchmark_results.csv']: shutil.copy(R+'benchmark/'+f,B+f)
shutil.copytree(R+'benchmark/pairs',B+'pairs'); shutil.copytree(R+'benchmark/renders',B+'renders')
shutil.copy(R+'COVERAGE.md',D+'COVERAGE.md')
print('OK',len(out))
