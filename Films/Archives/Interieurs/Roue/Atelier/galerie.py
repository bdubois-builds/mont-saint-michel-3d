"""Galerie statique hors ligne. Les clichés gardent leurs crédits et licences."""
from pathlib import Path
from base64 import b64encode
from html import escape
import ast,csv,sys
p=Path(__file__).resolve().parent.parent
ref=p.parent/'Mont-Saint-Michel/Traverse/References/par-zone'
photos={int(r['libpath'][-7:-4]):r for r in csv.DictReader(open(p/'References.csv'))}
v=ast.parse((p/'Atelier/roue.py').read_text())
vues=ast.literal_eval(next(t.value for t in v.body if isinstance(t,ast.Assign) and t.targets[0].id=='CADRES'))
def src(f):
    return 'data:image/jpeg;base64,'+b64encode(f.read_bytes()).decode('ascii')
def numero(i):
    return f'{i:02d}'
def photo(j):
    a=photos[j]
    nom=escape(a['author'].split(' from ')[0])
    return f"""<figure class="ref"><img loading="lazy" alt="{escape(a['title'])}" src="{src(ref/a['libpath'])}">
    <figcaption>Photo {j:03d} · <a href="{escape(a['page_url'])}">{nom}</a> · <a href="{escape(a['license_url'])}">{a['license']}</a></figcaption></figure>"""
def vue(i):
    nom=escape(vues[i-1][0])
    return f"""<figure><img loading="{'eager' if i==1 else 'lazy'}" alt="Vue 3D, {nom}" src="{src(p/'Rendus'/f'Vue-{i:02d}.jpg')}">
    <figcaption>Blender {i:02d} · {nom}</figcaption></figure>"""
def cadre(j):
    return f'<figure><img loading="lazy" alt="Image {j}" src="{src(p/"Cadrages"/f"Image-{j:03d}.jpg")}"><figcaption>Image {j:03d}</figcaption></figure>'
page="""<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>La salle de la Roue · Mont-Saint-Michel</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#14211f;color:#f4ecdb;font:16px/1.55 system-ui,sans-serif}main,header,footer,nav div{max-width:1230px;width:91%;margin:auto}header{padding:40px 0 18px}h1,h2{font:normal clamp(2.6rem,5.5vw,5.2rem)/1.08 Georgia,serif;letter-spacing:-.04em;margin:12px 0 20px}h2{font-size:clamp(1.85rem,3.2vw,3rem)}h3{font-weight:450;font-size:1.1rem}p{color:#c6d2ce;max-width:70ch;margin:8px 0 26px}.k,nav{font-size:.75rem;text-transform:uppercase;letter-spacing:.12em;font-weight:650;color:#e8ac79}a{color:inherit;text-underline-offset:4px}a:hover{color:#fff}nav{background:#14211ff5;position:sticky;top:0;border-block:1px solid #465550;z-index:3}nav div{display:flex;gap:28px;align-items:center;padding:15px 0}nav a{text-decoration:none}section{padding:45px 0 32px;scroll-margin-top:3rem;border-bottom:1px solid #445652}figure{margin:0;min-width:0}figcaption{font-size:13px;color:#e2c4a7;padding:.56rem 0 1rem}.ref figcaption{color:#afd1ca}img{width:100%;height:auto;display:block}.duo,.serie,.film{display:grid;grid-template-columns:1fr 1fr;gap:1.5rem;margin:18px 0 30px}.duo img{height:clamp(360px,48vw,730px);object-fit:contain;background:#0c1514}.duo.large{grid-template-columns:2fr 3fr}.duo.large img{height:clamp(320px,35vw,480px)}footer{padding:36px 0 80px;font-size:.87rem;color:#c6d2ce}
@media(max-width:690px){header{padding:24px 0 0}nav div{gap:16px;letter-spacing:.045em;font-size:.715rem}.duo,.serie,.duo.large{display:block}.duo img,.duo.large img{height:auto;max-height:80vh}.film{gap:10px}section{padding:25px 0 12px}figcaption{font-size:12px}p{font-size:15px}}
</style>
<header id="debut"><div class="k">La Traversée &nbsp; / &nbsp; Mont-Saint-Michel &nbsp; / &nbsp; 10</div><h1>La salle de la Roue</h1>
<p>Sous la plateforme du Saut-Gaultier, un grand treuil de bois occupe la travée centrale. La corde conduit le regard vers la rampe qui servait à monter les provisions.</p></header>
<nav><div><a href="#seuil">Seuil</a><a href="#reperes">Photos et 3D</a><a href="#matiere">Détails</a><a href="#plans">Caméras</a></div></nav><main>"""
page+='<section id="seuil">'+vue(1)+vue(10)+'</section>'
page+='<section id="reperes"><div class="k">01 &nbsp; / &nbsp; Cinq comparaisons</div><h2>De la photographie au modèle</h2><p>Les angles et les focales diffèrent. Les dimensions de la roue et des passages ont été estimées à partir du plan de Corroyer et des huit photographies du projet.</p>'
for j,i in [(40,11),(47,12),(42,4),(43,2),(45,8)]:
    page+=f'<div class="duo{" large" if i<10 else ""}">'+photo(j)+vue(i)+'</div>'
page+='</section><section id="matiere"><div class="k">02 &nbsp; / &nbsp; Étude des matières</div><h2>Bois, chanvre et fer forgé</h2>'
page+=vue(7)+'<div class="serie">'+''.join(vue(i) for i in [5,3,6,9])+'</div></section>'
page+='<section id="plans"><div class="k">03 &nbsp; / &nbsp; Quinze secondes dans Blender</div><h2>Trois mouvements de caméra</h2><p>Les images d’entrée et de sortie sont calculées avec Cycles. Le mécanisme reste fixe. Seules les caméras se déplacent.</p>'
for a,b,nom in [(1,144,'Le long de la fosse · 6 s'),(145,240,'Trois torons · 4 s'),(241,360,'Au revers du treuil · 5 s')]:
    page+='<h3>'+nom+'</h3><div class="film">'+cadre(a)+cadre(b)+'</div>'
page+='''</section></main><footer>Projet Mont-Saint-Michel 3D, bdubois-builds · Modèle et vues 3D sous <a href="https://creativecommons.org/licenses/by/4.0/deed.fr">CC BY 4.0</a>.<br>Photos de Wikimedia Commons sous les licences indiquées. <a href="https://archive.org/details/descriptiondelab00corr">Édouard Corroyer, 1877, fig. 16</a>.<br><br><a href="#debut">Revenir au début ↑</a></footer></html>'''
(p/'Galerie.html').write_text(page)
