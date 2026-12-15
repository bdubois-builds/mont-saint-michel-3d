"""Animer les corrections d'exposition sur les deux films, en conservant les axes relus."""
import sys,json,tempfile,math
from pathlib import Path
import bpy
from extraire_plans import extraire
from adoucissement import courbes,valeur

R=Path(__file__).resolve().parents[1]
M=R/'mesures'
# Images globales des films, indépendantes des numéros de prise.
CLES={
 'VM02':[(337,0),(364,0),(424,.25),(480,.28)],
 'VM03':[(481,.57),(544,.76),(580,1.10),(593,1.10),(645,.61),(686,.55)],
 'VM04':[(697,.55),(735,.55),(748,.48),(778,0),(825,0),(877,.17)],
 'VM05':[(889,-.10),(920,-.10),(965,.5),(1005,.55),(1056,.88)],
 'SC02':[(241,.12),(335,.16),(494,.49),(552,.49)],
}
def ajustement(k,i):
    if k not in CLES:return 0.
    pts=CLES[k]
    if i<=pts[0][0]:return pts[0][1]
    for (x,y),(u,v) in zip(pts,pts[1:]):
        if i<=u:
            t=(i-x)/(u-x)
            return y+(v-y)*t*t*(3.-2.*t)
    return pts[-1][1]

def generer():
    fichier=R/'Cameras-Tournage.blend'
    if fichier.exists():raise FileExistsError(fichier)
    bpy.ops.wm.open_mainfile(filepath=str(R/'Cameras-Raccords.blend'),use_scripts=False,load_ui=False)
    source=json.loads((M/'poses-films-raccords.json').read_text())
    for s in bpy.data.scenes:
        expo=courbes(s)['view_settings.exposure',0]
        for o in s.objects:
            k=o.name[:4]
            if k not in CLES:continue
            f=courbes(o)['["Exposition du plan (IL)"]',0]
            for p in source[k]:
                i=p['image'];v=p['expo']+ajustement(k,i)
                for fc in (f,expo):valeur(fc,i).co.y=v
            f.update()
        expo.update()
        s['Étalonnage']='Éclairage de Traverse-Tournage et exposition des rues, du porche et des deux commerces.'
    t=bpy.data.texts['Lire les caméras.txt']
    t.from_string(t.as_string()+'\nVersion de tournage. Les courbes d’exposition des plans VM02 à VM05 et SC02 incluent les corrections de lumière du village. Utiliser la commande de tournage du projet complet pour les profils de lumière.\n')
    bpy.ops.wm.save_as_mainfile(filepath=str(fichier),compress=True,copy=True)
    with tempfile.TemporaryDirectory() as temp:
        extraire(fichier,Path(temp))
        for k in ['poses-films','prises','sources-films']:
            data=(Path(temp)/(k+'.json')).read_text()
            (M/(k+'-tournage.json')).write_text(data)
    apres=json.loads((M/'poses-films-tournage.json').read_text())
    for k,a in source.items():
        for p,q in zip(a,apres[k],strict=True):
            assert all(p[t]==q[t] for t in p if t!='expo')
            assert abs(p['expo']+ajustement(k,p['image'])-q['expo'])<2.e-6
    (M/'exposition.json').write_text(json.dumps(CLES,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':generer()
