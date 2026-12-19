"""Visite géométrique GPU. Les teintes Blender viennent des matières d'affichage.
Éclairage de travail, ombres sur les triangles de la V62. Pour les shaders natifs, voir les photos Cycles.
"""
import sys, time, json, math, os
from pathlib import Path as P
import numpy as np
import mitsuba as mi
mi.set_variant("cuda_ad_rgb")
import drjit as dr
from PIL import Image
F=mi.Float; U=mi.UInt32; V=mi.Vector3f; C=mi.Color3f
def opaque(t,v):
    a=t(v);dr.make_opaque(a);return a
def lire(p):return json.loads(P(p).read_text())
def monter():
    global m,s,mat,teintes,uv,atlas,cartes,modes
    t=time.time()
    pts=np.memmap('Cache/points.bin',dtype='f4',mode='c')
    tr=np.memmap('Cache/faces.bin',dtype='u4',mode='c')
    m=mi.Mesh('Mont-Saint-Michel',len(pts)//3,len(tr)//3)
    e=mi.traverse(m)
    e['vertex_positions']=F(pts);e['faces']=U(tr);e.update()
    s=mi.load_dict({'type':'scene','mont':m},optimize=False)
    mat=U(np.memmap('Cache/mat.bin',dtype='u4',mode='c'))
    meta=lire('Controle/matieres.json')
    def couleur(q):
        if min(q['c'])>.69 and q['b'] is not None:return q['b']
        if q['n'].startswith('Feuillage estival'):return [.10,.17,.027]
        return q['c']
    teintes=C(np.array([couleur(q)for q in meta],dtype='f4').T.copy())
    uv=F(np.memmap('Cache/uv.bin',dtype='f4',mode='c'))
    atlas=dr.cuda.UInt8(np.memmap('Cache/atlas.bin',dtype='u1',mode='c'))
    cartes=mi.Vector3u(np.array([q.get('carte',[0,0,0])for q in meta],dtype='u4').T.copy())
    modes=U(np.array([q.get('mode',0)for q in meta],dtype='u4'))
    dr.eval(uv,atlas,cartes,modes)
    dr.eval(mat,teintes);dr.sync_thread()
    print('Géométrie',m.vertex_count(),m.face_count(),round(time.time()-t,3),flush=True)

def sat(x):return dr.clip(x,0.,1.)
def bruit(pt,freq):
    v=pt*freq
    q=dr.floor(v);f=v-q;f=f*f*(3.-2.*f)
    k=U(mi.Vector3i(q).x)+U(mi.Vector3i(q).y)*15731+U(mi.Vector3i(q).z)*789221
    def h(s):
        u=((k+s)^U(0xad33443))*1597334677
        u=(u^(u>>16))*2246822519
        return F((u^(u>>13))&65535)*(1./65535.)
    def ligne(s):return dr.lerp(h(s),h(s+1),f.x)
    def plan(s):return dr.lerp(ligne(s),ligne(s+15731),f.y)
    return dr.lerp(plan(0),plan(789221),f.z)-.5
def normal(idx,ok):
    tri=m.face_indices(idx,ok)
    a,b,c=[m.vertex_position(v,ok)for v in tri]
    return dr.normalize(dr.cross(b-a,c-a))
def camera(pose,w,h):
    x,y,z,a,b=pose;a=math.radians(a);b=math.radians(b)
    axe=V(math.cos(a)*math.cos(b),math.sin(a)*math.cos(b),math.sin(b))
    droite=V(math.sin(a),-math.cos(a),0)
    haut=dr.cross(droite,axe)
    return opaque(V,[x,y,z]),opaque(V,axe),opaque(V,droite),opaque(V,haut)
def peindre(c,coord,a,p,n,j,ok):
    # UV de chaque coin de triangle évalué. Projection métrique sur les surfaces
    # à matériau procédural qui utilisent les cartes de grain communes.
    offset,w,h=dr.gather(mi.Vector3u,cartes,a,ok)
    mode=dr.gather(U,modes,a,ok)
    utilise=ok & (w>0)
    u,v=coord
    def interp(k):
        def valeur(i):return dr.gather(F,uv,j*6+i+k,utilise & (mode==1))
        return valeur(0)*(1-u-v)+valeur(2)*u+valeur(4)*v
    i=interp(0)
    t=interp(1)
    profil=dr.abs(n.z)<.6
    cote=profil & (dr.abs(n.x)>dr.abs(n.y))
    i=dr.select(mode==2,dr.select(cote,p.y,p.x)*.44,i)
    t=dr.select(mode==2,dr.select(profil,p.z,p.y)*.44,t)
    index=3*(offset + U((t-dr.floor(t))*F(h))*w + U((i-dr.floor(i))*F(w)))
    def canal(k):
        return dr.square(F(dr.gather(dr.cuda.UInt8,atlas,index+k,utilise))*(1/255.))
    e=C(canal(0),canal(1),canal(2))
    pigment=dr.clip(.37+2.5*(e.x+e.y+e.z)/3,.58,1.48)
    return dr.select(utilise,dr.select(mode==2,c*pigment,dr.lerp(c*.38,e,.94)),c)
def lancer(pose,w,h):
    o,vu,r,u=camera(pose,w,h)
    i=dr.arange(U,w*h)
    px,py=F(i%w)+.5,F(i//w)+.5
    sc=2*math.tan(math.radians(43))/w
    v=dr.normalize(vu+r*((px-w*.5)*sc)+u*((h*.5-py)*sc))
    ray=mi.Ray3f(o+v*.035,v)
    pi=s.ray_intersect_preliminary(ray,coherent=True)
    ok=pi.is_valid()
    j=pi.prim_index
    n=normal(j,ok)
    n=dr.select(dr.dot(n,v)<0.,n,-n)
    p=dr.select(ok,ray(pi.t),V(0.))
    a=dr.gather(U,mat,j,ok)
    c=dr.gather(C,teintes,a,ok)
    c=peindre(c,pi.prim_uv,a,p,n,j,ok)
    soleil=dr.normalize(V(.46,-.55,.77))
    nd=sat(dr.dot(soleil,n))
    o=p+n*.002
    visible=~s.ray_test(mi.Ray3f(o,soleil),coherent=True,active=ok & (nd>0))
    l=mi.Ray3f(o,dr.normalize(n+V(.15,.03,1.01)))
    l.maxt=3.4
    oc=s.ray_intersect_preliminary(l,coherent=True,active=ok)
    ao=dr.select(oc.is_valid(),.51+.49*sat(oc.t/3.4),1.)
    base=dr.maximum(c,C(.006))
    grain=1.+.17*bruit(p,1.1)+.19*bruit(p,8.)+.24*bruit(p,45.)
    ciel=C(.12,.32,.72)+dr.square(sat(1.-v.z))*C(.90,.82,.57)
    bleu=C(.56,.68,.86)*(.81+.35*n.z)*ao
    direct=dr.select(visible,nd,0.)*C(1.98,1.73,1.39)
    col=base*(bleu+direct)*grain
    brume=1.-dr.exp(-.0025*dr.maximum(pi.t-14,0.))
    col=dr.select(ok,dr.lerp(col,ciel,brume),ciel)
    col=dr.sqrt(sat(col*1.34/(col+.80)))
    return dr.cuda.UInt8(dr.ravel(sat(col)*255.+.5))
def photo(pose,w=960,h=540):
    image=lancer(pose,w,h)
    return image.numpy().reshape(h,w,3)
if __name__=='__main__':
    monter()
    for i in range(16):
        t=time.time()
        a=photo([103.12,-96.05,16.65,50.+i,-7.])
        print('Image',i,a.shape,round(time.time()-t,4),flush=True)
        if i in (1,15):Image.fromarray(a).save(f'Essais/G{i}.jpg',quality=94)

