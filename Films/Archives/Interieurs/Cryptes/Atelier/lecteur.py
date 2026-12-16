"""Plan et vues croisées. Page locale autonome pour la visite des cryptes."""
from points import *
from base64 import b64encode
from html import escape
import sys
def donnees():
    def img(n):
        data=image(n).read_bytes()
        return 'data:image/jpeg;base64,'+b64encode(data).decode('ascii')
    return [dict(id=n,act=k,title=t,note=a,time=temps(n),image=img(n),
                 xy=[round(x,3) for x in point(*camera[n-1])],
                 yaw=round(math.degrees(-camera[n-1][3]),3),
                 haut=round(camera[n-1][2]+71.05,2))
             for n,(k,t,a) in photos.items() if image(n).exists()]
vues=donnees()
assert len(vues)==len(photos)
nav=''.join(f'<button data-act="{i}"><b>0{i+1}</b> {escape(x)}</button>' for i,x in enumerate(noms) if any(j["act"]==i for j in vues))
html="""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Des Gros Piliers à la Roue · Mont-Saint-Michel</title>
<style>
:root{--encre:#183735;--mur:#596b65;--sable:#f7f5ee;--terre:#a14420;--ligne:#c8cdc1;--vert:#116760}
*{box-sizing:border-box}body{margin:0;color:var(--encre);background:var(--sable);font:16px/1.48 system-ui,sans-serif}
main{width:min(1260px,92vw);margin:clamp(15px,3vw,44px) auto}header,footer,.row,nav,.outils,.points{display:flex;align-items:center;justify-content:space-between;gap:12px}header,footer{padding:0 0 13px;border-bottom:1px solid var(--ligne)}footer{border:0;border-top:1px solid var(--ligne);padding:18px 0;color:var(--mur);font-size:13px;align-items:flex-start}
.eyebrow{font-size:11.5px;font-weight:680;letter-spacing:.135em;color:var(--terre);text-transform:uppercase}header span+span{text-align:right}
h1,h2{font-family:Georgia,serif;font-weight:400;line-height:1.06;letter-spacing:-.03em;margin:clamp(20px,2.6vw,33px) 0 10px}h1{font-size:clamp(34px,4.3vw,61px)}
p{margin:0;color:#3f5b54}button,input{font:inherit;cursor:pointer;color:inherit}button{background:transparent;border:1px solid var(--ligne);border-radius:4px;font-size:14px;padding:.53rem .81rem}
button:is(:hover,.on):not(:disabled){background:var(--encre);border-color:var(--encre);color:white}button:disabled{opacity:.42;cursor:default}button:focus-visible,input:focus-visible,summary:focus-visible{outline:3px solid #cd792e;outline-offset:3px}
nav{margin:22px 0 19px;gap:6px;flex-wrap:wrap}nav button{text-align:left;flex:auto}nav b{font-variant-numeric:tabular-nums;margin-right:5px;font-size:.8em;font-weight:650;opacity:.82}
article{display:grid;grid-template-columns:1.5fr 1fr;gap:3%;align-items:start}section,aside{min-width:0}
#photo{display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:cover}
#grand{border:0;padding:0;width:100%;position:relative;cursor:zoom-in;color:white;display:block;background:#0c1d1b}
#grand span{position:absolute;bottom:10px;right:10px;padding:2px 9px;background:#0d211fba;font-size:12px;letter-spacing:.04em}
#cap{display:block;vertical-align:middle;width:100%;background:#efeee5;border:1px solid #deded2}
#cap text{font-family:system-ui,sans-serif;fill:#35544c;font-weight:600;letter-spacing:.035em;font-size:18px}
.station{cursor:pointer}.station:hover circle:first-of-type{fill:#b95325;stroke-width:3}
.row{min-height:35px;font-size:13px;font-variant-numeric:tabular-nums;color:var(--mur)}.outils{justify-content:center;margin:6px 0 19px}.outils button{min-width:50px;padding:.4em .8em;font-size:20px}
input[type=range]{width:50px;flex:1;accent-color:#12645b}
h2{font-size:clamp(27px,2.55vw,38px);margin:13px 0}
#legende{min-height:3.4em;font-size:16px;max-width:66ch}
.mini{font-size:13px;color:var(--mur);margin:11px 0 0}.chips{display:flex;align-items:center;gap:15px;flex-wrap:wrap;margin:12px 0 4px}
.chips span{font-size:13px;display:flex;align-items:center;gap:6px}.chips i{display:inline-block;width:22px;height:3px;background:var(--vert)}.chips span+span i{background:var(--terre)}
.points{gap:6px;overflow-x:auto;padding:4px 0 13px;margin:13px 0 15px}.points button{position:relative;padding:0;flex:0 0 103px;border-radius:0;background:#132924;border:2px solid transparent;opacity:.72}
.points button.on{border-color:#ae4b23!important;opacity:1}.points button:hover{opacity:1}.points img{width:100%;display:block}.points span{position:absolute;bottom:0;left:0;padding:1px 5px;font-size:11px;color:white;background:#122825bc}
details{padding:13px 0 25px;font-size:14px}details p{max-width:88ch;margin:10px 0}summary{cursor:pointer;font-weight:600}a{color:var(--vert)}
dialog{width:min(96vw,1500px);max-width:100%;border:0;background:#122423;color:white;padding:0}
dialog::backdrop{background:#0c1715df}dialog img{display:block;width:100%;max-height:81vh;object-fit:contain}
dialog .row{padding:10px 15px;color:white}dialog button{color:white}
@media(max-width:880px){article{display:flex;flex-direction:column;gap:19px}section,aside{width:100%}nav button{font-size:13px}.points{margin:8px 0}#cap{max-height:385px}footer{flex-wrap:wrap}.eyebrow{font-size:10px}#legende{min-height:0}.row{font-size:12px}#info{max-width:56%}h2{margin-top:4px}}
@media(max-width:510px){nav{display:grid;grid-template-columns:1fr 1fr}nav button{padding:7px 6px}header span+span{width:37%}.row{gap:5px}.mini{font-size:12px}footer{font-size:12px}}
</style></head>
<body><main>
<header class="eyebrow"><span>Mont-Saint-Michel &nbsp; / &nbsp; L’abbaye</span><span>Blender &nbsp; / &nbsp; Scène 24</span></header>
<h1>Des Gros Piliers à la Roue</h1>
<p>Les 76 premières secondes de la visite, en vingt vues fixes. Sélectionnez une étape ou un point du plan.</p>
<nav aria-label="Étapes du parcours">%%NAV%%</nav>
<article><section>
<button id="grand" aria-label="Agrandir la vue"><img id="photo" alt=""><span>Agrandir &nbsp; ↗</span></button>
<div class="row"><span id="info"></span><span id="num"></span></div>
<div class="outils"><button id="avant" aria-label="Vue précédente">←</button><input id="rail" type="range" min="1" value="1" aria-label="Choisir une vue"><button id="apres" aria-label="Vue suivante">→</button></div>
<div aria-live="polite"><h2 id="titre"></h2><p id="legende"></p></div>
</section>
<aside>
<svg id="cap" xmlns="http://www.w3.org/2000/svg" viewBox="-20 -8 723 437" aria-label="Plan de la maquette et direction du regard">
%%CARTE%%
<g pointer-events="none">
<text x="18" y="32">DE DROITE À GAUCHE</text>
<text x="18" y="83">1 &nbsp; Gros Piliers</text><text x="18" y="111">2 &nbsp; Saint-Martin</text><text x="18" y="139">3 &nbsp; Roue</text>
<path d="M18 182H118 M18 176V188 M68 176V188 M118 176V188" fill="none" stroke="#536762" stroke-width="2"/>
<text x="133" y="188">10 m</text>
<g id="pointeur"><path d="M0 0L-30 -32 Q0 -52 30 -32Z" fill="#c34f1f" opacity=".24"/><path d="M0 -26V0" stroke="#b14a1c" stroke-width="3"/><circle r="9" stroke="#fffdf5" stroke-width="3" fill="#b74b1b"/></g>
</g></svg>
<div class="row"><b id="zone"></b><span id="alt"></span></div>
<div class="chips"><span><i></i>Dans les salles</span><span><i></i>Liaisons retravaillées</span></div>
<p class="mini">L’éventail indique la direction du regard. L’altitude est celle de la caméra dans la maquette. Utilisez les flèches du clavier pour passer d’une vue à l’autre.</p>
</aside></article>
<div class="points" id="ruban" aria-label="Vingt vues du parcours"></div>
<details><summary>Repères historiques et limites de la restitution</summary>
<p>Le passage sous le chevet reprend le double coude visible chez <a href="https://archive.org/details/descriptiondelab00corr">Édouard Corroyer</a> et <a href="https://archive.org/details/lemontsaintmiche02gout">Paul Gout</a>. L’escalier de quinze hauteurs est une hypothèse adaptée aux 2,365 m entre le palier de Saint-Martin et la Roue. La grille coulissante et le platelage sont des aménagements de la visite 3D.</p>
<p>La coupe suit la hauteur des sols. Le compteur affiche les minutes, les secondes et le numéro d’image dans la seconde à 24 images par seconde. La dernière vue correspond au début de la scène 23. La suite du mouvement est accessible dans le fichier Blender.</p></details>
<footer><span>Mont-Saint-Michel — La Traversée &nbsp; / &nbsp; Rendus Cycles &nbsp; / &nbsp; CC BY 4.0</span><span>Visite intégrale &nbsp; 4 min 48 s &nbsp; · &nbsp; 6 912 images</span></footer>
</main><dialog id="zoom" aria-label="Vue agrandie"><div class="row"><span id="nomzoom"></span><button id="fermer">Fermer ×</button></div><img id="agrandi" alt=""></dialog>
<script>
const views=%%VUES%%;
const actes=%%ACTES%%;
const id=k=>document.getElementById(k), rail=id('rail'), bande=id('ruban');
let index=0;
rail.max=views.length;
function montrer(j){
 index=Math.max(0,Math.min(views.length-1,j));
 const v=views[index]; rail.value=index+1; rail.setAttribute('aria-valuetext',v.title);
 for(const k of ['photo','agrandi']){id(k).src=v.image;id(k).alt=v.title}
 id('info').textContent=v.time+'  ·  Image '+v.id.toLocaleString('fr-FR');
 id('num').textContent='Vue '+(index+1)+' / '+views.length;
 id('titre').textContent=v.title;id('legende').textContent=v.note;id('nomzoom').textContent=v.title+'   /   '+v.time;
 id('zone').textContent=actes[v.act];
 id('alt').textContent='Caméra à '+v.haut.toFixed(2).replace('.',',')+' m';
 id('pointeur').setAttribute('transform','translate('+v.xy.join(' ')+') rotate('+v.yaw+')');
 id('avant').disabled=index===0; id('apres').disabled=index===views.length-1;
 document.querySelectorAll('[data-act]').forEach(b=>{const on=Number(b.dataset.act)===v.act;b.classList.toggle('on',on);b.setAttribute('aria-pressed',String(on))});
 [...bande.children].forEach((b,k)=>{b.classList.toggle('on',k===index);b.setAttribute('aria-pressed',String(k===index))});
 const s=bande.children[index];
 bande.scrollLeft=s.offsetLeft-bande.offsetLeft-(bande.clientWidth-s.clientWidth)/2;
}
views.forEach((v,j)=>{
 const b=document.createElement('button'), im=document.createElement('img'), l=document.createElement('span');
 b.setAttribute('aria-label','Vue '+(j+1)+' · '+v.title);b.title=v.title;l.textContent=v.time.slice(0,5);im.src=v.image;im.alt='';
 b.append(im,l);b.onclick=()=>montrer(j);bande.appendChild(b);
});
document.querySelectorAll('[data-act]').forEach(b=>b.onclick=()=>montrer(views.findIndex(v=>v.act===Number(b.dataset.act))));
document.querySelectorAll('.station').forEach(b=>b.onclick=()=>montrer(views.findIndex(v=>v.id===Number(b.dataset.n))));
id('avant').onclick=()=>montrer(index-1);id('apres').onclick=()=>montrer(index+1);rail.oninput=()=>montrer(Number(rail.value)-1);
id('grand').onclick=()=>id('zoom').showModal();id('fermer').onclick=()=>id('zoom').close();
document.addEventListener('keydown',e=>{if(e.target===rail||e.altKey||e.ctrlKey||e.metaKey)return;
 if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();montrer(index+(e.key==='ArrowRight'?1:-1))}});
montrer(0);
</script></body></html>"""
html=html.replace('%%NAV%%',nav).replace('%%CARTE%%',schema()).replace('%%VUES%%',json.dumps(vues,ensure_ascii=False)).replace('%%ACTES%%',json.dumps(noms,ensure_ascii=False))
(R/'Parcours.html').write_text(html)

