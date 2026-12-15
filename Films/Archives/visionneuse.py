"""Génère la cinémathèque sans dépendance réseau.

python3 visionneuse.py --revision <sha>
python3 visionneuse.py --base https://mon-serveur/Films/Archives/
Les affiches secondaires sont tirées des copies de lecture locales, si disponibles.
"""
import argparse
import base64
import json
import re
import shutil
import subprocess
from pathlib import Path
from urllib.parse import urlsplit

from generer import ORDRE, categorie, codec, edition, plan, selection, titre

ICI = Path(__file__).resolve().parent
RACINE = "https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/REVISION/Films/Archives/"


def image(fmt, data):
    return "data:image/" + fmt + ";base64," + base64.b64encode(data).decode("ascii")


def affiches(videos, nuit, copies):
    images = [image("jpeg", nuit.read_bytes())]
    connus = {images[0]: 0}
    for v in videos:
        v["poster"] = None
        if v["name"] in ("La-Veille.mp4", "La-Veille-4K.mp4"):
            v["poster"] = 0
            continue
        if not copies:
            continue
        fichier = copies / v["group"] / (Path(v["name"]).stem + ".mp4")
        if not fichier.is_file() or not shutil.which("ffmpeg"):
            continue
        # Une image de la copie de lecture est commune à la liste et au lecteur.
        data = subprocess.check_output([
            "ffmpeg", "-nostdin", "-v", "error", "-threads", "1",
            "-ss", str(v["frames"] / 48), "-i", str(fichier), "-an", "-frames:v", "1",
            "-c:v", "libwebp", "-quality", "76", "-f", "image2pipe", "-"
        ])
        if data:
            cle = image("webp", data)
            if cle not in connus:
                connus[cle] = len(images)
                images.append(cle)
            v["poster"] = connus[cle]
    return images


def donnees(index):
    cat = json.loads(index.read_text(encoding="utf-8"))
    fichiers, _ = selection(cat)
    fichiers.sort(key=lambda v: 0 if categorie(v) == "Sequences" else 1)
    blocs = []
    for bloc in cat["blocks"]:
        if not re.fullmatch(r"(?:[A-Za-z0-9_-]+/)+[A-Za-z0-9_-]+\.[A-Za-z0-9]+", bloc["name"]):
            raise ValueError("Nom de bloc invalide")
        if not re.fullmatch("[a-f0-9]{64}", bloc["sha256"]) or not 0 < bloc["bytes"] <= 2**24:
            raise ValueError("Bloc invalide")
        blocs.append({k: bloc[k] for k in ("name", "sha256", "bytes")})
    total = sum(b["bytes"] for b in blocs)
    videos = []
    for f in fichiers:
        if any(not 0 <= p < p+n <= total for p, n in f["ranges"]) or sum(n for p, n in f["ranges"]) != f["bytes"]:
            raise ValueError("Plages invalides pour " + f["name"])
        v = {k: f[k] for k in ("name", "group", "sha256", "ranges", "width", "height", "frames", "audio", "bytes")}
        v.update(title=titre(f), type=ORDRE[categorie(f)], version=edition(f), plan=plan(f), codec=codec(f))
        if categorie(f) == "Variantes":
            v["title"] += " · " + f["name"][7:-4].replace("-", " ").replace("Premiere", "Première").lower()
        videos.append(v)
    return {"blocks": blocs, "files": videos}


def js(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")


PAGE = r"""<!doctype html>
<html lang="fr">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="referrer" content="no-referrer">
<title>Mont-Saint-Michel · Cinémathèque</title>
<style>
:root{color-scheme:dark;--bg:#101418;--ink:#f2efe8;--muted:#b0b7bc;--line:#30363b;--gold:#e4c38f;--serif:Georgia,"Times New Roman",serif}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.42 Arial,sans-serif}
body>header,main{width:min(92%,1700px);margin:auto}header,.row,.actions,.top,.logo,.filter,#save{display:flex;align-items:center}
header,.row,.top,.actions{justify-content:space-between;gap:16px}
header{height:94px;border-bottom:1px solid var(--line)}.logo{gap:14px;font:22px var(--serif);letter-spacing:.015em}
.logo svg{color:var(--gold);width:55px;height:50px}header em{font:italic 19px var(--serif);color:var(--muted)}
main{display:grid;grid-template-columns:minmax(0,1fr) clamp(330px,29vw,475px);gap:clamp(28px,3.6vw,70px);padding:36px 0}
section,aside{min-width:0}.screen{aspect-ratio:2.39;background:#080b0e;position:relative;overflow:hidden}
video{display:block;width:100%;height:100%;object-fit:contain}button,input,select{font:inherit;color:inherit}
button,a,select,summary{cursor:pointer}button{background:none;padding:0;border:0}button:disabled{cursor:wait}
:focus-visible{outline:2px solid var(--gold);outline-offset:2px}a{color:var(--gold);text-underline-offset:3px}
#play{position:absolute;inset:0;width:100%;display:grid;align-content:end;justify-content:start;justify-items:center;
padding:3% 3.5%;background:linear-gradient(transparent 59%,#06090d88);color:white}
#play span{display:flex;align-items:center;gap:12px;font-size:14px;text-shadow:0 2px 3px #111}
#play svg{width:48px;height:48px;border:1px solid #ffffffba;background:#0b131b70;border-radius:50%;padding:14px;transition:.2s}
#play:hover svg{background:var(--ink);color:#111}button:hover{color:var(--gold)}
.row{margin-top:26px}.eyebrow{font-size:11px;letter-spacing:.15em;color:var(--gold);text-transform:uppercase;font-weight:bold}
.num,time,code{font:13px/1.45 "SFMono-Regular",Consolas,monospace;font-variant-numeric:tabular-nums}
time{color:var(--muted);font-size:12px}h1,h2{font:normal clamp(38px,4.3vw,73px)/1.03 var(--serif);letter-spacing:-.035em;margin:9px 0 14px}
h2{font-size:32px;margin:0}.meta,.info,.top span,small,.status,details{color:var(--muted);font-size:14px}
.meta{display:flex;flex-wrap:wrap;gap:8px 21px}.meta span{white-space:nowrap}
.actions{border-top:1px solid var(--line);margin:24px 0 0;padding:22px 0;flex-wrap:wrap}
#save{padding:14px 18px;gap:10px;background:var(--gold);color:#191812;font-weight:600;font-size:14px;border-radius:3px}
#save:hover{background:#f6d69f}#save svg{width:18px;height:18px}#cancel{color:var(--gold);font-size:14px}
#source{font-size:13px;overflow-wrap:anywhere}#source div{font-size:12px;color:var(--muted);margin-top:4px}
.status{margin:0 0 14px}progress{display:block;width:100%;height:6px;accent-color:var(--gold);margin:0 0 12px}
details{border-top:1px solid var(--line);padding:15px 0}summary{width:fit-content}code{overflow-wrap:anywhere;color:var(--ink)}
.copy{display:flex;justify-content:space-between;gap:10px;background:#191f24;padding:14px;align-items:center}.copy button{color:var(--gold)}
.filter{margin:20px 0 12px;gap:9px}.filter>*{border:1px solid #41494f;border-radius:3px;background:#171d22;padding:10px 8px;min-width:0;font-size:14px}
.filter input{flex:1;width:100%}.filter select{max-width:50%}input::placeholder{color:var(--muted)}
#list{max-height:max(425px,calc(100dvh - 260px));overflow:auto;scrollbar-color:#424b52 var(--bg);scrollbar-width:thin;padding-right:5px}
.item{display:grid;grid-template-columns:26% 1fr auto;align-items:center;gap:13px;padding:15px 9px;width:100%;text-align:left;border-top:1px solid var(--line)}
.item:focus-visible{outline-offset:-2px}.item img,.thumb{display:block;width:100%;aspect-ratio:1.85;object-fit:cover;background:#080b0e}
.item:hover{background:#181e23}.item[aria-current=true]{color:var(--gold);background:#232728;box-shadow:inset 2px 0 var(--gold)}
.item strong{font-size:15px;font-weight:500}.item small{display:block;font-size:12px;margin-top:4px}.item b{font-weight:normal;color:var(--gold)}
[hidden]{display:none!important}
@media(max-width:890px){main{grid-template-columns:1fr;gap:10px;padding:22px 0}header{height:72px}.logo{font-size:19px;gap:9px}.logo svg{width:43px}
header em{font-size:16px}#list{max-height:none;padding:0}.item{grid-template-columns:min(26%,133px) 1fr auto}.meta{font-size:13px;gap:6px 14px}
.row{margin-top:18px}.actions{margin-top:18px;padding:15px 0;gap:12px}.top{border-top:1px solid var(--line);padding-top:20px}
.filter{margin:15px 0 9px}.filter>*{font-size:16px}.screen{scroll-margin-top:12px}}
@media(max-width:540px){header em{display:none}#play svg{width:38px;height:38px;padding:11px}#play span{font-size:13px;gap:8px}
.actions{flex-direction:column;align-items:start}#save{width:100%;justify-content:center}.item{gap:10px;padding:13px 6px}
#source div{display:inline;margin-left:8px}.eyebrow{font-size:10px}.num{font-size:12px}h2{font-size:29px}.copy{align-items:start;flex-direction:column}}
</style>
<header>
 <div class="logo">
  <svg viewBox="0 0 60 50" fill="none" stroke="currentColor" stroke-width="1.25" stroke-linejoin="round" aria-hidden="true">
   <path d="M1 41h58M10 45h40M5 41v-5l6-1v-5h3v-4l3-3 3 3v-6h6v-5l3-4 1-9 1 9 3 4v5h7v6h4v4h4v5l6 2v4M26 15h8M29 20v-3m-4 12h13v-7H23v7h-3m7-1v-5m4 5v-5m4 5v-5M14 32h29v5h6m-32-2v4m4-4v4m4-4v4m4-4v4m4-4v4m4-4v4"/>
  </svg> Mont-Saint-Michel
 </div><em>Entre la pierre et la lumière</em>
</header>
<main>
 <section aria-labelledby="title">
  <div class="screen" id="screen">
   <video id="video" playsinline preload="none" aria-label="Copie de lecture"></video>
   <button id="play"><span><svg viewBox="0 0 16 16" aria-hidden="true" fill="currentColor"><path d="M3 1l12 7-12 7z"/></svg><span id="action">Lire l’aperçu</span></span></button>
  </div>
  <p id="error" class="status" role="alert" hidden></p>
  <div class="row"><div class="eyebrow" id="label"></div><span class="num" id="tc" title="Durée en heures, minutes, secondes et images"></span></div>
  <h1 id="title"></h1>
  <div class="meta" id="meta"></div>
  <div class="actions">
   <button id="save"><svg fill="none" stroke="currentColor" stroke-width="1.6" viewBox="0 0 20 20" aria-hidden="true"><path d="M10 1v12m-5-5 5 5 5-5M2 13v5h16v-5"/></svg><span id="download">Télécharger l’original</span></button>
   <button id="cancel" hidden>Annuler</button><div id="source"></div>
  </div>
  <progress id="bar" max="1" value="0" hidden aria-label="Progression du téléchargement"></progress>
  <div class="status" role="status"><span id="message"></span> <a id="link" hidden>Enregistrer le fichier</a></div>
  <details>
   <summary>Vérification et téléchargement par terminal</summary>
   <p>Pour reprendre un transfert interrompu, exécutez cette commande dans le dossier contenant <code>recuperer.py</code>.</p>
   <div class="copy"><code id="command"></code><button id="copy">Copier</button></div>
   <p>Empreinte SHA-256 de l’original<br><code id="sha"></code></p>
   <p>La lecture utilise une copie allégée. Le téléchargement reconstitue l’original et vérifie chaque bloc ainsi que le fichier complet avant enregistrement.</p>
   <a target="_blank" rel="noopener" id="direct">Ouvrir la copie de lecture</a>
  </details>
 </section>
 <aside aria-labelledby="catalogue">
  <div class="top"><h2 id="catalogue">Cinémathèque</h2><span id="count" role="status"></span></div>
  <div class="filter">
   <input id="query" type="search" placeholder="Rechercher…" aria-label="Rechercher un titre, un plan ou une version">
   <select id="category" aria-label="Type de vidéo"><option value="">Toutes les vidéos</option></select>
  </div>
  <div id="list"></div>
 </aside>
</main>
<script>
'use strict';
const base=@@BASE@@, {blocks,files}=@@DATA@@, posters=@@POSTERS@@;
const el=id=>document.getElementById(id), video=el('video');
const pad=n=>String(n).padStart(2,'0'), size=n=>(n/1e6).toLocaleString('fr-FR',{maximumFractionDigits:1})+' Mo';
const clock=n=>[Math.floor(n/86400),Math.floor(n/1440)%60,Math.floor(n/24)%60,n%24].map(pad).join(':');
const fold=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();
const url=path=>base+path.split('/').map(encodeURIComponent).join('/');
const proxy=v=>url('Proxies/'+v.group+'/'+v.name.replace(/\.[^.]+$/,'.mp4'));
const text=(tag,content)=>{let n=document.createElement(tag);n.textContent=content;return n};
let current, playback, job, movieUrl, saveUrl;
const entries=files.map(v=>{
 const b=document.createElement('button'), name=document.createElement('span');
 b.className='item';b.title=v.name;
 const icon=v.poster===null?document.createElement('span'):new Image();
 if(v.poster!==null){icon.src=posters[v.poster];icon.alt='';icon.loading='lazy'}
 icon.className='thumb';
 name.append(text('strong',v.title),text('small',[v.type,v.version,v.plan].filter(Boolean).join(' · ')));
 const duration=clock(v.frames).slice(3,v.frames%24?11:8);
 b.append(icon,name,text('time',duration));el('list').append(b);
 b.onclick=()=>{choose(v);if(matchMedia('(max-width:890px)').matches)el('screen').scrollIntoView()};
 return {v,b,search:fold([v.name,v.type,v.title,v.version,v.codec,v.width+'x'+v.height].join(' '))};
});
for(const value of new Set(files.map(v=>v.type))) el('category').add(new Option(value,value));
function filter(){
 let n=0, terms=fold(el('query').value).split(' '), type=el('category').value;
 for(const {b,v,search} of entries){
  b.hidden=!!((type&&type!==v.type)||!terms.every(t=>search.includes(t)));
  if(!b.hidden)n++;
 }
 el('count').textContent=n===files.length?n+' vidéos':n+' / '+files.length;
 el('empty').hidden=n>0;
}
const empty=text('p','Aucune vidéo ne correspond à cette recherche.');empty.id='empty';el('list').append(empty);
el('query').oninput=el('category').onchange=filter;
function clearSave(){
 if(saveUrl)URL.revokeObjectURL(saveUrl);
 saveUrl=null;el('message').textContent='';el('link').hidden=true;el('link').removeAttribute('href');
}
function choose(v){
 if(v===current)return;
 current=v;
 if(playback)playback.abort();
 playback=null;video.onerror=null;video.pause();video.removeAttribute('src');video.load();video.controls=false;
 if(movieUrl)URL.revokeObjectURL(movieUrl);movieUrl=null;
 if(v.poster!==null)video.poster=posters[v.poster];else video.removeAttribute('poster');
 if(!job)clearSave();
 el('error').hidden=true;el('play').hidden=false;el('play').disabled=false;el('action').textContent='Lire l’aperçu';
 el('direct').href=proxy(v);el('label').textContent=[v.type,v.version,v.plan].filter(Boolean).join('  ·  ');
 el('title').textContent=v.title;el('tc').textContent=clock(v.frames);
 el('meta').replaceChildren(...[v.width+' × '+v.height,'24 i/s',v.frames+' images',v.codec,v.audio?'Avec son':'Muet'].map(t=>text('span',t)));
 el('source').replaceChildren(v.name,text('div',size(v.bytes)+' · '+v.name.split('.').pop().toUpperCase()));
 el('command').textContent='python3 recuperer.py --video '+v.name;el('copy').textContent='Copier';el('sha').textContent=v.sha256;
 for(const entry of entries)entry.b.setAttribute('aria-current',String(v===entry.v));
}
el('copy').onclick=async()=>{
 try{await navigator.clipboard.writeText(el('command').textContent);el('copy').textContent='Copié'}
 catch{getSelection().selectAllChildren(el('command'));el('copy').textContent='Texte sélectionné'}
};
el('play').onclick=async()=>{
 const v=current, ctrl=playback=new AbortController();
 el('action').textContent='Chargement…';el('play').disabled=true;el('error').hidden=true;
 function failed(){
  if(playback!==ctrl)return;
  video.controls=false;el('play').disabled=false;el('play').hidden=false;el('action').textContent='Réessayer';
  el('error').hidden=false;el('error').textContent='Aperçu indisponible. Vous pouvez télécharger l’original.';
 }
 try{
  // Un Blob MP4 explicite évite le type application/octet-stream de certains serveurs.
  const response=await fetch(proxy(v),{signal:ctrl.signal});
  if(!response.ok)throw Error();
  const data=await response.blob();if(playback!==ctrl)return;
  if(movieUrl)URL.revokeObjectURL(movieUrl);
  video.onerror=failed;video.src=movieUrl=URL.createObjectURL(data.slice(0,data.size,'video/mp4'));
  video.controls=true;el('play').hidden=true;await video.play();
 }catch(e){if(e.name!=='NotAllowedError')failed()}
};
filter();choose(files.find(f=>f.name==='La-Veille.mp4')||files[0]);
// SHA-256 incrémental pour lire le Blob final par tranches, sans recréer un
// tampon de plusieurs centaines de Mo. Web Crypto traite les blocs isolés.
const K=new Uint32Array([
 0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
 0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
 0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,
 0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
 0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,
 0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
 0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,
 0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2]);
const rot=(x,n)=>(x>>>n)|(x<<(32-n));
async function sha(blob,tick=()=>{}){
 const h=new Uint32Array([0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19]);
 const w=new Uint32Array(64),chunk=4194304;
 function compress(buf){
  const view=new DataView(buf);
  for(let offset=0;offset<buf.byteLength;offset+=64){
   for(let j=0;j<16;j++)w[j]=view.getUint32(offset+j*4);
   for(let j=16;j<64;j++){
    let x=w[j-15],y=w[j-2];
    w[j]=w[j-16]+(rot(x,7)^rot(x,18)^(x>>>3))+w[j-7]+(rot(y,17)^rot(y,19)^(y>>>10));
   }
   let a=h[0],b=h[1],c=h[2],d=h[3],e=h[4],f=h[5],g=h[6],z=h[7];
   for(let j=0;j<64;j++){
    let s=z+(rot(e,6)^rot(e,11)^rot(e,25))+((e&f)^(~e&g))+K[j]+w[j];
    let t=(rot(a,2)^rot(a,13)^rot(a,22))+((a&b)^(a&c)^(b&c));
    z=g;g=f;f=e;e=(d+s)|0;d=c;c=b;b=a;a=(s+t)|0;
   }
   h[0]+=a;h[1]+=b;h[2]+=c;h[3]+=d;h[4]+=e;h[5]+=f;h[6]+=g;h[7]+=z;
  }
 }
 let pos=0, full=blob.size-blob.size%64;
 while(pos<full){
  let end=Math.min(full,pos+chunk);
  compress(await blob.slice(pos,end).arrayBuffer());pos=end;tick(pos);
 }
 const n=blob.size-full, tail=new Uint8Array(n<56?64:128), view=new DataView(tail.buffer);
 tail.set(new Uint8Array(await blob.slice(full).arrayBuffer()));tail[n]=128;
 view.setUint32(tail.length-8,Math.floor(blob.size/536870912));view.setUint32(tail.length-4,blob.size*8);
 compress(tail.buffer);
 return Array.from(h,x=>x.toString(16).padStart(8,'0')).join('');
}
async function digest(buffer){
 if(!globalThis.crypto?.subtle)return sha(new Blob([buffer]));
 const raw=await crypto.subtle.digest('SHA-256',buffer);
 return Array.from(new Uint8Array(raw),x=>x.toString(16).padStart(2,'0')).join('');
}
const offsets=[0];
for(const block of blocks)offsets.push(offsets[offsets.length-1]+block.bytes);
function slices(file){
 const groups=new Map();let order=0;
 for(let [pos,len] of file.ranges){
  let i=0;
  while(pos>=offsets[i+1])i++;
  while(len){
   const count=Math.min(len,offsets[i+1]-pos);
   if(!groups.has(i))groups.set(i,[]);
   groups.get(i).push([order++,pos-offsets[i],count]);len-=count;pos+=count;i++;
  }
 }
 return groups;
}
async function blockData(block,signal){
 for(let attempt=0;attempt<3;attempt++){
  if(signal.aborted)throw Error();
  const ctrl=new AbortController(), abort=()=>ctrl.abort();
  signal.addEventListener('abort',abort);
  const timer=setTimeout(abort,75000);
  try{
   const r=await fetch(url(block.name),{signal:ctrl.signal,cache:attempt?'reload':'default'});
   if(!r.ok)throw Error();
   const bytes=await r.arrayBuffer();
   if(bytes.byteLength!==block.bytes||await digest(bytes)!==block.sha256)
    throw Error('Bloc incorrect. Le téléchargement est interrompu.');
   return bytes;
  }catch(e){
   if(signal.aborted||e.message.startsWith('Bloc incorrect'))throw e;
   if(attempt===2)throw Error('Transfert interrompu. Réessayez ou utilisez la commande ci-dessous.');
   await new Promise(resolve=>setTimeout(resolve,500*(attempt+1)));
  }finally{clearTimeout(timer);signal.removeEventListener('abort',abort)}
 }
}
async function restore(v,signal,report){
 const groups=slices(v), parts=[];
 let n=0;
 for(const [i,fragments] of groups){
  report('Téléchargement et contrôle des blocs · '+n+' / '+groups.size,.85*n/groups.size);
  const buf=await blockData(blocks[i],signal);
  if(signal.aborted)throw Error();
  // Ne conserver que les fragments nécessaires. Les tranches du Blob ainsi
  // regroupées partagent un même stockage, y compris à la réutilisation.
  let keep=0;
  const data=new Blob(fragments.map(([,from,count])=>new Uint8Array(buf,from,count)));
  for(const [index,,count] of fragments){parts[index]=data.slice(keep,keep+count);keep+=count}
  n++;
 }
 const movie=new Blob(parts,{type:v.name.endsWith('.mov')?'video/quicktime':'video/mp4'});
 if(movie.size!==v.bytes)throw Error('Le fichier est incomplet.');
 const hash=await sha(movie,p=>{
  if(signal.aborted)throw Error();
  report('Vérification SHA-256 de l’original',.85+.15*p/v.bytes);
 });
 if(hash!==v.sha256)throw Error('Empreinte incorrecte. Le fichier a été écarté.');
 return movie;
}
el('cancel').onclick=()=>{if(job)job.abort()};
el('save').onclick=async()=>{
 if(job)return;
 const v=current,ctrl=job=new AbortController(),link=el('link');
 clearSave();el('save').disabled=true;el('download').textContent='Transfert en cours…';
 el('bar').hidden=el('cancel').hidden=false;
 try{
  const movie=await restore(v,ctrl.signal,(message,p)=>{
   el('bar').value=p;el('message').textContent=v.name+' · '+message;
  });
  if(ctrl.signal.aborted)throw Error();
  link.href=saveUrl=URL.createObjectURL(movie);link.download=v.name;link.hidden=false;
  el('message').textContent=v.name+' · Original vérifié. ';link.click();
 }catch(e){
  el('message').textContent=ctrl.signal.aborted?'Transfert annulé.':e.message||'Échec du transfert.';
 }finally{
  el('bar').hidden=el('cancel').hidden=true;el('save').disabled=false;
  el('download').textContent='Télécharger l’original';job=null;
 }
};
</script>
</html>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--revision", default="9d253a8debf101265f0778f25441dd0dbd3f5c4f", help="SHA du commit qui contient les blocs et les copies de lecture")
    parser.add_argument("--base", default=RACINE)
    parser.add_argument("--index", type=Path, default=ICI / "index.json")
    parser.add_argument("--photo", type=Path, default=ICI.parent / "Atelier/PierreLumiere/nuit/La-Veille.jpg")
    parser.add_argument("--copies", type=Path, default=ICI / "Proxies")
    parser.add_argument("--sortie", type=Path, default=ICI / "Cinematheque.html")
    args = parser.parse_args()
    if not re.fullmatch("[a-zA-Z0-9._-]+", args.revision):
        parser.error("Révision Git incorrecte")
    racine = args.base.replace("REVISION", args.revision).rstrip("/") + "/"
    url = urlsplit(racine)
    if url.scheme not in ("https", "http") or not url.netloc or url.username or url.password or url.query or url.fragment:
        parser.error("Une URL HTTP(S) sans identifiants ni paramètres est requise")
    cat = donnees(args.index)
    images = affiches(cat["files"], args.photo, args.copies)
    html = PAGE.replace("@@BASE@@", js(racine)).replace("@@DATA@@", js(cat)).replace("@@POSTERS@@", js(images))
    args.sortie.write_text(html, encoding="utf-8")
    print(args.sortie, len(cat["files"]), "vidéos,", len(images), "affiches uniques,", args.sortie.stat().st_size, "octets")


if __name__ == "__main__":
    main()
