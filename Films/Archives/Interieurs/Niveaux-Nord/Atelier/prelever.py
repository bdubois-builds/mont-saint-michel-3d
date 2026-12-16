"""Relevé indépendant de la scène 00. Les mailles ne sont jamais réenregistrées dans le master."""
from repere import *
from mathutils import Matrix,Euler
from hashlib import sha256
from pathlib import Path
import os
p=Path(__file__).resolve().parents[1]
src=Path(os.environ.get('MASTER_NORD',p.parent/'Trente-Cierges'/'Mont-Saint-Michel-Trente-Cierges.blend'))
cache=p/'calculs';cache.mkdir(exist_ok=True)
def charges():
    assert sha256(src.read_bytes()).hexdigest()=='d8ab44e7cbcfc368df98f6fc3358f6527309a21c17b99a66c3ceed54d9bcab03'
    bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
    assert len(bpy.data.libraries)==9 and not any(o.is_missing for o in bpy.data.objects)
    S=bpy.data.scenes
    def scene(j):return next(s for s in S if s.name.startswith('%02d •'%j))
    H=fixe(scene(27).objects['HT • Repère des Hôtes'])
    assert abs(H.translation.z-69.36)<.001
    T=Matrix.Translation((0,0,69.36))@H.inverted()
    # Coordonnées HT, hauteur monde, comme dans les plans de l'atlas avec 69,36 m ajoutés.
    pistes={};marques={};matrices={};obj=scene(0)
    for sc in [27,22,28]:
        s=scene(sc);c=s.camera
        fs=sorted([f for f in c.animation_data.action.fcurves if f.data_path in ['location','rotation_euler']],key=lambda f:(f.data_path,f.array_index))
        assert len(fs)==6 and s.frame_start==1 and not c.constraints
        V=T@fixe(c.parent)@c.matrix_parent_inverse
        traj=np.array([[f.evaluate(i) for f in fs] for i in range(1,s.frame_end+1)])
        poses=np.array([[*(V@Vector(r[:3])),*(V.to_3x3()@Euler(r[3:]).to_matrix()@Vector((0,0,-1)))] for r in traj])
        print('Caméra',sc,len(poses),poses[0,:3].round(2),poses[-1,:3].round(2))
        pistes[str(sc)]=poses
        marques[str(sc)]=sorted((i.frame,i.name) for i in s.timeline_markers)
    for m in json.loads((p/'Passages.json').read_text())['passages']:
        v=m.get('controle')
        if not v:continue
        M=T@fixe(scene(v['scene']).objects[v['repere']])
        pts=[list(M@Vector(s)) for s in v['seuils']]
        matrices[m['id']]=dict(M=np.array(M).tolist(),seuils=pts)
        print(m['id'],np.round(pts[0],2),np.round(pts[-1],2))
    np.savez(cache/'pistes.npz',**pistes)
    (p/'Reperes.json').write_text(json.dumps(dict(master=sha256(src.read_bytes()).hexdigest(),vers_HT=np.array(T).tolist(),raccords=matrices,marques=marques),ensure_ascii=False,indent=1))
    # Grille d'accélération par colonne XY. Chaque position est couverte dans un voisinage de plus d'un mètre.
    grille=np.zeros((400,400),np.int32);coor=lambda v:np.clip(np.floor(2*v+200).astype('i'),0,399)
    for a in pistes.values():
        x,y=coor(a[:,:2]).T
        assert min(x.min(),y.min())>6 and max(x.max(),y.max())<394
        for i in range(-3,4):
            for j in range(-3,4):grille[x+i,y+j]=1
    # Escalier d'entrée au cloître, absent du parcours 27.
    from itertools import product
    grille[192:212,150:192]=1
    g=np.pad(grille.cumsum(0).cumsum(1),((1,0),(1,0)))
    def autour(bas,haut):
        x,y=coor(bas[...,:2]).T;a,b=(coor(haut[...,:2])+1).T
        return (g[a,b]-g[x,b]-g[a,y]+g[x,y]>0)&(bas[...,2]<92)&(haut[...,2]>60)
    # Plans de coupe sur toute la largeur de la Merveille. Nord à gauche sur les sections.
    plans={'O':3.48,'E':31.49,'T':11.2,'P':-23.8}
    plans['V']=matrices['PM-CH']['seuils'][3][0]
    print('Section du vestibule',plans['V'])
    plans['A']=matrices['PM-AQ']['seuils'][0][0]-3.
    plans['D']=matrices['PM-TC']['seuils'][1][0]+1.9
    from section import coupe,couche
    details={k:[] for k in plans}
    ms={};index=[];total=0
    for o in sorted(obj.objects,key=lambda el:el.name):
        if o.type!='MESH' or o.hide_render or not len(o.data.vertices) or o.name.startswith('Atmosphère de l’abbatiale'):continue
        bb=boite(o,T);l,h=bb.min(0),bb.max(0)
        if h[2]<59 or l[2]>108:continue
        axes=[k for k,val in plans.items() if l[0]<val<h[0] and l[1]<19 and h[1]>-60 and couche(o)]
        if not axes and not autour(l,h):continue
        v,t=geometrie(o,T,True)
        for k in axes:
            pol=coupe(v,t,0,plans[k],(1,2),(-59,59.2,18,107.5))
            if pol:details[k].append([couche(o),o.name,pol])
        if not autour(l,h):continue
        q=v[t]
        tt=t[autour(q.min(1),q.max(1))]
        if len(tt)==0:continue
        ids,inv=np.unique(tt.ravel(),return_inverse=True)
        code='m%04d'%len(index)
        ms[code+'v']=v[ids].astype('f');ms[code+'t']=inv.reshape((-1,3)).astype('i')
        index.append([code,o.name,len(tt)]);total+=len(tt)
    print('Mailles',len(index),total,'faces')
    (p/'Intersections.json').write_text(json.dumps(dict(axes=plans,dessins=details),separators=(',',':'),ensure_ascii=False))
    (cache/'noms.json').write_text(json.dumps(index,ensure_ascii=False));np.savez(cache/'geometry.npz',**ms)
if __name__=='__main__':charges()
