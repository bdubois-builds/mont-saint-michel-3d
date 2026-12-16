"""Comparaison autonome des deux coupes axiales."""
from pathlib import Path
import json
D=Path(__file__).resolve().parents[1]
def lire(f):return json.loads((D/f).read_text())
a=lire('Documents/Avant.json');b=lire('Coupes.json')['0.002']
def couche(c,nom):
    pts=' '.join('M'+' '.join('%.2f,%.2f'%((21-x)*26,(82-y)*26) for x,y in r) for r in c[nom] if len(r)>1)
    return f'<path class="{nom}" d="{pts}"/>'
def dessin(f):
    return ''.join(couche(f,k) for k in ['reins','dalle','TC','SM'] if k in f)
s="""<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Coupe comparative du transept · Le Mont-Saint-Michel</title>
<style>
:root{--encre:#14343b;--vert:#116b64;--rouge:#a74c2b}*{box-sizing:border-box}
body{background:#f8f6f0;color:var(--encre);font:16px/1.5 system-ui;margin:0}
main{max-width:1300px;margin:0 auto;padding:clamp(16px,4vw,54px)}
h1{font:normal clamp(31px,4vw,51px)/1.1 Georgia,serif;margin:.36em 0 .44em}
small{font-weight:680;text-transform:uppercase;letter-spacing:.11em;font-size:11px;color:var(--vert)}
header,nav,.l,.reg{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
nav{justify-content:flex-start;gap:6px}section{margin:1em 0 0;background:white;padding:14px 0 8px;border-top:1px solid #bfd1cc;border-bottom:1px solid #bfd1cc}
button{font:inherit;font-size:14px;cursor:pointer;padding:7px 14px;color:inherit;border:1px solid #a9bdb9;background:transparent;border-radius:3px}
button[aria-pressed=true]{color:white;background:var(--encre);border-color:var(--encre)}
svg{width:100%;display:block;touch-action:pan-y;cursor:ew-resize}path{fill:none;stroke:var(--encre);stroke-width:.68;vector-effect:non-scaling-stroke;stroke-linejoin:round}
.TC{stroke:var(--vert)}.SM{stroke:#2f5a85}.reins{stroke:#b97829;fill:#f2dfbd}
#avant path{stroke:#b16c4b}#lame{stroke:#21414a;stroke-dasharray:3 4;stroke-width:1;vector-effect:non-scaling-stroke}
input[type=range]{flex:1;min-width:10%;accent-color:var(--encre);cursor:ew-resize}
.reg{flex-wrap:nowrap;font-size:13px;font-weight:650;padding:8px 22px}
article{flex:1;min-width:235px;padding:10px 12px 0 0}
article p{margin:.25em 0}p{max-width:90ch}footer{border-top:1px solid #bdccc7;margin-top:24px;padding-top:10px;font-size:13px;color:#4c6264}
@media(max-width:640px){.reg{padding:4px 8px}.l{gap:4px}button{font-size:13px;padding:6px 9px}}
</style>
<main><header><small>Abbaye du Mont-Saint-Michel &nbsp; / &nbsp; Étude des niveaux</small><small>Coupe axiale · Variante de travail</small></header>
<h1>Les voûtes sous le transept</h1>
<p>Déplacez la limite pour comparer les deux modèles. Le plancher de l’église reste à 80,61 m. Le remplissage ocre suit le dessus des voûtes.</p>
<header><nav aria-label="Cadrage"><button aria-pressed="true" data-x="0 1092">Ensemble</button><button aria-pressed="false" data-x="0 325">Trente-Cierges</button><button aria-pressed="false" data-x="750 342">Saint-Martin</button></nav>
<label><input id="fond" type="checkbox"> Superposer le tracé précédent</label></header>
<section><svg id="cadre" viewBox="0 0 1092 321" role="img" aria-label="Coupe du nord à gauche vers le sud à droite">
<defs><clipPath id="dec"><rect id="masque" x="0" y="0" width="1092" height="321"/></clipPath></defs>
<g stroke="#e7edec">GRILLE</g><g id="avant">ANCIEN</g><g clip-path="url(#dec)" id="apres">NOUVEAU</g><line id="lame" y1="10" y2="310"/></svg>
<div class="reg"><span style="color:var(--vert)">Reprise</span><input id="limite" type="range" aria-label="Position de la limite de comparaison" min="0" max="100" value="0"><span style="color:var(--rouge)">Avant</span></div></section>
<div class="l"><article><small>Nord · Trente-Cierges</small><p>Le sol passe de 71,79 à 73,27 m. Les naissances descendent de 8 cm par rapport au sol de la chapelle.</p></article>
<article><small>Sud · Saint-Martin</small><p>Le sol passe de 71,05 à 72,53 m. Les naissances descendent de 90 cm par rapport au sol de la crypte.</p></article></div>
<footer>Les lignes horizontales sont espacées de 1 m. Coupe extraite à 2 mm de l’axe de la croisée. Seuls le plancher et les ouvrages étudiés sont visibles. La hauteur des piédroits et la composition du remplissage sont des hypothèses issues de la coupe de Corroyer, AD50, 1 Fi 5-478.</footer></main>
<script>
const $=name=>document.getElementById(name),svg=$('cadre'),r=$('limite'),b=$('fond'),m=$('masque'),l=$('lame');
let a=0,w=1092;
function maj(){
 const x=a+w*Number(r.value)/100;
 m.setAttribute('x',b.checked?0:x);r.disabled=b.checked;l.style.display=b.checked?'none':'block';l.setAttribute('x1',x);l.setAttribute('x2',x);
 $('avant').setAttribute('clip-path',b.checked?'none':'url(#gauche)');
 $('ancien').setAttribute('width',x);$('avant').style.opacity=b.checked?'.6':'1';
 svg.style.maxHeight=(w<600?'59vh':'')
}
document.querySelectorAll('button').forEach(bt=>bt.onclick=()=>{
 document.querySelectorAll('button').forEach(q=>q.setAttribute('aria-pressed',String(q===bt)));
 [a,w]=bt.dataset.x.split(' ').map(Number);svg.setAttribute('viewBox',a+' 0 '+w+' 321');maj()
});
function pointer(e){if(b.checked)return;
 const p=new DOMPoint(e.clientX,e.clientY).matrixTransform(svg.getScreenCTM().inverse());
 r.value=100*(p.x-a)/w;maj()
}
svg.onpointerdown=e=>{svg.setPointerCapture(e.pointerId);pointer(e)};
svg.onpointermove=e=>{if(svg.hasPointerCapture(e.pointerId))pointer(e)};
r.oninput=maj;b.onchange=maj;maj();
</script></html>"""
s=s.replace('<defs>','<defs><clipPath id="gauche"><rect id="ancien" x="0" y="0" width="0" height="321"/></clipPath>')
s=s.replace('GRILLE',''.join(f'<line x1="0" y1="{y}" x2="1092" y2="{y}"/>' for y in range(26,320,26)))
(D/'Comparer.html').write_text(s.replace('ANCIEN',dessin(a)).replace('NOUVEAU',dessin(b)),encoding='utf-8')
