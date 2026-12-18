// Photogrammetry scan of the Mont (Drones-Center for the CMN, 2022, CC BY 4.0), web LODs.
import * as THREE from 'three'
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js'
import {fetchBytes} from './packed.js'

const ASSETS = new URL('../assets/', import.meta.url)

export async function loadScan({level = 'hd', material, onProgress} = {}) {
  await MeshoptDecoder.ready
  const buffer = (await fetchBytes(new URL(`scan_${level}.bin.png`, ASSETS).href, onProgress)).buffer
  const dv = new DataView(buffer)
  if (dv.getUint32(0, true) !== 0x4e414353) throw new Error('scan : format inconnu')
  const jl = dv.getUint32(4, true)
  const meta = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 8, jl)))
  let at = 8 + jl + ((4 - jl % 4) % 4)
  const group = new THREE.Group()
  group.name = 'scan'
  const loader = new THREE.TextureLoader()
  const loads = []
  for (const part of meta.parts) {
    const vb = new Uint16Array(part.verts * 6)
    MeshoptDecoder.decodeVertexBuffer(new Uint8Array(vb.buffer), part.verts, 12, new Uint8Array(buffer, at, part.vbytes))
    at += part.vbytes
    const ib = new Uint32Array(part.indices)
    MeshoptDecoder.decodeIndexBuffer(new Uint8Array(ib.buffer), part.indices, 4, new Uint8Array(buffer, at, part.ibytes))
    at += part.ibytes
    const inter = new THREE.InterleavedBuffer(vb, 6)
    const g = new THREE.BufferGeometry()
    g.setAttribute('position', new THREE.InterleavedBufferAttribute(inter, 3, 0, false))
    g.setAttribute('uv', new THREE.InterleavedBufferAttribute(inter, 2, 4, true))
    g.setAttribute('npack', new THREE.InterleavedBufferAttribute(inter, 1, 3, false))
    g.setIndex(new THREE.BufferAttribute(ib.length < 65536 ? new Uint16Array(ib) : ib, 1))
    g.boundingBox = new THREE.Box3(new THREE.Vector3(0, 0, 0), new THREE.Vector3(65535, 65535, 65535))
    g.boundingSphere = g.boundingBox.getBoundingSphere(new THREE.Sphere())
    const [u0, u1, v0, v1] = part.uv
    const texLevel = level === 'hd' ? 'hd' : 'sd'
    const mat = material(part.material)
    loads.push(new Promise(ok => loader.load(new URL(`scan${part.material}_${texLevel}.webp`, ASSETS).href, t => {
      t.flipY = false
      t.colorSpace = THREE.SRGBColorSpace
      t.anisotropy = 8
      t.repeat.set(u1 - u0, v1 - v0)
      t.offset.set(u0, v0)
      t.updateMatrix()
      mat.uniforms.map.value = t
      mat.uniforms.uvTransform.value.copy(t.matrix)
      ok()
    }, undefined, ok)))
    const mesh = new THREE.Mesh(g, mat)
    mesh.position.fromArray(meta.origin)
    mesh.scale.fromArray(meta.scale)
    mesh.matrixAutoUpdate = false
    mesh.updateMatrix()
    mesh.receiveShadow = true
    group.add(mesh)
  }
  await Promise.all(loads)
  return {group, meta}
}
