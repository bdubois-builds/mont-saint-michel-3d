"""Repères sur le modèle par visée des tirages. Hors transparence et déplacement des shaders."""
from commun import *
from math import tan,atan
# Fractions du cadre, mesurées depuis l’angle supérieur gauche.
points={
  'F07':[(.345,.45),(.56,.68),(.525,.79),(.57,.85)],
  'F13':[(.35,.82),(.51,.83),(.57,.88),(.64,.76),(.28,.69),(.64,.68)],
  'F14':[(.51,.76),(.72,.88),(.76,.562),(.738,.505),(.766,.62),(.72,.29),(.68,.47)],
  'F15':[(.25,.66),(.45,.57),(.78,.84),(.48,.89),(.5,.35)],
  'F16':[(.09,.12),(.44,.55),(.56,.86),(.87,.24)]}
if __name__=='__main__':
    bpy.ops.wm.open_mainfile(filepath=str(P('Village/Scenes/Voirie.blend').resolve()),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    s.frame_set(1)
    actif(s)
    dg=bpy.context.evaluated_depsgraph_get()
    import photographies
    bilan=[]
    for q in photographies.cadres():
        if q['id'] not in points:continue
        o=Vector(q['eye'])
        v=(Vector(q['look'])-o).normalized()
        x=v.cross(Vector((0,0,1))).normalized()
        y=x.cross(v).normalized()
        for u,t in points[q['id']]:
            d=(v+(x*(2*u-1)+y*((1-2*t)*9/16))*(18/q['mm'])).normalized()
            debut=o.copy()
            faces=[]
            for _ in range(4):
                ok,p,n,f,obj,m=s.ray_cast(dg,debut,d,distance=60)
                if not ok:break
                faces.append(dict(objet=obj.name,face=f,xyz=[round(a,4) for a in p],distance=round((p-o).length,4)))
                debut=p+d*.003
            bilan.append(dict(photo=q['id'],plan=q['plan'],image=q['image'],uv=[u,t],faces=faces))
    ecrire('Controle/constats.json',bilan)
    print('FIN',len(bilan),flush=True)

