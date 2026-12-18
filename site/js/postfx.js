// Light shafts toward the sun and a film grade (vignette, grain, fringes, speed blur) for the high-quality tier.
import * as THREE from 'three'
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js'

export function createGodRays() {
  const pass = new ShaderPass({
    uniforms: {
      tDiffuse: {value: null}, sunUv: {value: new THREE.Vector2(.5, .5)}, strength: {value: 0},
      tint: {value: new THREE.Color(1, .85, .6)}, threshold: {value: 1.2}, aspect: {value: 1}
    },
    vertexShader: `varying vec2 vUv;void main(){vUv=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fragmentShader: `
      uniform sampler2D tDiffuse;uniform vec2 sunUv;uniform float strength;uniform vec3 tint;uniform float threshold;uniform float aspect;
      varying vec2 vUv;
      float hash(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
      void main(){
        vec4 base=texture2D(tDiffuse,vUv);
        if(strength<=0.){gl_FragColor=base;return;}
        vec2 d=vUv-sunUv;
        const int N=40;
        vec2 stepv=d/float(N)*.92;
        vec2 uv=vUv-stepv*hash(vUv*913.7);
        float decay=1.;vec3 acc=vec3(0.);
        for(int i=0;i<N;i++){
          uv-=stepv;
          vec3 c=texture2D(tDiffuse,clamp(uv,0.,1.)).rgb;
          float l=max(dot(c,vec3(.2126,.7152,.0722))-threshold,0.);
          acc+=min(c,vec3(8.))*l*decay;
          decay*=.962;
        }
        float fall=1./(1.+4.*dot(d*vec2(aspect,1.),d*vec2(aspect,1.)));
        gl_FragColor=vec4(base.rgb+acc*tint*strength*fall/float(N),base.a);
      }`
  })
  const v = new THREE.Vector3(), fwd = new THREE.Vector3()
  function update(camera, sunDir, sunColor) {
    v.copy(camera.position).addScaledVector(sunDir, 1000).project(camera)
    camera.getWorldDirection(fwd)
    const facing = fwd.dot(sunDir)
    pass.uniforms.sunUv.value.set(v.x * .5 + .5, v.y * .5 + .5)
    pass.uniforms.strength.value = Math.max(0, (facing - .15) / .85) ** 1.5 * 1.7
    pass.uniforms.tint.value.copy(sunColor).multiplyScalar(1 / Math.max(sunColor.r, 1e-3))
    pass.uniforms.aspect.value = camera.aspect
  }
  return {pass, update}
}

export function createGrade() {
  const pass = new ShaderPass({
    uniforms: {tDiffuse: {value: null}, time: {value: 0}, speed: {value: 0}, resolution: {value: new THREE.Vector2(1, 1)}},
    vertexShader: `varying vec2 vUv;void main(){vUv=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fragmentShader: `
      uniform sampler2D tDiffuse;uniform float time;uniform float speed;uniform vec2 resolution;
      varying vec2 vUv;
      float hash(vec2 p){vec3 p3=fract(vec3(p.xyx)*.1031);p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);}
      void main(){
        vec2 c=vUv-.5;
        float r=length(c);
        // radial speed blur and lens fringes toward the edges
        vec2 dir=c*(.0035+speed*.022)*smoothstep(.12,.7,r);
        vec3 col=vec3(0.);
        for(int i=0;i<6;i++){
          float k=float(i)/5.;
          vec2 o=dir*k;
          col.r+=texture2D(tDiffuse,vUv-o*1.25).r;
          col.g+=texture2D(tDiffuse,vUv-o).g;
          col.b+=texture2D(tDiffuse,vUv-o*.75).b;
        }
        col/=6.;
        // gentle grade: warm highlights, cooler shadows, a touch more body
        float l=dot(col,vec3(.2126,.7152,.0722));
        col=mix(vec3(l),col,1.08);
        col*=mix(vec3(.96,.99,1.05),vec3(1.04,1.,.95),smoothstep(.05,1.2,l));
        // vignette and grain
        col*=1.-.32*pow(r*1.35,2.4);
        float g=hash(vUv*resolution+fract(time*7.31)*311.)-.5;
        col+=g*.018*(.25+sqrt(max(l,0.)));
        gl_FragColor=vec4(max(col,0.),1.);
      }`
  })
  return pass
}
