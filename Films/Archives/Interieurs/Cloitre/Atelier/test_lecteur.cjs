// Contrôle des commandes du lecteur dans Node, sans charger de page ni de module externe.
const fs = require('node:fs'), path = require('node:path'), vm = require('node:vm');
const assert = require('node:assert/strict');
const html = fs.readFileSync(path.join(__dirname,'../Parcours.html'),'utf8');
class Element {
    constructor() {
        this.style={setProperty(k,v){this[k]=v}};
        this.dataset={};this.props={};this.children=[];
        this.clientWidth=320;this.offsetLeft=0;this.value='120';this.parentNode={clientWidth:900,offsetLeft:0};
    }
    append(...a){this.children.push(...a)}
    appendChild(a){this.children.push(a)}
    setAttribute(k,v){this.props[k]=v}
    showModal(){this.open=true}
    focus(){}
    close(){this.open=false}
}
const ids={};
for(const [,id] of html.matchAll(/ id="([^"]+)"/g)){
    assert(!ids[id]);ids[id]=new Element();if(id==='separateur')ids[id].value='50';
}
function boutons(type){
    return Array.from(html.matchAll(new RegExp('data-'+type+'="(\\d+)"','g')),m=>{
        const b=new Element(); b.dataset[type]=m[1];return b
    })
}
const stations=boutons('n'),menus=boutons('act');
const doc={createElement(){return new Element()},getElementById(k){return ids[k]},querySelectorAll(k){return k==='[data-act]'?menus:stations},addEventListener(n,fn){this[n]=fn}};
let tick=null;
const contexte={document:doc,location:{hash:''},setInterval(fn){tick=fn;return 1},clearInterval(){tick=null}};
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],contexte,{timeout:10000});
assert.equal(ids.bande.children.length,105);
assert.equal(menus.length,7);
assert.equal(stations.length,105);
for(const b of menus){b.onclick();assert.equal(b.props['aria-pressed'],'true')}
for(const b of stations){
    b.onclick();assert(ids.info.textContent.replace(/\s/g,'').endsWith('Image'+b.dataset.n));
    assert(ids.titre.textContent.length>2);
}
assert(ids.apres.disabled);
ids.avant.onclick();assert.equal(ids.rail.value,104);
ids.rail.value=9;ids.rail.oninput();assert.equal(ids.rail.value,9);
ids.zoom.onclick();assert(ids.grand.open);ids.gapres.onclick();assert.equal(ids.rail.value,10);ids.fermer.onclick();assert(!ids.grand.open);
ids.ouvrir.onclick();assert(ids.superpose.open);ids.separateur.value='25';ids.separateur.oninput();
assert.equal(ids.duo.style['--part'],'25%');ids.croix.onclick();assert(!ids.superpose.open);
ids.lecture.onclick();assert(tick);tick();assert.equal(ids.rail.value,11);
for(let i=0;i<94;i++)tick();
assert.equal(ids.rail.value,105);assert.equal(tick,null);
console.log('Commandes JS validées avec DOM simulé. 7 étapes, 105 repères, zoom, curseur, comparaison et diaporama.');

ids.profil.getBoundingClientRect=()=>({left:0,width:740});
ids.profil.setPointerCapture=()=>{};
ids.profil.onpointerdown({pointerId:1,clientX:10});
assert.equal(ids.rail.value,1);
ids.profil.onpointerdown({pointerId:1,clientX:10+720*1296/11999});
assert.equal(ids.rail.value,17);
ids.profil.onkeydown({key:'End', preventDefault(){},stopPropagation(){}});
assert.equal(ids.profil.props['aria-valuenow'],105);
console.log('Profil de visite vérifié au départ, au raccord et à la fin.');

ids.lirecoupe.onclick();assert(ids.section.open);
assert.equal(ids.largeur.textContent,'1,54 m');
for(let n=5;n<=275;n++){
 ids.regle.value=n;ids.regle.oninput();
 assert(!ids.traverse.props.d.includes('NaN'));
}
assert(Number(ids.droite.props.cx)-Number(ids.gauche.props.cx)<70);
ids.dans.onclick();assert(!ids.section.open);
assert(ids.info.textContent.endsWith('481'));
console.log('Coupe B–B, 271 hauteurs testées et retour dans la traversée.');
