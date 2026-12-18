// Extract the eagle from CDMX Eagle's sculpt pack (MIT, nim442) for the three.js port.
import fs from 'node:fs'
import zlib from 'node:zlib'
import {flightDetail} from '../../ext/cdmx/cdmx-eagle/src/native/flight-detail.js'
import {STRIDE} from '../../ext/cdmx/cdmx-eagle/src/native/materials.js'
import {MeshoptEncoder} from 'meshoptimizer'
await MeshoptEncoder.ready
const all=zlib.gunzipSync(fs.readFileSync('../../ext/cdmx/cdmx-eagle/public/art/sculpt.bin.gz'))
const buf=all.buffer.slice(all.byteOffset,all.byteOffset+all.byteLength)
const size=new Uint32Array(buf,0,1)[0]
const pack=JSON.parse(new TextDecoder().decode(new Uint8Array(buf,4,size)))
const offset=(size+7)&~3
const v=new Uint8Array(buf,offset,pack.nv*STRIDE)
const e=new Uint32Array(buf,offset+v.byteLength,pack.ne)
const names=['mantle','wings','feet','head','tail']
let nv=0
for(const n of names){const m=pack.models[n];nv=Math.max(nv,m.v+m.nv);console.log(n,m.v,m.nv,m.e,m.ne)}
// LOD index lists from the original re-indexing (level 1 chase size, level 2 coarse)
const bird=flightDetail(pack,v)
console.log('extra',Object.keys(bird.extra).length,bird.index.length)
const lods=[[],[],[]]
const shift=(a,base)=>{const o=new Uint32Array(a.length);for(let i=0;i<a.length;i++)o[i]=a[i]+base;return o}
for(const n of names){const m=pack.models[n];lods[0].push(shift(e.subarray(m.e,m.e+m.ne),m.v))}
for(const [k,m] of Object.entries(bird.extra)){
  const base=pack.models[k.split('_')[0]].v
  lods[k.endsWith('2')?2:1].push(shift(bird.index.subarray(m.e,m.e+m.ne),base))
}
console.log(Object.entries(bird.extra).slice(0,12).map(([k,m])=>k+':'+m.ne).join(' '))
const cat=a=>{const n=a.reduce((s,x)=>s+x.length,0),o=new Uint32Array(n);let p=0;for(const x of a){o.set(x,p);p+=x.length}return o}
const idx=lods.map(cat)
for(const [i,x] of idx.entries()){let mx=0;for(const q of x)if(q>mx)mx=q;console.log('lod',i,x.length/3,'tris max index',mx,'nv',nv)}
const verts=new Uint8Array(v.buffer,v.byteOffset,nv*STRIDE)
// surface ids present
const ids=new Map();for(let i=0;i<nv;i++){const s=verts[i*STRIDE+27];ids.set(s,(ids.get(s)||0)+1)}
console.log('surfaces',[...ids].sort((a,b)=>b[1]-a[1]))
const vEnc=MeshoptEncoder.encodeVertexBuffer(verts,nv,STRIDE)
const iEnc=idx.map(x=>MeshoptEncoder.encodeIndexBuffer(new Uint8Array(x.buffer,x.byteOffset,x.byteLength),x.length,4))
const w=pack.models.wings
const meta={nv,stride:STRIDE,vertexBytes:vEnc.length,lods:idx.map((x,i)=>({count:x.length,bytes:iEnc[i].length})),
  wingData:{shafts:w.shafts,springs:w.springs,tips:w.tips,contact:w.contact,feet:w.feet,head:w.head,tail:w.tail,clefts:w.clefts},
  credit:'Eagle model and rig: CDMX Eagle by nim442, MIT License'}
const json=Buffer.from(JSON.stringify(meta))
const head=Buffer.alloc(8);head.writeUInt32LE(0x4c474145,0);head.writeUInt32LE(json.length,4)
const pad=Buffer.alloc((4-json.length%4)%4,32)
fs.writeFileSync('../site/assets/eagle.bin',Buffer.concat([head,json,pad,Buffer.from(vEnc),...iEnc.map(b=>Buffer.from(b))]))
// light edition: vertices used by LOD1 and LOD2 only
{
  const used=new Int32Array(nv).fill(-1);let n=0
  for(const l of [idx[1],idx[2]])for(const v of l)if(used[v]<0)used[v]=n++
  const vs=new Uint8Array(n*STRIDE)
  for(let v=0;v<nv;v++)if(used[v]>=0)vs.set(verts.subarray(v*STRIDE,v*STRIDE+STRIDE),used[v]*STRIDE)
  const li=[idx[1],idx[2]].map(l=>Uint32Array.from(l,v=>used[v]))
  const ve=MeshoptEncoder.encodeVertexBuffer(vs,n,STRIDE)
  const ie=li.map(x=>MeshoptEncoder.encodeIndexBuffer(new Uint8Array(x.buffer),x.length,4))
  const m2={...meta,nv:n,vertexBytes:ve.length,lods:[{count:0,bytes:0},...li.map((x,i)=>({count:x.length,bytes:ie[i].length}))]}
  const j2=Buffer.from(JSON.stringify(m2));const h2=Buffer.alloc(8);h2.writeUInt32LE(0x4c474145,0);h2.writeUInt32LE(j2.length,4)
  fs.writeFileSync('../site/assets/eagle_sd.bin',Buffer.concat([h2,j2,Buffer.alloc((4-j2.length%4)%4,32),Buffer.from(ve),...ie.map(b=>Buffer.from(b))]))
  console.log('sd vertices',n,'bytes',ve.length)
}
console.log('raw',verts.length,'enc',vEnc.length,iEnc.map(b=>b.length))
