"""Guide de poche sans accès réseau. Position, cap et hauteur extraits de la visite Blender."""
import csv,base64,json
from pathlib import Path
from reperes import pm, degrees, cos, sin, pi, CX, CY
p=Path(__file__).resolve().parents[1]
photos={
5:('Au seuil de la Roue','Le portillon rabattu laisse entrevoir la chapelle au bas des sept marches.'),
134:('Saint-Étienne','Le petit degré prend à gauche avant la porte du fond. Le sol de terre cuite s’arrête au seuil.'),
502:('Le retour sous la terrasse','Une fenêtre au débouché éclaire la première volée en descente.'),
994:('Le grand degré','Le berceau remonte vers les portes du promenoir. Des paliers interrompent les vingt-quatre hauteurs.'),
1372:('Les portes jumelles','Le point le plus bas du trajet contrôlé se trouve ici, à 2,04 m au-dessus du sol.'),
1532:('Entre les deux nefs','La caméra se décale vers les baies de gauche pour rejoindre la travée orientale.'),
1682:('Le choix du parcours','La trémie de droite descend vers l’Aquilon dans la scène 22. La visite 23 passe sous l’arc devant nous.'),
1882:('Le vestibule oriental','La porte de bois ferme le fond. La voie des Chevaliers s’ouvre à gauche, avant le banc.'),
1962:('Le départ de la montée','Les deux volées de quatre et six hauteurs reprennent le dénivelé de la galerie dans la maquette.'),
2032:('Sous le berceau rampant','Les joints des murs restent horizontaux. Deux arcs en pierre soulignent la pente du couvrement.'),
2123:('La dernière marche','Les voûtes de la salle apparaissent avant le sol. Le seuil de la galerie est à 1,86 m au-dessus du dallage des Chevaliers.'),
2181:('La galerie sud','Depuis le palier, on découvre les colonnes de la salle et le jour des baies hautes.'),
2283:('Le retour vers la salle','La galerie change de direction. Les dix hauteurs de la volée existante ramènent la caméra au niveau des bases.'),
2410:('Au pied des colonnes','La caméra rejoint la salle entre deux supports. La lumière du nord éclaire les voûtains.'),
2528:('La salle des Chevaliers','Les piles cylindriques se détachent devant les grandes baies. Le trajet s’infléchit vers la cheminée ouest.'),
2594:('Devant la cheminée','La grande verrière et l’ouverture basse encadrent le manteau de la cheminée.'),
2770:('Le seuil occidental','La caméra quitte les Chevaliers par la petite porte, près du jour latéral.'),
2875:('Le passage en biais','L’arc débouche sur le noyau de la vis. Le tracé suit le massif nord-ouest sur les plans de Gout.'),
2994:('La prise de virage','Le regard s’incline pour suivre la ligne de foulée. Les consoles de la main courante sont scellées côté mur.'),
3088:('Les marches en éventail','Le profil des dalles se resserre contre le noyau. Leur nez est légèrement usé au passage des pieds.'),
3257:('Les jours de la vis','Trois petites ouvertures vitrées sont proposées pour éclairer la descente. Leur position reste à vérifier.'),
3667:('Vers le palier bas','La répartition proposée compte 45 hauteurs jusqu’au palier. Les deux extrémités sont calées sur les portes du modèle.'),
3880:('Le retour inférieur','La lumière du Cellier réapparaît au bout du passage en biais. Les cinq dernières marches appartiennent au module existant.'),
3975:('Le Cellier','Le sol se trouve à 8,56 m sous celui des Chevaliers. Les piles carrées remplacent les colonnes de la salle haute.'),
4152:('Les trois nefs','Le changement de direction ouvre la perspective longitudinale du Cellier. Le jour vient des baies du côté nord.'),
4220:('Sous les voûtes claires','La visite suit la nef centrale vers la porte de communication avec l’Aumônerie.'),
4471:('La porte de communication','L’axe du passage est décalé par rapport à celui des deux salles. Les vantaux sont dégagés dans la visite.'),
4540:('Au seuil de l’Aumônerie','Après le mur de séparation, les supports deviennent ronds et le regard porte jusqu’au fond de la salle.'),
4810:('Les travées de l’Aumônerie','La file de six colonnes sépare les deux nefs. Le parcours longe les baies.'),
5077:('Le dernier regard','Le mouvement ralentit face à la baie du fond. La prise continue s’arrête dans l’Aumônerie.')}
with (p/'Trajectoire.csv').open() as f:poses=[list(map(float,r[1:])) for r in list(csv.reader(f))[1:]]
def conv(x,y,bas=False):return round((181 if bas else 321)+5*x,2),round((401 if bas else 35)-5*y,2)
def pos(i):return conv(*poses[i-1][:2],i>=3390)
def serie(a,b):return ' '.join('%.1f,%.1f'%pos(i) for i in [*range(a,b,5),b])
def image(i):
    x,y=pos(i);z=poses[i-1][2];a=poses[i-1][5]
    d=(p/'Rendus'/f'Film-23-{i}.jpg').read_bytes()
    return dict(n=i,x=x,y=y,z=round(70.35+z,2),angle=round(-degrees(a),1),titre=photos[i][0],detail=photos[i][1],photo='data:image/jpeg;base64,'+base64.b64encode(d).decode())
def plan():
    g=[]
    def poly(l,bas=False,fill='#e8e6da'):
        pts=' '.join('%.2f,%.2f'%conv(x,y,bas) for x,y in l)
        g.append(f'<polygon points="{pts}" fill="{fill}" stroke="#9b9e8b" stroke-width="1.05"/>')
    def rect(x,y,u,v,bas=False,m=None):
        l=[(x,y),(u,y),(u,v),(x,v)]
        poly([m(*q) for q in l] if m else l,bas)
    def dot(x,y,r,bas=False):
        u,v=conv(x,y,bas);g.append(f'<circle cx="{u}" cy="{v}" r="{r}" fill="#b1ac99"/>')
    rect(-46.9,-62.4,-31.4,-57.7);rect(-31.4,-61.2,-27.5,-57.8)
    rect(-4.824,-25.621,-1.756,3.37,m=pm);rect(-1.8,-25.057,5.1,-23.341,m=pm)
    rect(-1.84,-3.18,27.7,3.18,m=pm)
    for i in [3.77,7.49,11.26,15.04,18.8,22.56]:dot(*pm(i,0),1.54)
    poly([pm(27.67,-.216),(-20.1,-28.099),(-20.1,-24.99),(-21.45,-24.99),(-21.45,-19.1),(-22.77,-19.1),(-22.77,-24.99),pm(27.67,3.207)],False,'#efdec6')
    poly([(-27.17,-2.08),(-.38,-2.08),(-.38,-17.07),(-7.94,-19.42),(-26,-21.51),(-26,-17.07),(-27.17,-17.07)])
    for x in [-23.33,-19.49,-15.64,-11.76,-7.91,-4.06]:
        for y in [-5.67,-11.36]:dot(x,y,2.1)
    for k in [False,True]:
        poly([(-31.3,-2.56),(-27.14,-4.83),(-27.14,-3.34),(-30.7,-1.54)],k,'#ecd8b8')
        x,y=conv(CX,CY,k)
        g.append(f'<circle cx="{x}" cy="{y}" r="7.1" fill="#f7e4c7" stroke="#9c6127"/>')
    rect(-27.17,-13.91,-1.424,-2.137,True)
    for x in [-23.33,-19.49,-15.64,-11.76,-7.91,-4.06]:
        for y in [-5.67,-10.77]:dot(x,y,1.7,True)
    rect(-1.47,-7.37,.47,-6.03,True);rect(.464,-13.2,34.86,-3.3,True)
    for i in range(1,7):dot(.464+4.914*i,-8.2555,1.56,True)
    for l,r,t in [(1,3390,'#156858'),(3390,5088,'#ad592a')]:
        g.append(f'<polyline points="{serie(l,r-(r==3390))}" fill="none" stroke="{t}" stroke-width="2.45" stroke-linecap="round" stroke-linejoin="round"/>')
    return ''.join(g)
html="""<!doctype html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>La traversée de la Merveille · Repérages</title>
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
aside{border-left:1px solid #c6c4b6;padding-left:7%}svg{width:100%;display:block;max-height:510px;margin:12px auto 8px}
svg text{font-size:12px;fill:#304948;font-weight:500}#map{touch-action:manipulation}
small{display:block;font-size:12.5px;color:#526262;line-height:1.55}
@media(max-width:760px){.grid{grid-template-columns:1fr;gap:16px}aside{border:0;border-top:1px solid #c6c4b6;padding:18px 0 0}
svg{max-height:420px}header{align-items:start}header span+span{text-align:right}.kicker{font-size:10px}.controls{gap:8px}.row{flex-wrap:wrap;gap:5px}nav button{font-size:12px;padding:7px 9px}}
</style></head><body><main>
<header class="kicker"><span>Le Mont-Saint-Michel &nbsp; / &nbsp; L’abbaye</span><span>Scène 23 &nbsp; / &nbsp; 3 min 32 s</span></header>
<h1>La traversée de la Merveille</h1>
<nav aria-label="Choisir une étape"><button data-start="0">La Roue</button>
<button data-start="1">Saint-Étienne</button><button data-start="2">Le degré</button>
<button data-start="4">Le promenoir</button><button data-start="7">La galerie</button>
<button data-start="13">Les Chevaliers</button><button data-start="17">La vis</button>
<button data-start="23">Le Cellier</button><button data-start="27">L’Aumônerie</button></nav>
<noscript>Activer JavaScript pour parcourir les 30 vues intégrées au fichier.</noscript>
<div class="grid"><section><img id="shot" alt="">
<div class="controls"><button id="prev" aria-label="Vue précédente">←</button>
<input type="range" aria-label="Photogramme" min="0" max="29" step="1" value="14" id="slide">
<button id="next" aria-label="Vue suivante">→</button><span id="count" class="mono"></span></div>
<div aria-live="polite"><div class="row"><span class="kicker" id="number"></span><span class="mono" id="stamp"></span></div>
<h2 id="place"></h2><p id="detail"></p></div></section>
<aside><div class="row"><span class="kicker">Position de l’objectif</span><span id="alt" class="mono"></span></div>
<svg id="map" viewBox="0 0 365 505" role="img" aria-label="Tracé des deux niveaux de la maquette, haut puis bas">
__MAP__
<g fill="none" stroke="#69776d" stroke-width="1.1"><path d="M10 24H351M10 394H351M322 302v-34m-5 8l5-8 5 8 M298 324v-5h25v5"/></g>
<text x="10" y="15" style="font-weight:bold;fill:#156858">01   /   Vers les Chevaliers</text>
<text x="10" y="385" style="font-weight:bold;fill:#9b4a26">02   /   Vers l’Aumônerie</text>
<g><text x="108" y="48">La vis</text><text x="228" y="39">Chevaliers</text>
<text x="223" y="148">Galerie sud</text><text x="76" y="163">Promenoir</text>
<text x="59" y="259">Grand degré</text><text x="77" y="358">Saint-Étienne</text>
<text x="192" y="338">Roue</text><text x="317" y="259">N</text><text x="300" y="340">5 m</text>
<text x="9" y="447">Vis</text><text x="84" y="489">Cellier</text><text x="230" y="489">Aumônerie</text></g>
<g id="pin"><circle r="10" fill="#f7f5ee"/><path d="M0 -17L-7 6L0 3L7 6Z" fill="#153336" stroke="#fff" stroke-width="1.2"/></g></svg>
<small>La flèche indique le regard. Les deux schémas se rejoignent par la vis. Les altitudes sont celles du modèle et les contours sont simplifiés.</small></aside></div>
<footer><span>30 vues Cycles · Flèches du clavier ou curseur pour parcourir les images</span><span>Projet Mont-Saint-Michel 3D · bdubois-builds</span></footer>
</main><script>
const views=__VIEWS__;
const byId=id=>document.getElementById(id),tabs=Array.from(document.querySelectorAll('nav button'));
let index=0;
function select(i){
 index=Math.min(views.length-1,Math.max(0,i));const v=views[index],sec=Math.floor((v.n-1)/24),pad=n=>String(n).padStart(2,'0');
 byId('shot').src=v.photo;byId('shot').alt=v.detail;byId('place').textContent=v.titre;byId('detail').textContent=v.detail;
 byId('pin').setAttribute('transform','translate('+v.x+' '+v.y+') rotate('+v.angle+')');
 byId('alt').textContent=v.z.toFixed(2).replace('.',',')+' m';
 byId('count').textContent=pad(index+1)+' / '+views.length;byId('number').textContent='Image '+v.n+' / 5 088';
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
select(14);
</script></body></html>"""
if __name__=='__main__':
    assert len(photos)==30 and len(poses)==5088
    page=html.replace('__MAP__',plan()).replace('__VIEWS__',json.dumps([image(i) for i in photos],ensure_ascii=False))
    (p/'Parcours.html').write_text(page,encoding='utf-8')
