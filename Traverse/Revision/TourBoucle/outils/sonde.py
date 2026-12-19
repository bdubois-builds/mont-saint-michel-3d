"""Sonder les hauteurs du modèle par lancers de rayons verticaux (lecture seule, scène allégée aux seuls ouvrages de l'enceinte)."""
import bpy, sys, json, math
from mathutils import Vector
src, finv, freg, dst = sys.argv[sys.argv.index('--')+1:]
inv=json.load(open(finv)); reg=set(json.load(open(freg))['rendus']); O=inv['objets']
COLS={'Remparts','Portes','Courtines • blocage','Estran • maçonnerie littorale','Maisons','Couvertures • faîtages, solins et zinc','Relief'}
def garde(n,o):
    if n not in reg or o['type']!='MESH': return False
    c=o['cols']
    return any(x in COLS for x in c) or any(x.startswith(('V25','V28')) or 'Liberté' in x or 'Courtines' in x or 'Archères' in x or 'Couvre-murs' in x or 'Moellons' in x or 'Rive' in x or 'Dalles de schiste' in x or 'Gargouilles' in x for x in c)
noms={n for n,o in O.items() if garde(n,o)}
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
with bpy.data.libraries.load(src, link=False) as (de, vers): vers.objects=[n for n in de.objects if n in noms]
for o in vers.objects: s.collection.objects.link(o)
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
def z(x,y):
    ok,pt,nrm,idx,ob,mw=s.ray_cast(dg,Vector((x,y,400)),Vector((0,0,-1)))
    return (round(pt.z,2),ob.name) if ok else (None,None)
TOURS={'Tour du Roy':(45.5,-121.5,4.4),'Tour de l’Arcade':(60.2,-113.7,4.5),'Tour de la Liberté':(112.6,-92.6,6.5),'Tour Basse':(137.9,-34.5,7.5),
       'Tour Cholet':(137.4,11.4,6.0),'Tour Boucle':(132.1,35.5,9.0),'Tour du Nord':(80.0,80.2,7.0)}
res={}
for nom,(cx,cy,r) in TOURS.items():
    pts=[]
    for i in range(-20,21):
        for j in range(-20,21):
            x=cx+i*r/14; y=cy+j*r/14
            h,ob=z(x,y)
            if h is not None: pts.append((math.hypot(x-cx,y-cy),h,ob,x,y))
    d={}
    for a,b,cle in ((0,.5*r,'coeur'),(.5*r,r,'couronne'),(r,1.45*r,'abords')):
        hs=sorted(p[1] for p in pts if a<=p[0]<b)
        if hs: d[cle]={'min':hs[0],'q10':hs[len(hs)//10],'med':hs[len(hs)//2],'q90':hs[len(hs)*9//10],'max':hs[-1]}
    top=max(pts,key=lambda p:p[1] if p[0]<r else -1)
    d['objet_du_sommet']=top[2]; d['objets_coeur']=sorted({p[2] for p in pts if p[0]<.5*r})[:6]
    res[nom]=d
json.dump(res,open(dst,'w'),ensure_ascii=False,indent=1)
