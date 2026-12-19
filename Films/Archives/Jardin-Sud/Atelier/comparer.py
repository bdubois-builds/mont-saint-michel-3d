"""Contrôles des paires et création du comparateur autonome sans requête réseau."""
from pathlib import Path
from PIL import Image
import base64,json,hashlib,numpy as np
D=Path(__file__).resolve().parents[1]
I=D/'Images'
def image(n):return np.asarray(Image.open(n),dtype=float)
pairs={}
for n,t,leg in [
    ('Jardin','Ensemble','Même point de vue depuis les hauteurs du Mont. La maison et son enclos sont à gauche. Le chemin longe la pelouse au premier plan.'),
    ('Muret','Couronnement','Suivre la ligne du mur côté pré. Le mur médian qui sépare les deux itinéraires est conservé.'),
    ('Palier','Escalier','La coupe des dalles suit la pente de la volée et le parapet contourne le belvédère.'),
    ('Clos','Petit jardin','Le mur rejoint le pignon de la maison. Les deux assises donnent sur les plates-bandes et le pavage de granite.')]:
    vues=[];reglages=[]
    for phase in ['Initial','Corrige']:
        f=I/(n+'-'+phase+'.jpg')
        r=json.loads(f.with_suffix('.json').read_text())
        assert r.pop('sha256')==hashlib.sha256(f.read_bytes()).hexdigest()
        assert list(Image.open(f).size)==r['resolution']==[1440,810]
        reglages.append(r)
        vues.append('data:image/jpeg;base64,'+base64.b64encode(f.read_bytes()).decode('ascii'))
    assert reglages[0]==reglages[1] and vues[0]!=vues[1]
    pairs[n]=dict(titre=t,legende=leg,b=vues[0],a=vues[1])
erreur=abs(image(I/'Jardin-Corrige.jpg')-image(D/'Mesures'/'Reouverture.jpg'))
rapport={'paires_identiques_hors_image':list(pairs),'controle_scene_reouverte':{'vue':'Jardin','moyenne_ecarts_absolus_RVB_8bits':round(float(erreur.mean()),5),
    'p95':float(np.percentile(erreur,95))}}
assert erreur.mean()<2
(D/'Mesures'/'comparaison.json').write_text(json.dumps(rapport,indent=2)+'\n')
print(rapport)
page="""<!doctype html>
<html lang="fr"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Les murets et le jardin clos · Mont-Saint-Michel</title>
<style>
:root{color-scheme:dark;--stone:#faf6e8;--lime:#d2dfac;--rule:#425349;--pct:34%}
*{box-sizing:border-box}
body{background:#12221d;color:var(--stone);font:16px/1.55 system-ui,sans-serif;margin:0 auto;width:min(1240px,93%)}
header,footer,nav,.row{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap}
header,footer{padding:16px 0;color:var(--lime);font-size:.77rem;letter-spacing:.09em}
header{border-bottom:1px solid var(--rule)}
footer{border-top:1px solid var(--rule);margin:24px 0;letter-spacing:0}
h1{font:normal clamp(29px,4vw,52px)/1.1 Georgia,serif;margin:16px 0}
nav button{font:inherit;color:var(--stone);border:1px solid var(--rule);padding:7px 13px;border-radius:30px;background:none;cursor:pointer}
nav [aria-pressed=true]{background:var(--lime);color:#0f271b}
figure{position:relative;margin:12px 0;aspect-ratio:16/9;overflow:hidden;touch-action:pan-y;background:#243a2e}
figure img,figure input{width:100%;height:100%;position:absolute;inset:0;margin:0}
#avant{clip-path:inset(0 calc(100% - var(--pct)) 0 0)}
figure span,i{pointer-events:none;position:absolute}
figure span{top:12px;padding:4px 10px;background:#0e201cd6;font-size:13px;border-radius:4px}
#left{left:12px}#right{right:12px}
i{left:var(--pct);top:0;bottom:0;width:2px;background:var(--stone);box-shadow:0 0 7px #0006}
i:before{content:'↔';position:absolute;top:50%;transform:translate(-50%,-50%);background:var(--stone);color:#18382c;border-radius:50%;font:22px/40px sans-serif;width:40px;text-align:center}
input{cursor:ew-resize;opacity:0}
figure:focus-within,button:focus-visible{outline:3px solid #ffcb88;outline-offset:3px}
#caption{max-width:86ch;margin-top:18px}
.hint,a{font-size:.88rem;color:var(--lime)}
a{padding:3px 0;text-underline-offset:4px}
@media(max-width:650px){nav{gap:6px}nav button{font-size:13px;padding:7px 9px}header{font-size:.69rem}.hint{font-size:.81rem}figure span{font-size:11px}}
</style>
<header><span>MONT-SAINT-MICHEL &nbsp; / &nbsp; RESTITUTION 3D</span><span>JARDIN SUD</span></header>
<main>
<div class="row"><h1>Les murets et le jardin clos</h1><nav aria-label="Point de vue"></nav></div>
<figure aria-label="Comparaison à cadrage et éclairage constants">
<img id="apres" alt="Jardin sud après restitution" draggable="false"><img id="avant" alt="Jardin sud avant la reprise" draggable="false">
<span id="left">Avant</span><span id="right">Après</span><i></i>
<input id="slider" type="range" aria-label="Pourcentage du rendu initial" value="34" min="0" max="100">
</figure>
<div class="row"><span class="hint">Glissez le trait ou utilisez les flèches du clavier.</span>
<div><a id="a">Enregistrer l’ancienne vue</a> &nbsp; · &nbsp; <a id="b">Enregistrer la correction</a></div></div>
<p id="caption" aria-live="polite"></p>
</main>
<footer><span>Blender 4.5 LTS &nbsp; / &nbsp; Cycles &nbsp; / &nbsp; 1 440 × 810</span><span>Extrait du Mont. Emprise végétale et bancs interprétés d’après les références.</span></footer>
<script>
const data=__DATA__;
const el=id=>document.getElementById(id), nav=document.querySelector('nav'),slider=el('slider');
function afficher(n) {
 const p=data[n];
 for(const b of nav.children)b.setAttribute('aria-pressed',String(b.dataset.nom===n));
 el('avant').src=el('a').href=p.b; el('apres').src=el('b').href=p.a;
 el('a').download=n+'-Initial.jpg';el('b').download=n+'-Corrige.jpg';
 el('caption').textContent=p.legende;
}
for(const [n,p] of Object.entries(data)){
 const b=document.createElement('button'); b.textContent=p.titre;b.dataset.nom=n;
 b.onclick=()=>afficher(n);nav.append(b);
}
function change(){
 document.documentElement.style.setProperty('--pct',slider.value+'%');
 el('left').hidden=slider.value<14;el('right').hidden=slider.value>79;
}
slider.oninput=change;
afficher('Jardin');change();
</script></html>"""
(D/'Comparer.html').write_text(page.replace('__DATA__',json.dumps(pairs,ensure_ascii=False,separators=(',',':'))))
