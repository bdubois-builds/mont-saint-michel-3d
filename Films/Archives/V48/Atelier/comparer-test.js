const assert=require('node:assert/strict'),fs=require('node:fs');
const html=fs.readFileSync('Comparer.html','utf8');
const elements={},boutons=Array.from(html.matchAll(/data-shot="([^"]+)"/g),m=>({dataset:{shot:m[1]},setAttribute(k,v){this[k]=v}}));
const document={querySelectorAll(){return boutons},getElementById(id){return elements[id]??={style:{},value:'50',parentNode:{},selectedIndex:0}}};
eval(html.split('<script>')[1].split('</script>')[0]);
assert.equal(boutons.length,8);
let reperes=0;
for(const b of boutons){
 b.onclick();assert.equal(boutons.filter(el=>el['aria-pressed']==='true').length,1);
 const atlas=b.dataset.shot==='Atlas';
 const nombre={GalerieHaute:5,Logis:4,Poulain:3}[b.dataset.shot]||0;
 assert.equal(elements.reperage.hidden,nombre===0);
 assert(elements.cible.hidden && elements.donnees.hidden);
 for(let j=1;j<=nombre;j++){
   elements.choix.selectedIndex=j;
   elements.choix.onchange();
   assert(!elements.cible.hidden && !elements.donnees.hidden);
   for(const k of ['top','left'])assert(parseFloat(elements.cible.style[k])>0 && parseFloat(elements.cible.style[k])<100);
   assert(elements.pointA.textContent.startsWith('V47'));
   assert(elements.pointB.textContent.startsWith('V48'));
   reperes++;
 }
 assert.equal(elements.options.hidden,!atlas);
 for(let i=0;i<(atlas?9:1);i++){
  if(atlas){elements.direction.selectedIndex=i;elements.direction.onchange()}
  assert.equal(elements.left.href,elements.old.src);
  assert.equal(elements.right.href,elements.new.src);
  for(const img of [elements.old,elements.new])assert(fs.existsSync(img.src),img.src);
  for(const value of [0,25,70,100]){
   elements.slider.value=String(value);elements.slider.oninput();
   assert.equal(elements.split.style.left,value+'%');
   assert.equal(elements.old.style.clipPath,'inset(0 '+(100-value)+'% 0 0)');
  }
 }
}
console.log('7 paires Cycles et 9 paires de cartes contrôlées');

assert.equal(reperes,12);console.log('12 repères comparés en coordonnées du Mont');
