"""Carte de contrôle hors ligne. Exécuter depuis le dossier des résultats."""
import csv, json, base64
from pathlib import Path

def lire(n):
    with Path(n+'.csv').open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def produire():
    zones=lire('bilan-M')+lire('ecarts')
    index={z['id']:z for z in zones}
    axes={p['cle']:p for p in lire('axes-M')}
    for p in lire('contacts-M'):
        assert p['a'] in axes and p['b'] in axes
        index[p['id']].setdefault('pairs',[]).append(p)
    for c in lire('cellules'):
        index[c['id']].setdefault('cells',[]).append([float(c['x']),float(c['y'])])
    for z in zones:
        if z['id'][0]=='M':
            assert int(z['paires'])==len(z['pairs'])
            z['pairs'].sort(key=lambda p:(p['collision']!='1',float(p['jeu'])))
        else:
            assert int(z['cellules'])==len(z['cells'])
    data=json.dumps([zones,axes],ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    fond=base64.b64encode(Path('fond.jpg').read_bytes()).decode('ascii')
    Path('Carte.html').write_text(HTML.replace('@@JPG@@',fond).replace('@@DATA@@',data),encoding='utf-8')

HTML=r"""<!doctype html>
<html lang="fr">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Mont-Saint-Michel · Carte des contrôles</title>
<style>
*{box-sizing:border-box}
:root{--ink:#163835;--paper:#fffef9;--pale:#eef2eb;--rule:#d6ded6;--a:#0669bd;--b:#c53f8a}
body{margin:0;background:var(--paper);color:var(--ink);font:14px/1.4 system-ui,sans-serif;font-variant-numeric:tabular-nums}
body,aside,section{display:flex;flex-direction:column}
body{height:100vh;height:100dvh}
header,nav,.row,footer,.controls,.item,.key{display:flex;align-items:center;gap:7px}
header,footer,.item,.row{justify-content:space-between}
header{padding:15px 22px;background:var(--ink);color:white}
h1,h2{font:normal 25px/1.13 Georgia,serif;margin:0}
h2{font-size:22px;margin:7px 0}
em{font:600 10px/1.5 system-ui;letter-spacing:.15em;text-transform:uppercase}
header em{color:#c1d5c7}button,input,select{font:inherit;border-radius:6px;padding:7px 11px;border:1px solid var(--rule);background:var(--paper);color:inherit;min-width:0}
button,select,summary{cursor:pointer}button:hover,.item:hover{background:#dde9df}
nav button{color:var(--ink);font-weight:600;border:none;background:#d2e7df;padding:10px 16px}
nav button[aria-pressed=false]{color:white;background:#30514f}
button:focus-visible,canvas:focus-visible{outline:3px solid #cc860b;outline-offset:-3px}
main{display:grid;grid-template-columns:1fr clamp(330px,31vw,445px);flex:auto;min-height:0}
section{position:relative;min-height:0;min-width:0;background:#e8e9e3}
canvas{position:absolute;inset:0;width:100%;height:100%;display:block;cursor:grab;touch-action:none;outline-offset:-3px}
canvas:active{cursor:grabbing}
.controls,.key{position:absolute;left:14px;flex-wrap:wrap}
.controls{top:14px}
.controls button,.key{box-shadow:0 2px 10px #17312315;background:var(--paper)}
.controls button{font-weight:600;min-width:36px}
.controls button:hover{background:var(--pale)}
.key{bottom:15px;right:14px;width:fit-content;max-width:calc(100% - 28px);font-size:12px;padding:8px 12px;gap:5px 13px;border-radius:6px;pointer-events:none}
span,b{overflow-wrap:anywhere}
.dot{color:var(--k);margin-right:5px;font-size:15px}
aside{min-height:0;overflow:auto;padding:17px;gap:13px;border-left:1px solid var(--rule)}
input{width:100%;flex:1}select{max-width:100%}#f{max-width:56%}#pair{width:100%}
#short{display:flex;flex-wrap:wrap;gap:5px}#short button{padding:5px 9px;font-size:12px}
#list{overflow:auto;min-height:112px;flex:1 0 126px;border:1px solid var(--rule);border-radius:6px}
.item{width:100%;border:none;border-radius:0;font-size:13px;border-bottom:1px solid #e5eae4;text-align:left}
.item span:nth-child(2){flex:auto}.item[aria-current=true]{background:#e5efe5;box-shadow:inset 3px 0 var(--ink)}
p{margin:8px 0;font-size:13px}
small,footer{color:#47615c;font-size:12px}
article{padding-top:12px;border-top:1px solid var(--rule)}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:2px;border-radius:6px;overflow:hidden;margin:10px 0}
.grid div{background:var(--pale);padding:7px 10px}
.grid b{display:block;font-size:16px}
.note{border-left:3px solid var(--k);padding-left:10px}
.a,.b{display:inline-block;color:white;background:var(--a);font-weight:bold;padding:1px 6px;border-radius:4px}
.b{background:var(--b)}
summary{font-weight:bold}details{border-top:1px solid var(--rule);padding:11px 0}
footer{padding:7px 18px;border-top:1px solid var(--rule);gap:7px 16px;flex-wrap:wrap}
@media(max-width:740px){
 body{height:auto}main{display:block}section{height:42vh;height:42svh;min-height:260px;position:sticky;top:0;z-index:1}
 header{padding:10px 14px;flex-wrap:wrap}h1{font-size:21px}nav button{padding:8px 15px}
 aside{padding:12px;gap:9px;overflow:visible}#list{flex:none;height:127px}
 .controls{top:7px;left:7px;gap:4px}.controls button{font-size:13px;padding:6px 8px}
 .key{font-size:11px;gap:0 9px;bottom:6px;left:7px;padding:4px 7px;max-width:calc(100% - 14px)}
 input,select{font-size:16px;padding:7px}footer{padding:9px 12px}
}
</style>
<header><div><em>Mont-Saint-Michel &nbsp; / &nbsp; Contrôle des modèles</em><h1>Les murs et les écarts de hauteur</h1></div>
<nav aria-label="Couche"><button id="M">Murs</button><button id="L">LiDAR</button></nav></header>
<main><section aria-label="Plan interactif">
<canvas id="map" tabindex="0" aria-label="Carte du Mont, nord en haut. Utiliser les flèches, plus et moins. Les zones sont accessibles dans la liste."></canvas>
<div class="controls"><button id="plus" aria-label="Agrandir">＋</button><button id="minus" aria-label="Réduire">−</button><button id="home">Tout le Mont</button><button id="fit">Cadrer la zone</button></div>
<div class="key" id="key"></div></section>
<aside>
<div class="row"><input type="search" id="q" aria-label="Identifiant ou ouvrage" placeholder="ID ou ouvrage"><select id="f" aria-label="Filtre"></select></div>
<div class="row"><em id="count"></em><button id="reset">Effacer les filtres</button></div>
<div id="short" aria-label="Repères proposés"></div>
<div id="list" aria-label="Zones"></div>
<article id="info" aria-live="polite"></article>
<details><summary>Comment lire cette carte</summary>
<p>Choisir un repère sur la carte ou dans la liste. Pour trouver une zone de l’autre thème, saisir son identifiant complet, par exemple M03 ou L09. Faire glisser le plan, pincer l’écran ou utiliser la molette. Les coordonnées XY sont en mètres dans le repère de la scène.</p>
<p><b>Murs · V39 avec le jardin de la PR 38.</b> Les traits fins montrent les axes étudiés. À grande échelle, le tracé coloré figure la largeur de chaque couronnement en plan. Les axes A et B de la paire choisie sont en bleu et rose. Le jeu est la distance entre axes moins les demi-largeurs. Une valeur négative indique un recouvrement en plan.</p>
<p>Le test 3D concerne les anciennes dalles de 10 cm d’épaisseur. Une zone rouge comporte au moins une paire avec intersection sur plus de 50 cm² en projection, avec une marge verticale de 2 mm. Les cumuls additionnent les portées communes des paires, parfois sur une même longueur de mur. Une intersection peut être un raccord voulu. Contrôler la photo et les niveaux avant toute dépose.</p>
<p><b>Hauteurs · V39.</b> Les carrés représentent les mailles de 1 m² retenues par groupes d’au moins quatre. La médiane des écarts point par point peut différer de la différence des deux altitudes médianes. Un écho classé au sol peut se trouver sous une construction de la scène. Examiner les bords de toiture, les surplombs et le classement laser avant de déplacer un ouvrage.</p>
<p>Lambert-93. Ajouter 367 760 m à X et 6 846 810 m à Y. Altitudes IGN69. Les secteurs sans repère peuvent ne pas avoir été mesurés ou retenus par les filtres.</p></details>
</aside></main>
<footer><span id="source"></span><span>LiDAR HD © IGN · Mission 25LHDEE du 4 mars 2026 · Licence Ouverte 2.0</span></footer>
<script>
'use strict';
const [Z,A]=@@DATA@@;
const $=id=>document.getElementById(id),cv=$('map'),ctx=cv.getContext('2d'),bg=new Image();
const types=['Intersection 3D','Jonction à vérifier','Décalage de niveau','Proximité','Modèle au-dessus','Modèle au-dessous'],
colors=['#ae2b28','#ae6000','#586394','#336a60','#a64720','#155e99'];
const n=(x,d=2)=>Number(x).toLocaleString('fr-FR',{minimumFractionDigits:d,maximumFractionDigits:d}),
s=(x,d=2)=>(Number(x)>0?'+':'')+n(x,d),
esc=x=>String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;'),
dot=i=>'<span class="dot" style="--k:'+colors[i]+'">'+(i===0?'◆':'●')+'</span>';
let mode='M',active=null,pair=null,shown=[],W,H,scale,cx=0,cy=0,zoom=1,marks=[],request;
for(const z of Z){
 z.k=z.pairs?types.indexOf(z.diagnostic):+z.ecart_m>0?4:5;
 z.text=[z.id,z.objet,z.autre,...(z.pairs||[]).flatMap(p=>[p.a,p.b,p.ouvrage1,p.ouvrage2])].join(' ').toLowerCase();
}
const axes=Object.values(A),X=x=>W/2+(x-cx)*scale,Y=y=>H/2-(y-cy)*scale;
function render(){
 cancelAnimationFrame(request);request=requestAnimationFrame(draw)
}
function draw(){
 const r=Math.min(devicePixelRatio||1,2);
 W=cv.clientWidth;H=cv.clientHeight;
 cv.width=Math.round(W*r);cv.height=Math.round(H*r);ctx.scale(r,r);
 scale=Math.min(W/320,H/300)*zoom;
 if(bg.naturalWidth)ctx.drawImage(bg,X(-160),Y(150),320*scale,300*scale);
 function line(a,c,w){
  if(Math.min(+a.x,+a.u)>cx+W/(2*scale)+1||Math.max(+a.x,+a.u)<cx-W/(2*scale)-1||
     Math.min(+a.y,+a.v)>cy+H/(2*scale)+1||Math.max(+a.y,+a.v)<cy-H/(2*scale)-1)return;
  ctx.beginPath();ctx.strokeStyle=c;ctx.lineWidth=w;ctx.moveTo(X(a.x),Y(a.y));ctx.lineTo(X(a.u),Y(a.v));ctx.stroke()
 }
 if(mode==='M'){
  for(const a of axes)line(a,'#22474785',Math.max(.65,scale*a.largeur*.55));
  if(active){
   for(const p of active.pairs)for(const k of [p.a,p.b])line(A[k],colors[active.k]+'98',Math.max(3,scale*A[k].largeur));
   for(const [k,c]of [[pair.a,'#0669bd'],[pair.b,'#c53f8a']]){
    line(A[k],c+'77',Math.max(5,scale*A[k].largeur));line(A[k],'white',5);line(A[k],c,2.5)
   }
  }
 }else for(const z of shown){
  ctx.fillStyle=colors[z.k]+(active===z?'c7':'75');
  for(const [x,y]of z.cells)ctx.fillRect(X(x-.5),Y(y+.5),scale*.96,scale*.96)
 }
 marks=[];ctx.font='bold 12px system-ui';ctx.textBaseline='middle';
 function label(x,y,t,c='#163835'){
  let w=ctx.measureText(t).width+12;
  x=Math.min(Math.max(2,x),W-w-2);y=Math.max(13,Math.min(H-13,y));
  ctx.fillStyle=c;ctx.fillRect(x,y-10,w,20);ctx.fillStyle='white';ctx.fillText(t,x+6,y)
 }
 const sorted=shown.slice().sort((a,b)=>(a===active)-(b===active)||b.k-a.k);
 for(const z of sorted){
  const x=X(z.x),y=Y(z.y),c=colors[z.k],selected=z===active;
  if(x<0||y<0||x>W||y>H)continue;
  marks.push({x,y,z});
  ctx.strokeStyle='white';ctx.lineWidth=1.5;ctx.fillStyle=c;ctx.beginPath();
  if(selected){ctx.arc(x,y,11,0,7);ctx.lineWidth=4;ctx.stroke();ctx.lineWidth=2;ctx.strokeStyle=c;ctx.stroke()}
  else {if(!z.k){ctx.moveTo(x,y-7);ctx.lineTo(x+7,y);ctx.lineTo(x,y+7);ctx.lineTo(x-7,y);ctx.closePath()}else ctx.arc(x,y,4.5,0,7);
   ctx.fill();ctx.stroke()}
  if(selected||scale>32||shown.length<12)label(x+12,y-12,z.id,c)
 }
 if(pair&&scale>14){
  for(const [k,c,l]of [[pair.a,'#0669bd','A'],[pair.b,'#c53f8a','B']]){
   const a=A[k],x=X(l==='A'?a.x:a.u),y=Y(l==='A'?a.y:a.v);
   if(x>=0&&y>=0&&x<=W&&y<=H)label(x-10,y+(l==='A'?-12:12),l,c)
  }
 }
 let d=[.01,.02,.05,.1,.2,.5,1,2,5,10,20,50,100].filter(v=>v*scale<108).pop()||.1;
 let x=W-18-d*scale,y=H-$('key').offsetHeight-36;
 ctx.lineWidth=6;ctx.strokeStyle='white';ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(W-18,y);ctx.stroke();
 ctx.lineWidth=3;ctx.strokeStyle='#163835';ctx.stroke();label(x,y-15,n(d,d<.1?2:d<1?1:0)+' m');
 label(W-48,24,'N ↑')
}
function home(){cx=cy=0;zoom=1;render()}
function frame(points,pad){
 if(!points.length)return;
 const xx=points.map(p=>+p[0]),yy=points.map(p=>+p[1]);
 const l=Math.min(...xx),r=Math.max(...xx),b=Math.min(...yy),t=Math.max(...yy);
 cx=(l+r)/2;cy=(b+t)/2;
 zoom=Math.max(1,Math.min(185,Math.min((W-70)/(r-l+pad),(H-135)/(t-b+pad))/Math.min(W/320,H/300)));
 render()
}
function fit(){
 if(!active)return home();
 frame(active.cells||active.pairs.flatMap(p=>[A[p.a],A[p.b]].flatMap(a=>[[a.x,a.y],[a.u,a.v]])),active.cells?6:4)
}
const grid=arr=>'<div class="grid">'+arr.map(([a,b])=>'<div><small>'+a+'</small><b>'+b+'</b></div>').join('')+'</div>';
function detail(z){
 let html='<div class="row"><em>'+dot(z.k)+z.id+' · '+types[z.k]+'</em><small>X '+n(z.x)+' &nbsp; Y '+n(z.y)+'</small></div>';
 if(z.pairs){
  html+='<h2>'+n(z.paires,0)+' paire'+(+z.paires>1?'s':'')+' de tronçons</h2>'+
    grid([['Intersections 3D',z.collisions],['Paires sans test 3D',z.mixte],['Jeu médian',s(z.jeu_median*100,1)+' cm'],['Cumul projeté',n(z.cumul_m)+' m']])+
    '<label for="pair"><em>Examiner une paire</em></label><select id="pair">'+
    z.pairs.map((p,i)=>'<option value="'+i+'">'+(i+1)+' · '+p.a+' / '+p.b+(p.collision==='1'?' · collision':'')+'</option>').join('')+
    '</select><div id="values"></div><button id="near">Cadrer cette paire</button>';
  $('info').innerHTML=html;
  $('pair').onchange=()=>compare(true);$('near').onclick=()=>compare(true);compare(false)
 }else{
  const strip=j=>z['bande'+j]===''?'Sans mesure':s(z['bande'+j])+' m';
  $('info').innerHTML=html+'<h2>'+s(z.ecart_m)+' m · '+(+z.classe===2?'Sol':'Bâti')+'</h2><small>Médiane des écarts Blender − LiDAR</small>'+
    grid([['Altitude laser médiane',n(z.med_sol_laser)+' m'],['Altitude 3D médiane',n(z.med_modele)+' m'],['Surface repérée',n(z.cellules,0)+' m²'],['Échos',n(z.points,0)]])+
    '<p><b>'+esc(z.objet)+'</b> · '+n(z.part*100,0)+' % des échos étudiés'+(z.autre?'<br>Autre surface · '+esc(z.autre):'')+'</p>'+
    '<p class="note" style="--k:'+colors[z.k]+'">'+(z.confirmation==='1'?'Les deux bandes concordent selon les seuils du contrôle.':'Concordance des deux bandes non établie.')+'</p>'+
    '<small>Bande 21 · '+strip(21)+' ('+n(z.n21,0)+')<br>Bande 22 · '+strip(22)+' ('+n(z.n22,0)+')</small>'
 }
}
function compare(close){
 const p=pair=active.pairs[+$('pair').value],a=A[p.a],b=A[p.b];
 const text=p.collision===''?'Paire hors du test volumique des anciennes dalles.':p.collision==='1'?'Intersection des dalles sur '+n(+p.collision_m2*10000,1)+' cm² en projection.':'Aucune intersection au-delà du seuil de 50 cm².';
 $('values').innerHTML='<p><b class="a">A</b> '+esc(a.ouvrage)+' · '+n(p.z1)+' m</p><p><b class="b">B</b> '+esc(b.ouvrage)+' · '+n(p.z2)+' m</p>'+
 grid([['Jeu en plan',s(p.jeu*100,1)+' cm'],['Décalage vertical',n(p.dz*100,1)+' cm'],['Portée commune',n(p.longueur)+' m'],['Angle',n(p.angle,1)+'°']])+
 '<p class="note" style="--k:'+colors[active.k]+'">'+text+'</p>';
 if(close)frame([[a.x,a.y],[a.u,a.v],[b.x,b.y],[b.u,b.v]],1.9)
}
function choose(z,close=true){
 active=z;pair=null;
 for(const btn of $('list').children)btn.setAttribute('aria-current',btn.dataset.id===z?.id);
 if(z){
  detail(z);
  const b=$('list').querySelector('[aria-current=true]');
  $('list').scrollTop=b.getBoundingClientRect().top-$('list').getBoundingClientRect().top+$('list').scrollTop-4;
 }else $('info').innerHTML='<p>Aucune zone trouvée. Vérifier le filtre et l’identifiant.</p>';
 if(close)fit();else render()
}
function filter(focus=false){
 const q=$('q').value.trim().toLowerCase(),f=$('f').value;
 const exact=Z.find(z=>z.id.toLowerCase()===q);
 if(exact&&exact.id[0]!==mode)return start(exact.id[0],exact.id);
 shown=Z.filter(z=>z.id[0]===mode&&(exact?z===exact:z.text.includes(q)&&(!f||f==='ok'&&+z.confirmation||String(z.k)===f)));
 if(exact)$('f').value='';
 $('count').textContent=shown.length+' zone'+(shown.length===1?'':'s');
 $('list').innerHTML=shown.map(z=>'<button class="item" data-id="'+z.id+'"><b>'+dot(z.k)+z.id+'</b><span>'+(mode==='M'?types[z.k]:+z.classe===2?'Sol':'Bâti')+'</span><b>'+(mode==='M'?n(z.cumul_m):s(z.ecart_m))+' m</b></button>').join('');
 choose(shown[0]||null,focus&&shown.length===1);
 if(focus&&shown.length!==1)home()
}
function start(m,q=''){
 mode=m;
 for(const b of ['M','L'])$(b).setAttribute('aria-pressed',b===m);
 const murs=m==='M',ks=murs?[0,1,2,3]:[4,5];
 $('source').textContent=murs?'Murs · V39 avec PR 38 · '+n(axes.length,0)+' axes · Liste par cumul projeté':'Hauteurs · V39 · Écarts médians Blender − LiDAR';
 $('key').innerHTML=ks.map(i=>'<span>'+dot(i)+types[i]+'</span>').join('');
 $('f').innerHTML='<option value="">Tous les cas</option>'+ks.map(i=>'<option value="'+i+'">'+types[i]+'</option>').join('')+(murs?'':'<option value="ok">Bandes concordantes</option>');
 $('short').innerHTML=(murs?['M02','M03','M09','M12','M57']:['L01','L02','L03','L09']).map(id=>'<button data-id="'+id+'">'+id+'</button>').join('');
 $('q').value=q;home();filter(!!q)
}
for(const b of ['M','L'])$(b).onclick=()=>start(b);
for(const k of ['list','short'])$(k).onclick=e=>{
 const b=e.target.closest('button');
 if(!b)return;
 const z=Z.find(z=>z.id===b.dataset.id);
 if(!z)return;
 if(k==='short')start(mode);
 choose(z)
};
$('reset').onclick=()=>start(mode);$('f').onchange=()=>{$('q').value='';filter(true)};
$('q').oninput=()=>filter(true);
$('q').onkeydown=e=>{if(e.key==='Enter')fit()};
$('fit').onclick=fit;$('home').onclick=home;
function magnify(t,x=W/2,y=H/2){
 const old=zoom;
 zoom=Math.max(1,Math.min(185,zoom*t));
 const k=(1-old/zoom)/scale;
 cx+=(x-W/2)*k;cy-=(y-H/2)*k;scale*=zoom/old;render()
}
$('plus').onclick=()=>magnify(1.65);$('minus').onclick=()=>magnify(1/1.65);
cv.onwheel=e=>{e.preventDefault();magnify(Math.exp(-Math.sign(e.deltaY)*.22),e.offsetX,e.offsetY)};
cv.onkeydown=e=>{
 const k=e.key;if(!['+','=','-','ArrowUp','ArrowDown','ArrowLeft','ArrowRight','Home'].includes(k))return;
 e.preventDefault();
 if(k==='Home')return home();
 if(k.length===1)return magnify(k==='-'?.7:1.4);
 cx+=((k==='ArrowRight')-(k==='ArrowLeft'))*44/scale;cy+=((k==='ArrowUp')-(k==='ArrowDown'))*44/scale;render()
};
const fingers=new Map(),pos=e=>[e.clientX-cv.getBoundingClientRect().left,e.clientY-cv.getBoundingClientRect().top];
let tap;
cv.onpointerdown=e=>{
 cv.setPointerCapture(e.pointerId);fingers.set(e.pointerId,pos(e));tap=fingers.size===1?pos(e):null
};
cv.onpointermove=e=>{
 if(!fingers.has(e.pointerId))return;
 const [x,y]=pos(e),[u,v]=fingers.get(e.pointerId);
 if(tap&&Math.hypot(x-tap[0],y-tap[1])>4)tap=null;
 if(fingers.size===1){cx-=(x-u)/scale;cy+=(y-v)/scale;render()}
 else{
  const [i,j]=[...fingers].find(([k])=>k!==e.pointerId)[1];
  magnify(Math.hypot(x-i,y-j)/Math.max(1,Math.hypot(u-i,v-j)),i,j)
 }
 fingers.set(e.pointerId,[x,y])
};
cv.onpointercancel=e=>{tap=null;fingers.delete(e.pointerId)};
cv.onpointerup=e=>{
 fingers.delete(e.pointerId);if(!tap)return;
 let best,dist=16;
 for(const p of marks){
  const t=Math.hypot(tap[0]-p.x,tap[1]-p.y);
  if(t<dist){dist=t;best=p.z}
 }
 if(best)choose(best);tap=null
};
bg.onload=render;bg.src='data:image/jpeg;base64,@@JPG@@';
new ResizeObserver(render).observe(cv);
start('M');draw();
function anchor(){
 const z=Z.find(z=>z.id===location.hash.substring(1).toUpperCase());
 if(z){start(z.id[0]);choose(z)}
}
window.addEventListener('hashchange',anchor);anchor()
</script></html>"""
if __name__=='__main__':
    produire()
