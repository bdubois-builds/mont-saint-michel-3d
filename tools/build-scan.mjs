// Web LODs of the Drones-Center scan of Mont-Saint-Michel (CC BY 4.0), registered to the project frame.
// node build-scan.mjs  -> ../site/assets/scan_{hd,sd}.bin + per-material textures built separately
import fs from 'node:fs'
import {MeshoptSimplifier, MeshoptEncoder} from 'meshoptimizer'
await MeshoptSimplifier.ready; await MeshoptEncoder.ready
MeshoptSimplifier.useExperimentalFeatures = true

const SRC = '/home/claude/geo/Sources-geographiques/sources/modeles/'
const reg = JSON.parse(fs.readFileSync(SRC + 'recalage_Drones.json'))
const M = reg.raw_to_local
const fd = fs.openSync(SRC + 'Drones-Center.glb', 'r')
const head = Buffer.alloc(20); fs.readSync(fd, head, 0, 20, 0)
const jsonLen = head.readUInt32LE(12)
const jbuf = Buffer.alloc(jsonLen); fs.readSync(fd, jbuf, 0, jsonLen, 20)
const gltf = JSON.parse(jbuf.toString())
const binStart = 20 + jsonLen + 8
const binLen = fs.fstatSync(fd).size - binStart
const bin = Buffer.alloc(binLen); fs.readSync(fd, bin, 0, binLen, binStart)

function accessor(i) {
  const a = gltf.accessors[i], bv = gltf.bufferViews[a.bufferView]
  const comps = {SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4}[a.type]
  const off = (bv.byteOffset || 0) + (a.byteOffset || 0)
  const T = {5126: Float32Array, 5125: Uint32Array, 5123: Uint16Array}[a.componentType]
  const stride = bv.byteStride ? bv.byteStride / T.BYTES_PER_ELEMENT : comps
  const src = new T(bin.buffer, bin.byteOffset + off, (a.count - 1) * stride + comps)
  if (stride === comps) return T === Uint16Array || T === Uint32Array ? new Uint32Array(src) : new Float32Array(src)
  const out = new Float32Array(a.count * comps)
  for (let k = 0; k < a.count; k++) for (let c = 0; c < comps; c++) out[k * comps + c] = src[k * stride + c]
  return out
}

const byMat = new Map()
for (const mesh of gltf.meshes) for (const p of mesh.primitives) {
  const list = byMat.get(p.material) || []
  list.push(p); byMat.set(p.material, list)
}

const levels = {hd: .32, sd: .11}
const out = {hd: [], sd: []}
const bounds = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9]
for (const [mat, prims] of [...byMat].sort((a, b) => a[0] - b[0])) {
  // merge primitives, transform raw -> local (E,N,Z) -> three (x=E, y=Z, z=-N)
  let nv = 0, ni = 0
  const parts = prims.map(p => {
    const P = accessor(p.attributes.POSITION), U = accessor(p.attributes.TEXCOORD_0), I = accessor(p.indices)
    nv += P.length / 3; ni += I.length
    return {P, U, I}
  })
  const pos = new Float32Array(nv * 3), uv = new Float32Array(nv * 2), idx = new Uint32Array(ni)
  let vo = 0, io = 0
  for (const {P, U, I} of parts) {
    const n = P.length / 3
    for (let k = 0; k < n; k++) {
      const x = P[k * 3], y = P[k * 3 + 1], z = P[k * 3 + 2]
      const E = M[0][0] * x + M[0][1] * y + M[0][2] * z + M[0][3]
      const N = M[1][0] * x + M[1][1] * y + M[1][2] * z + M[1][3]
      const Z = M[2][0] * x + M[2][1] * y + M[2][2] * z + M[2][3]
      const o = (vo + k) * 3
      pos[o] = E; pos[o + 1] = Z; pos[o + 2] = -N
      bounds[0] = Math.min(bounds[0], E); bounds[1] = Math.min(bounds[1], Z); bounds[2] = Math.min(bounds[2], -N)
      bounds[3] = Math.max(bounds[3], E); bounds[4] = Math.max(bounds[4], Z); bounds[5] = Math.max(bounds[5], -N)
      uv[(vo + k) * 2] = U[k * 2]; uv[(vo + k) * 2 + 1] = U[k * 2 + 1]
    }
    for (let k = 0; k < I.length; k++) idx[io + k] = I[k] + vo
    vo += n; io += I.length
  }
  // weld split borders (same position and uv)
  const key = new Map(), remap = new Uint32Array(nv)
  let unique = 0
  for (let k = 0; k < nv; k++) {
    const s = pos[k * 3].toFixed(4) + ',' + pos[k * 3 + 1].toFixed(4) + ',' + pos[k * 3 + 2].toFixed(4) + ',' + uv[k * 2].toFixed(6) + ',' + uv[k * 2 + 1].toFixed(6)
    let r = key.get(s)
    if (r === undefined) { r = unique++; key.set(s, r) }
    remap[k] = r
  }
  const wp = new Float32Array(unique * 3), wu = new Float32Array(unique * 2)
  for (let k = 0; k < nv; k++) { const r = remap[k]; wp.set(pos.subarray(k * 3, k * 3 + 3), r * 3); wu.set(uv.subarray(k * 2, k * 2 + 2), r * 2) }
  for (let k = 0; k < ni; k++) idx[k] = remap[idx[k]]
  console.log('material', mat, 'verts', nv, '->', unique, 'tris', ni / 3)
  for (const [level, ratio] of Object.entries(levels)) {
    const target = Math.floor(ni * ratio / 3) * 3
    const [simp, err] = MeshoptSimplifier.simplifyWithAttributes(idx, wp, 3, wu, 2, [0.5, 0.5], null, target, 0.02, ['LockBorder'])
    // compact
    const map = new Int32Array(unique).fill(-1)
    let n = 0
    const ci = new Uint32Array(simp.length)
    for (let k = 0; k < simp.length; k++) { const v = simp[k]; if (map[v] < 0) map[v] = n++; ci[k] = map[v] }
    const cp = new Float32Array(n * 3), cu = new Float32Array(n * 2)
    for (let v = 0; v < unique; v++) if (map[v] >= 0) { cp.set(wp.subarray(v * 3, v * 3 + 3), map[v] * 3); cu.set(wu.subarray(v * 2, v * 2 + 2), map[v] * 2) }
    const cn = new Float32Array(n * 3)
    for (let k = 0; k < ci.length; k += 3) {
      const a = ci[k] * 3, b = ci[k + 1] * 3, c = ci[k + 2] * 3
      const e1x = cp[b] - cp[a], e1y = cp[b + 1] - cp[a + 1], e1z = cp[b + 2] - cp[a + 2]
      const e2x = cp[c] - cp[a], e2y = cp[c + 1] - cp[a + 1], e2z = cp[c + 2] - cp[a + 2]
      const nx = e1y * e2z - e1z * e2y, ny = e1z * e2x - e1x * e2z, nz = e1x * e2y - e1y * e2x
      for (const v of [a, b, c]) { cn[v] += nx; cn[v + 1] += ny; cn[v + 2] += nz }
    }
    console.log('  ', level, 'tris', simp.length / 3, 'verts', n, 'err', err.toFixed(5))
    out[level].push({mat, pos: cp, uv: cu, idx: ci, nor: cn})
  }
}
console.log('bounds', bounds.map(b => b.toFixed(2)).join(' '))

// Quantized interleaved vertices: int16 x,y,z,pad + uint16 u,v (12 bytes), meshopt-encoded.
const B = bounds
{
  const chunks = []
  for (const p of out.sd) { const h2 = Buffer.alloc(8); h2.writeUInt32LE(p.pos.length / 3, 0); h2.writeUInt32LE(p.idx.length, 4); chunks.push(h2, Buffer.from(p.pos.buffer.slice(0)), Buffer.from(p.idx.buffer.slice(0))) }
  fs.writeFileSync('scan_sd_raw.bin', Buffer.concat(chunks))
}
const span = [B[3] - B[0], B[4] - B[1], B[5] - B[2]]
const qscale = span.map(s => s / 65534)
for (const [level, parts] of Object.entries(out)) {
  const meta = {origin: [B[0], B[1], B[2]], scale: qscale, parts: [], credit: 'Le Mont Saint Michel, Drones-Center pour le Centre des monuments nationaux, 2022, CC BY 4.0'}
  const blobs = []
  for (const p of parts) {
    const n = p.pos.length / 3
    const vb = new Uint16Array(n * 6)
    let u0 = 1e9, u1 = -1e9, v0 = 1e9, v1 = -1e9
    for (let k = 0; k < n; k++) { u0 = Math.min(u0, p.uv[k * 2]); u1 = Math.max(u1, p.uv[k * 2]); v0 = Math.min(v0, p.uv[k * 2 + 1]); v1 = Math.max(v1, p.uv[k * 2 + 1]) }
    for (let k = 0; k < n; k++) {
      for (let c = 0; c < 3; c++) vb[k * 6 + c] = Math.round((p.pos[k * 3 + c] - B[c]) / qscale[c])
      { // octahedral normal in two bytes
        let x = p.nor[k * 3], y = p.nor[k * 3 + 1], z = p.nor[k * 3 + 2]
        const l = Math.abs(x) + Math.abs(y) + Math.abs(z) || 1
        x /= l; y /= l; z /= l
        if (y < 0) { const ox = x, oz = z; x = (1 - Math.abs(oz)) * Math.sign(ox || 1); z = (1 - Math.abs(ox)) * Math.sign(oz || 1) }
        const qa = Math.round((x * .5 + .5) * 255), qb = Math.round((z * .5 + .5) * 255)
        vb[k * 6 + 3] = qa * 256 + qb
      }
      vb[k * 6 + 4] = Math.round((p.uv[k * 2] - u0) / (u1 - u0) * 65535)
      vb[k * 6 + 5] = Math.round((p.uv[k * 2 + 1] - v0) / (v1 - v0) * 65535)
    }
    const order = MeshoptEncoder.reorderMesh(p.idx, true, true)
    // reorderMesh returns [remap, unique]; apply
    const [remap, uniqueCount] = order
    const vb2 = new Uint16Array(uniqueCount * 6)
    for (let k = 0; k < n; k++) if (remap[k] !== 0xffffffff) vb2.set(vb.subarray(k * 6, k * 6 + 6), remap[k] * 6)
    const venc = MeshoptEncoder.encodeVertexBuffer(new Uint8Array(vb2.buffer), uniqueCount, 12)
    const ienc = MeshoptEncoder.encodeIndexBuffer(new Uint8Array(p.idx.buffer), p.idx.length, 4)
    meta.parts.push({material: p.mat, verts: uniqueCount, indices: p.idx.length, vbytes: venc.length, ibytes: ienc.length, uv: [u0, u1, v0, v1]})
    blobs.push(Buffer.from(venc), Buffer.from(ienc))
  }
  const json = Buffer.from(JSON.stringify(meta))
  const h = Buffer.alloc(8); h.writeUInt32LE(0x4e414353, 0); h.writeUInt32LE(json.length, 4)
  const pad = Buffer.alloc((4 - json.length % 4) % 4, 32)
  const file = Buffer.concat([h, json, pad, ...blobs])
  fs.writeFileSync(`../site/assets/scan_${level}.bin`, file)
  console.log(level, (file.length / 1e6).toFixed(1), 'MB')
  // simplified geometry for the collision grid

}
