const fs=require('fs'), vm=require('vm'), assert=require('assert')
const html=fs.readFileSync('Comparer.html','utf8')
const script=html.split('<script>')[1].split('</script>')[0]
const node=()=>({children:[],dataset:{},setAttribute(a,b){this[a]=b},append(b){this.children.push(b)}})
const nodes={},bar=node(), style={}
const document={getElementById:id=>nodes[id]??=node(),querySelector:s=>bar,createElement:node,documentElement:{style:{setProperty:(k,v)=>style[k]=v}}}
document.getElementById('slider').value='34'
vm.runInNewContext(script,{document})
assert.equal(bar.children.length,4)
for(const b of bar.children) {
  b.onclick()
  assert.equal(bar.children.filter(c=>c['aria-pressed']==='true').length,1)
  for(const [k,j] of [['a','Initial'],['b','Corrige']]) {
    assert.equal(nodes[k].download,b.dataset.nom+'-'+j+'.jpg')
    assert(fs.readFileSync('Images/'+nodes[k].download).equals(Buffer.from(nodes[k].href.split(',')[1],'base64')))
  }
}
for (const x of [0,10,45,97,100]) {
 nodes.slider.value=String(x); nodes.slider.oninput()
 assert.equal(style['--pct'],x+'%');assert.equal(nodes.left.hidden,x<14);assert.equal(nodes.right.hidden,x>79)
}
console.log('4 boutons, 8 images, 5 positions du curseur vérifiés sous Node.js')
