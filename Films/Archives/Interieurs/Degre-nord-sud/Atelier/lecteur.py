"""Produit un carnet de repérage HTML autonome, à partir des 21 photogrammes et des poses Blender."""
from pathlib import Path
from niveaux import GROUPES
from math import degrees
import base64,csv,json
p=Path(__file__).resolve().parents[1]
photos={
 5:('Depuis la Roue','Les sept marches sous l’arc biais conduisent à la chapelle.'),
 134:('Saint-Étienne','Le sol en terre cuite guide le regard vers le fond de la chapelle.'),
 380:('La porte nord','Deux marches sous le linteau de granit précèdent le palier.'),
 440:('Le seuil de pierre','Le regard s’abaisse vers la lampe du passage transversal.'),
 457:('Le virage à gauche','Le retour du mur découvre la descente sous le petit berceau.'),
 502:('La galerie transversale','Les douze marches restituées conduisent au point bas.'),
 610:('Les deux jours du sud','La baie basse apparaît à gauche. Le grand degré se trouve sur la droite.'),
 712:('Au pied du grand degré','Trois marches et un repos précèdent la grande montée.'),
 994:('Sous le berceau','La fenêtre du nord éclaire la montée. Les lampes soulignent les bords des volées.'),
 1270:('Le palier supérieur','À droite de la fenêtre, les portes jumelles donnent sur les deux nefs.'),
 1338:('Le vantail ouvert','La caméra passe sous le point le plus bas du trajet, à 2,04 m du sol.'),
 1413:('Le promenoir des moines','La lumière latérale traverse les deux nefs et tombe au pied des colonnes.'),
 1682:('Le garde-corps','La trémie ouverte sur la droite annonce la descente.'),
 1780:('Le fond du promenoir','La visite longe le banc et tourne vers les arcades.'),
 1840:('Le demi-tour','Les ouvertures du mur nord passent dans le champ.'),
 1858:('Le revers des colonnes','La lumière de la nef revient entre les supports.'),
 1898:('Le départ de l’escalier','Les colonnes du promenoir et la trémie apparaissent ensemble.'),
 1992:('Vers l’étage inférieur','Trois volées de quatorze, neuf et treize hauteurs mènent à l’Aquilon.'),
 2273:('La salle de l’Aquilon','La caméra rejoint la nef sud entre les piles et les fenêtres.'),
 2560:('Le seuil occidental','Les neuf dernières marches passent sous un plein cintre.'),
 2656:('La galerie basse','La visite s’arrête dans l’amorce de la galerie 7, sous la galerie haute.')}
with (p/'Trajectoire.csv').open() as f:poses=[list(map(float,r[1:])) for r in list(csv.reader(f))[1:]]
def pos(i):
    x,y=poses[i-1][:2];return round(68+x*10,1),round(70-y*10-(24 if i>1921 else 0),1)
def route(a,b):
    return ' '.join('%.1f,%.1f'%pos(i) for i in [*range(a,b,5),b])
def cadre(i):
    x,y=pos(i);z=poses[i-1][2];a=poses[i-1][5]
    data=(p/'Rendus'/f'Film-22-{i:03d}.jpg').read_bytes()
    return dict(n=i,x=x,y=y,z=round(70.35+z,2),angle=round(-degrees(a),1),titre=photos[i][0],detail=photos[i][1],photo='data:image/jpeg;base64,'+base64.b64encode(data).decode())
marches=''.join(f'<path d="M20 {70-10*(a+(b-a)*j/n):.2f}h30"/>' for a,b,n in GROUPES for j in range(n))
marches+=''.join(f'<path d="M{59.2+3*i:.1f} 303.4v17.2"/>' for i in range(12))
html="""<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>De la Roue à l’Aquilon · Repérages</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f7f5ee;color:#183739;font:15px/1.5 system-ui,sans-serif}
main{width:min(1120px,93%);margin:clamp(18px,4vw,56px) auto}header,footer,.row,.controls{display:flex;justify-content:space-between;align-items:center;gap:12px}
header,footer{border-bottom:1px solid #c6c4b6;padding-bottom:12px}footer{border-top:1px solid #c6c4b6;border-bottom:0;padding-top:14px;color:#435657;font-size:12px;flex-wrap:wrap}
.kicker{font-size:11px;letter-spacing:.13em;text-transform:uppercase;font-weight:700;color:#8d4626}
h1,h2{font:normal clamp(32px,4.6vw,54px)/1.09 Georgia,serif;letter-spacing:-.03em;margin:24px 0}
h2{font-size:clamp(25px,2.5vw,31px);margin:10px 0}
.grid{display:grid;grid-template-columns:minmax(0,1.8fr) minmax(300px,1fr);gap:4%;align-items:start;margin-bottom:22px}
#shot{display:block;width:100%;aspect-ratio:16/9;background:#e2ddd3;object-fit:contain}
p{margin:0 0 14px;color:#42595a}.mono{font-variant-numeric:tabular-nums;font-size:13px}
.controls{margin:13px 0 20px}button{border:1px solid #bdbbb0;padding:7px 13px;font:inherit;background:transparent;color:inherit;cursor:pointer;border-radius:4px}
button:focus-visible,input:focus-visible{outline:3px solid #b77324;outline-offset:3px}
button:hover:not(:disabled),button.on{background:#183739;border-color:#183739;color:white}
button:disabled{opacity:.4;cursor:default}
input{accent-color:#176a66;min-width:40px;flex:1;cursor:pointer}
nav{display:flex;gap:6px;flex-wrap:wrap;margin:0 0 22px}nav button{font-size:13px}
aside{border-left:1px solid #c6c4b6;padding-left:7%}svg{width:100%;display:block;max-height:470px;margin:12px auto 8px}
svg text{font-size:12px;fill:#304948;font-weight:500}#map{touch-action:manipulation}
small{display:block;font-size:12.5px;color:#526262;line-height:1.55}
@media(max-width:760px){.grid{grid-template-columns:1fr;gap:16px}aside{border:0;border-top:1px solid #c6c4b6;padding:18px 0 0}
svg{max-height:350px}header{align-items:start}header span+span{text-align:right}.kicker{font-size:10px}.controls{gap:8px}.row{flex-wrap:wrap;gap:5px}nav button{font-size:12px;padding:7px 9px}}
</style></head><body><main>
<header class="kicker"><span>Le Mont-Saint-Michel &nbsp; / &nbsp; L’abbaye</span><span>Scène 22 &nbsp; / &nbsp; 1 min 52 s</span></header>
<h1>De la Roue à l’Aquilon</h1>
<nav aria-label="Choisir une étape"><button data-start="0">La Roue</button><button data-start="1">Saint-Étienne</button>
<button data-start="5">Le petit berceau</button><button data-start="7">Le grand degré</button>
<button data-start="11">Le promenoir</button><button data-start="17">L’Aquilon</button></nav>
<noscript>Activer JavaScript pour parcourir les 21 images intégrées au fichier.</noscript>
<div class="grid"><section><img id="shot" alt="">
<div class="controls"><button id="prev" aria-label="Vue précédente">←</button>
<input type="range" aria-label="Photogramme" min="0" max="20" step="1" value="0" id="slide">
<button id="next" aria-label="Vue suivante">→</button><span id="count" class="mono"></span></div>
<div aria-live="polite"><div class="row"><span class="kicker" id="number"></span><span class="mono" id="stamp"></span></div>
<h2 id="place"></h2><p id="detail"></p></div></section>
<aside><div class="row"><span class="kicker">Position de la caméra</span><span id="alt" class="mono"></span></div>
<svg id="map" viewBox="0 0 370 405" role="img" aria-label="Trajet sur le plan de la maquette, nord vers le haut">
<g fill="#e4e2d9" stroke="#b2aa99"><path d="M56 38H335V102H56Z"/>
<path d="M103 325H224V360H269V378H103Z"/><path d="M20 36H50V38H56V102H50V303H133V321H119V325H105V321H50V326H20Z" fill="#eee0cc"/></g>
<g fill="none" stroke="#b8aa98" stroke-width=".8">__STEPS__</g>
<g fill="none" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round">
<polyline points="__UP__" stroke="#14685f"/><polyline points="__DOWN__" stroke="#a75429"/></g>
<text x="117" y="24">Promenoir des moines</text><text x="13" y="135">7′</text><text x="72" y="135">Galerie basse</text>
<text x="95" y="56" style="fill:#984823">Aquilon</text><text x="64" y="196">Galerie nord-sud</text>
<text x="64" y="295">Retour 8′</text><text x="110" y="348">Saint-Étienne</text>
<text x="277" y="373">Roue</text>
<g fill="none" stroke="#55665b" stroke-width="1.4"><path d="M337 215v-35m-6 8l6-8 6 8M285 246v-5h50v5"/></g>
<text x="332" y="171">N</text><text x="298" y="262">5 m</text>
<g id="pin"><circle r="10" fill="#f7f5ee"/><path d="M0 -17L-7 6L0 3L7 6Z" fill="#153336" stroke="#fff" stroke-width="1.2"/></g></svg>
<small>La flèche indique le regard. Le tracé vert suit l’aller. Le retour ocre est décalé sur le plan pour distinguer les étages. L’altitude indiquée est celle de l’objectif dans le modèle.</small></aside></div>
<footer><span>21 photogrammes de contrôle · Utilisez les flèches du clavier ou le curseur.</span><span>Projet Mont-Saint-Michel 3D · bdubois-builds</span></footer>
</main><script>
const views=__VIEWS__;
const byId=id=>document.getElementById(id),tabs=Array.from(document.querySelectorAll('nav button'));
let index=0;
function select(i){
 index=Math.min(views.length-1,Math.max(0,i));const v=views[index],sec=Math.floor((v.n-1)/24),pad=n=>String(n).padStart(2,'0');
 byId('shot').src=v.photo;byId('shot').alt=v.detail;byId('place').textContent=v.titre;byId('detail').textContent=v.detail;
 byId('pin').setAttribute('transform','translate('+v.x+' '+v.y+') rotate('+v.angle+')');
 byId('alt').textContent=v.z.toFixed(2).replace('.',',')+' m';
 byId('count').textContent=pad(index+1)+' / '+views.length;byId('number').textContent='Image '+v.n+' / 2 688';
 byId('stamp').textContent=pad(Math.floor(sec/60))+' min '+pad(sec%60)+' s';
 byId('slide').value=index;byId('slide').setAttribute('aria-valuetext',v.titre);
 byId('prev').disabled=index===0;byId('next').disabled=index===views.length-1;
 tabs.forEach((el,j)=>{const active=(index>=+el.dataset.start&&(!tabs[j+1]||index<+tabs[j+1].dataset.start));
 el.classList.toggle('on',active);el.setAttribute('aria-pressed',String(active))});
}
tabs.forEach(el=>el.onclick=()=>select(+el.dataset.start));
byId('prev').onclick=()=>select(index-1);byId('next').onclick=()=>select(index+1);
byId('slide').oninput=e=>select(+e.target.value);
document.addEventListener('keydown',e=>{if(e.target===byId('slide')||e.altKey||e.ctrlKey||e.metaKey)return;
if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();select(index+(e.key==='ArrowRight'?1:-1))}});
select(0);
</script></body></html>"""
assert len(photos)==21 and len(poses)==2688
html=html.replace('__UP__',route(1,1921)).replace('__DOWN__',route(1922,2688)).replace('__STEPS__',marches)
(p/'Parcours.html').write_text(html.replace('__VIEWS__',json.dumps([cadre(i) for i in photos],ensure_ascii=False)),encoding='utf-8')

