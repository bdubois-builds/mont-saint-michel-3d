// Contrôle hors navigateur des filtres, des libellés et du point sélectionné.
const fs=require('fs'),assert=require('node:assert/strict');
const html=fs.readFileSync('Relief.html','utf8');
const res=JSON.parse(fs.readFileSync('Mesures/ecarts.json'));
const zones=Array.from(html.split('id="zone">')[1].split('</select>')[0].matchAll(/<option>([^<]+)</g),m=>m[1]);
const fake={},document={getElementById(id){return fake[id]??={style:{},value:'0',clientWidth:700,clientHeight:480,selectedIndex:0,setAttribute(k,v){this[k]=v},getContext(){return new Proxy({}, {get(){return ()=>{}}})},getBoundingClientRect(){return {left:0,top:0}}}}};
const window={devicePixelRatio:1.5,addEventListener(){}};
const script=html.split('<script>')[1].split('</script>')[0];
eval(script+'\n'+`
assert.equal(zones.length,5);
for(const [i,k] of zones.entries()){
 $('zone').selectedIndex=i;$('zone').value=k;$('zone').onchange();
 for(const b of [0,21,22]){
  $('bande').value=b;$('bande').onchange();
  let reference=res[k][b||'ensemble'];
  assert.equal(pts.length,reference.n);
  assert.ok(pixels.flat().every(Number.isFinite));
  for (let [id,vers] of [['a','avant'],['b','apres']]){
   $(id).onclick();assert.equal($(id)['aria-pressed'],'true');
   assert.ok(Math.abs(parseFloat($('med').textContent.replace(',','.'))-reference[vers][1]*100)<.061);
   $('max').onclick();assert.ok(Math.abs(ecart(pts[idx])-reference[vers][3])<.0002);
   $('indice').value=0;$('indice').oninput();assert.equal(idx,0);
   cv.onclick({clientX:pixels[1][0],clientY:pixels[1][1]});assert.equal(idx,1);
  }
 }
}
console.log("Carte vérifiée · 30 combinaisons");
`);
