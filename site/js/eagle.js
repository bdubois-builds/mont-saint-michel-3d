// The eagle of CDMX Eagle (nim442, MIT License) rendered with three.js.
// Mesh, LODs and wing rig come from the original game; the shading is a port.
import * as THREE from 'three'
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js'
import {raptor,birdBones} from './rig.js'
import {fetchBytes} from './packed.js'

const STRIDE = 40

function decode(buffer) {
  const dv = new DataView(buffer)
  if (dv.getUint32(0, true) !== 0x4c474145) throw new Error('eagle.bin : format inconnu')
  const jsonLength = dv.getUint32(4, true)
  const meta = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 8, jsonLength)))
  let at = 8 + jsonLength + ((4 - jsonLength % 4) % 4)
  const verts = new Uint8Array(meta.nv * STRIDE)
  MeshoptDecoder.decodeVertexBuffer(verts, meta.nv, STRIDE, new Uint8Array(buffer, at, meta.vertexBytes))
  at += meta.vertexBytes
  const lods = meta.lods.map(l => {
    const idx = new Uint32Array(l.count)
    if (!l.count) return idx
    MeshoptDecoder.decodeIndexBuffer(new Uint8Array(idx.buffer), l.count, 4, new Uint8Array(buffer, at, l.bytes))
    at += l.bytes
    return idx
  })
  return {meta, verts, lods}
}

function buildGeometry({meta, verts, lods}) {
  const n = meta.nv
  const f32 = new Float32Array(verts.buffer), i8 = new Int8Array(verts.buffer), i16 = new Int16Array(verts.buffer)
  const pos = new Float32Array(n * 3), nor = new Int8Array(n * 4), uv = new Float32Array(n * 2)
  const pig = new Uint8Array(n * 4), joint = new Int16Array(n * 4), rim = new Uint8Array(n * 4)
  for (let i = 0; i < n; i++) {
    const f = i * 10, b = i * STRIDE, s = i * 20
    pos[i * 3] = f32[f]; pos[i * 3 + 1] = f32[f + 1]; pos[i * 3 + 2] = f32[f + 2]
    nor[i * 4] = i8[b + 12]; nor[i * 4 + 1] = i8[b + 13]; nor[i * 4 + 2] = i8[b + 14]; nor[i * 4 + 3] = i8[b + 15]
    uv[i * 2] = f32[f + 4]; uv[i * 2 + 1] = f32[f + 5]
    pig[i * 4] = verts[b + 24]; pig[i * 4 + 1] = verts[b + 25]; pig[i * 4 + 2] = verts[b + 26]; pig[i * 4 + 3] = verts[b + 27]
    joint[i * 4] = i16[s + 14]; joint[i * 4 + 1] = i16[s + 15]; joint[i * 4 + 2] = i16[s + 16]; joint[i * 4 + 3] = i16[s + 17]
    rim[i * 4] = verts[b + 36]; rim[i * 4 + 1] = verts[b + 37]; rim[i * 4 + 2] = verts[b + 38]; rim[i * 4 + 3] = verts[b + 39]
  }
  const g = new THREE.BufferGeometry()
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3))
  g.setAttribute('normal4', new THREE.BufferAttribute(nor, 4, true))
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2))
  g.setAttribute('pigment', new THREE.BufferAttribute(pig, 4, true))
  g.setAttribute('joint', new THREE.BufferAttribute(joint, 4, false))
  g.setAttribute('rim', new THREE.BufferAttribute(rim, 4, true))
  const indices = lods.map(l => new THREE.BufferAttribute(l, 1))
  g.setIndex(indices[0])
  g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 0, 0), 1.6)
  g.boundingBox = new THREE.Box3(new THREE.Vector3(-1.6, -0.6, -1.6), new THREE.Vector3(1.6, 0.6, 1.6))
  return {geometry: g, indices}
}

const skinChunk = /* glsl */`
uniform highp sampler2D boneTex;
attribute vec4 normal4;
attribute vec4 pigment;
attribute vec4 joint;
attribute vec4 rim;
varying vec4 vPig;
varying vec4 vRim;
varying vec2 vEUv;
mat4 boneAt(float j){
  int y=int(j+.5);
  return mat4(texelFetch(boneTex,ivec2(0,y),0),texelFetch(boneTex,ivec2(1,y),0),
              texelFetch(boneTex,ivec2(2,y),0),texelFetch(boneTex,ivec2(3,y),0));
}
`
function skinnedVertex(shader, withNormal = true) {
  shader.vertexShader = shader.vertexShader
    .replace('#include <common>', '#include <common>\n' + skinChunk)
    .replace('#include <beginnormal_vertex>', `
      float wB=joint.z/16384.;
      mat4 bind=boneAt(joint.x)*(1.-wB)+boneAt(joint.y)*wB;
      vec3 ca=bind[0].xyz,cb=bind[1].xyz,cc=bind[2].xyz;
      vec3 objectNormal=normalize(mat3(cross(cb,cc),cross(cc,ca),cross(ca,cb))*normal4.xyz);
      vPig=pigment;vRim=rim;vEUv=uv;
    `)
    .replace('#include <begin_vertex>', `vec3 transformed=(bind*vec4(position,1.)).xyz;`)
  if (!withNormal) {
    shader.vertexShader = shader.vertexShader.replace('#include <beginnormal_vertex>', '')
  }
}

const shadeChunk = /* glsl */`
uniform sampler2D plumageMap;
uniform sampler2D plumageTrace;
uniform sampler2D downMap;
uniform sampler2D downTrace;
uniform vec3 sunDirView;
uniform vec3 sunTint;
uniform float translucency;
varying vec4 vPig;
varying vec4 vRim;
varying vec2 vEUv;
float eSurf;
float eCavity=1.;
float eRough=.86;
float eAo=1.;
`

function eagleMaterial(maps, sun) {
  const m = new THREE.MeshStandardMaterial({side: THREE.DoubleSide, roughness: .86, metalness: 0})
  m.userData.uniforms = {
    boneTex: {value: null}, plumageMap: {value: maps.plumage}, plumageTrace: {value: maps.plumageTrace},
    downMap: {value: maps.down}, downTrace: {value: maps.downTrace},
    sunDirView: {value: new THREE.Vector3(0, 1, 0)}, sunTint: {value: new THREE.Color(1, .95, .85)},
    translucency: {value: .55}
  }
  m.onBeforeCompile = shader => {
    Object.assign(shader.uniforms, m.userData.uniforms)
    skinnedVertex(shader)
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', '#include <common>\n' + shadeChunk)
      .replace('#include <map_fragment>', `
        eSurf=floor(vPig.w*255.+.5);
        vec3 base=vPig.rgb*vPig.rgb*4.;
        if(eSurf==9.||eSurf==64.){
          vec2 st=eSurf==64.?vec2(.938,.876):vEUv;
          vec4 paint=texture2D(plumageMap,st);
          if(paint.a<.42)discard;
          vec4 tr=texture2D(plumageTrace,st);
          base*=paint.rgb;eRough=mix(.55,1.,tr.b);eCavity=mix(.55,1.,tr.a);
        }else if(eSurf==26.){
          vec4 paint=texture2D(downMap,vEUv);
          if(paint.a<.42)discard;
          vec4 tr=texture2D(downTrace,vEUv);
          base*=paint.rgb;eRough=mix(.6,1.,tr.b);eCavity=mix(.6,1.,tr.a);
        }else if(eSurf==36.){
          // iris and pupil under the cornea (golden-brown, as in an adult golden eagle)
          float r=length(vEUv),a=atan(vEUv.y,vEUv.x);
          vec3 iris=mix(vec3(.62,.38,.12),vec3(.30,.16,.05),smoothstep(.22,.72,r))*(.86+.14*sin(a*37.+r*9.));
          base=r<.27?vec3(.01):(r<.74?iris:vec3(.05,.04,.03));
          eRough=.05;
        }
        else if(eSurf==37.){eRough=.42;}
        else if(eSurf==38.){eRough=.73;}
        else if(eSurf==57.||eSurf==58.){eRough=.55;}
        vec2 face=gl_FrontFacing?vRim.xz:vRim.yw;
        eAo=mix(.377,1.,mix(face.x,face.y,.316))*eCavity;
        diffuseColor.rgb=base;
      `)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=eRough;')
      .replace('#include <aomap_fragment>', `
        reflectedLight.indirectDiffuse*=eAo;
        reflectedLight.directDiffuse*=mix(1.,eAo,.5);
        // Light passing through thin vanes when the sun is behind them.
        float through=saturate(dot(-normal,sunDirView));
        float thin=(eSurf==9.||eSurf==26.||eSurf==38.)?1.:0.;
        reflectedLight.directDiffuse+=thin*translucency*through*through*diffuseColor.rgb*sunTint*vec3(1.,.82,.6);
      `)
  }
  m.customProgramCacheKey = () => 'eagle-plumage'
  return m
}

function eagleDepthMaterial(maps, uniforms, distance = false) {
  const m = distance ? new THREE.MeshDistanceMaterial({side: THREE.DoubleSide}) : new THREE.MeshDepthMaterial({depthPacking: THREE.RGBADepthPacking, side: THREE.DoubleSide})
  m.onBeforeCompile = shader => {
    shader.uniforms.boneTex = uniforms.boneTex
    shader.uniforms.plumageMap = uniforms.plumageMap
    shader.uniforms.downMap = uniforms.downMap
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\n' + skinChunk)
      .replace('#include <begin_vertex>', `
        float wB=joint.z/16384.;
        mat4 bind=boneAt(joint.x)*(1.-wB)+boneAt(joint.y)*wB;
        vPig=pigment;vRim=rim;vEUv=uv;
        vec3 transformed=(bind*vec4(position,1.)).xyz;`)
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', '#include <common>\nuniform sampler2D plumageMap;uniform sampler2D downMap;varying vec4 vPig;varying vec4 vRim;varying vec2 vEUv;')
      .replace('#include <alphatest_fragment>', `
        float s=floor(vPig.w*255.+.5);
        if(s==9.&&texture2D(plumageMap,vEUv).a<.42)discard;
        if(s==26.&&texture2D(downMap,vEUv).a<.42)discard;`)
  }
  m.customProgramCacheKey = () => 'eagle-depth' + distance
  return m
}

const ASSETS = new URL('../assets/', import.meta.url)
export async function loadEagle({url = new URL('eagle.bin.png', ASSETS).href, lod = 0, onProgress} = {}) {
  await MeshoptDecoder.ready
  const texLoader = new THREE.TextureLoader()
  const tex = (name, srgb) => new Promise((ok, ko) => texLoader.load(new URL(name + '.webp', ASSETS).href, t => {
    t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace
    t.wrapS = t.wrapT = THREE.RepeatWrapping
    t.anisotropy = 8
    ok(t)
  }, undefined, ko))
  const [buffer, plumage, plumageTrace, down, downTrace] = await Promise.all([
    fetchBytes(url, onProgress).then(b => b.buffer), tex('plumage', true), tex('trace_plumage', false), tex('down', true), tex('trace_down', false)])
  const data = decode(buffer)
  const {geometry, indices} = buildGeometry(data)
  geometry.setIndex(indices[Math.min(lod, indices.length - 1)])
  let currentLodInit = Math.min(lod, indices.length - 1)

  const rig = raptor(data.meta.wingData)
  const boneData = new Float32Array(4 * 4 * birdBones)
  const boneTex = new THREE.DataTexture(boneData, 4, birdBones, THREE.RGBAFormat, THREE.FloatType)
  boneTex.needsUpdate = true
  const material = eagleMaterial({plumage, plumageTrace, down, downTrace})
  material.userData.uniforms.boneTex.value = boneTex
  const mesh = new THREE.Mesh(geometry, material)
  mesh.frustumCulled = false
  mesh.castShadow = true
  mesh.receiveShadow = true
  mesh.customDepthMaterial = eagleDepthMaterial(null, material.userData.uniforms)
  mesh.customDistanceMaterial = eagleDepthMaterial(null, material.userData.uniforms, true)

  const group = new THREE.Group()
  group.add(mesh)

  let currentLod = currentLodInit
  function setLod(l) {
    l = Math.min(l, indices.length - 1)
    while (l < indices.length - 1 && !indices[l].count) l++
    if (l === currentLod) return
    currentLod = l
    geometry.setIndex(indices[l])
  }
  function pose(dt, input) {
    rig.update(dt, input)
    boneData.set(rig.palette)
    boneTex.needsUpdate = true
  }
  return {group, mesh, rig, pose, setLod, indices, uniforms: material.userData.uniforms, credit: data.meta.credit}
}
