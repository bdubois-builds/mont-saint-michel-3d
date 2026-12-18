export const clamp=(x,l=0,h=1)=>Math.max(l,Math.min(x,h))
export const damp=(a,b,k,t)=>a+(b-a)*(-Math.expm1(-k*t))
