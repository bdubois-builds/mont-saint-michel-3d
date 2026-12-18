// A loose flock of herring gulls wheeling around the Mont: one instanced draw, wings flapped on the GPU.
import * as THREE from 'three'
import {ATMOS} from './world.js'

function gullGeometry() {
  // forward is -z, span along x. part: 0 body, 1 inner wing, 2 outer wing. side: -1 / 1
  const P = [], A = [], C = []
  const white = [.92, .92, .9], grey = [.62, .65, .68], black = [.08, .08, .09], beak = [.85, .7, .2]
  const tri = (a, b, c, part, side, col) => { for (const v of [a, b, c]) { P.push(...v); A.push(part, side); C.push(...col) } }
  // body (a slim double cone)
  const nose = [0, 0, -.36], tail = [0, .01, .3], l = [-.05, 0, -.05], r = [.05, 0, -.05], top = [0, .05, -.06], bot = [0, -.05, -.04]
  tri(nose, top, l, 0, 0, white); tri(nose, r, top, 0, 0, white); tri(nose, l, bot, 0, 0, white); tri(nose, bot, r, 0, 0, white)
  tri(tail, l, top, 0, 0, white); tri(tail, top, r, 0, 0, white); tri(tail, bot, l, 0, 0, white); tri(tail, r, bot, 0, 0, white)
  tri([0, .01, -.36], [-.012, 0, -.44], [.012, 0, -.44], 0, 0, beak)
  tri([-.07, .005, .18], [.07, .005, .18], [0, .01, .34], 0, 0, white)
  for (const s of [-1, 1]) {
    const x = v => [v[0] * s, v[1], v[2]]
    // inner wing: root to elbow
    const r0 = x([.04, .02, -.12]), r1 = x([.04, .02, .06]), e0 = x([.42, .02, -.1]), e1 = x([.42, .02, .1])
    tri(r0, e0, r1, 1, s, grey); tri(r1, e0, e1, 1, s, grey)
    // outer wing, tip black
    const t0 = x([.78, .0, -.02]), t1 = x([.72, .0, .08])
    tri(e0, t0, e1, 2, s, grey); tri(e1, t0, t1, 2, s, black)
  }
  const g = new THREE.BufferGeometry()
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3))
  g.setAttribute('wing', new THREE.Float32BufferAttribute(A, 2))
  g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3))
  return g
}

export function createGulls(atmos, bay, count = 22) {
  const g = gullGeometry()
  const phase = new Float32Array(count)
  for (let i = 0; i < count; i++) phase[i] = Math.random() * 6.28
  g.setAttribute('phase', new THREE.InstancedBufferAttribute(phase, 1))
  const m = new THREE.ShaderMaterial({
    uniforms: {...atmos.uniforms},
    side: THREE.DoubleSide,
    vertexShader: `
      attribute vec2 wing;attribute vec3 color;attribute float phase;
      uniform float time;
      varying vec3 vColor;varying vec3 vWorld;varying vec3 vN;
      void main(){
        vec3 p=position;
        float beat=sin(time*(5.2+.8*fract(phase*3.7))+phase);
        float glide=step(.55,fract(time*.07+phase*.16));
        float a=mix(beat*.62,.06+.04*sin(time+phase),glide);
        if(wing.x>.5){
          float s=wing.y;
          float c=cos(a),sn=sin(a)*s;
          vec3 q=p;
          p.x=q.x*c-q.y*sn;p.y=q.x*sn+q.y*c;
          if(wing.x>1.5){ // outer wing bends further
            float b=a*.7;vec3 e=vec3(.42*s*c,.42*sn,0.);
            vec3 d=p-e;float cb=cos(b),sb=sin(b)*s;
            p=e+vec3(d.x*cb-d.y*sb,d.x*sb+d.y*cb,d.z);
          }
        }
        vec4 w=modelMatrix*instanceMatrix*vec4(p,1.);
        vWorld=w.xyz;vColor=color;
        vN=normalize(mat3(modelMatrix*instanceMatrix)*vec3(-sin(a)*wing.y,cos(a),0.));
        gl_Position=projectionMatrix*viewMatrix*w;
      }`,
    fragmentShader: ATMOS + `
      varying vec3 vColor;varying vec3 vWorld;varying vec3 vN;
      void main(){
        float l=abs(dot(normalize(vN),sunDir));
        vec3 col=vColor*(zenithColor*.9+horizonColor*.4+sunColor*.45*l);
        col=applyAtmosphere(col*exposure,vWorld);
        gl_FragColor=vec4(col,1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`
  })
  const mesh = new THREE.InstancedMesh(g, m, count)
  mesh.frustumCulled = false
  const birds = []
  for (let i = 0; i < count; i++) {
    birds.push({
      R: 150 + Math.random() * 380, h: 25 + Math.random() * 110, w: (.035 + Math.random() * .05) * (Math.random() < .5 ? -1 : 1),
      a: Math.random() * 6.28, wob: Math.random() * 6.28, cx: (Math.random() - .5) * 120, cz: (Math.random() - .5) * 120
    })
  }
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(0, 0, 0, 'YXZ'), S = new THREE.Vector3(1.6, 1.6, 1.6), V = new THREE.Vector3()
  function update(dt, t) {
    const tide = atmos.uniforms.tide.value
    for (let i = 0; i < count; i++) {
      const b = birds[i]
      b.a += b.w * dt
      const R = b.R * (1 + .12 * Math.sin(t * .05 + b.wob))
      const x = b.cx + Math.cos(b.a) * R, z = b.cz - Math.sin(b.a) * R
      const floor = Math.max(bay.solid(x, z), tide) + 8
      const y = Math.max(floor, b.h + 6 * Math.sin(t * .3 + b.wob))
      const dir = Math.sign(b.w)
      const yaw = b.a + (dir > 0 ? 0 : Math.PI)
      E.set(.05 * Math.sin(t + b.wob), yaw, dir * .35)
      Q.setFromEuler(E)
      M.compose(V.set(x, y, z), Q, S)
      mesh.setMatrixAt(i, M)
    }
    mesh.instanceMatrix.needsUpdate = true
  }
  return {mesh, update}
}
