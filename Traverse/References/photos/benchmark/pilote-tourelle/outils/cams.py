# Caméras définies dans le repère de la tour (u vers l’est du chevet, v vers le nord, z NGF) -> monde
import json, math, sys
CTR=(0.29,0.46); A=math.radians(14.684)
def W(u,v,z): return [round(CTR[0]+u*math.cos(A)-v*math.sin(A),3), round(CTR[1]+u*math.sin(A)+v*math.cos(A),3), z]
def cam(id,loc,look,lens=35,res=(1280,720),**k):
    d=dict(id=id,loc=W(*loc),look=W(*look),lens=lens,res=list(res)); d.update(k); return d
def ortho(id,loc,look,scale,res=(1280,720)):
    return dict(id=id,loc=W(*loc),look=W(*look),ortho=scale,res=list(res))
