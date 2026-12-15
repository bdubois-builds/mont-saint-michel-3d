"""Reprendre la montée et le chevet de la Traversée dans une copie distincte."""
from pathlib import Path
import sys,json,hashlib,importlib
import numpy as np
import bpy
import cadres

REFERENCE='842d954af376effe5952b8d048f12c3d3812448cf6172eaca9cbbea62d5fc659'
ICI=Path(__file__).resolve().parent

def sha(f):
    with f.open('rb')as s:return hashlib.file_digest(s,'sha256').hexdigest()

def convertir(v):
    if isinstance(v,np.ndarray):return v.tolist()
    if isinstance(v,np.generic):return v.item()
    raise ValueError(str(type(v)))

def rendre_compte(f,r):
    f.parent.mkdir(parents=True,exist_ok=True)
    f.write_text(json.dumps(r,default=convertir,ensure_ascii=False,indent=2)+'\n')

def film():
    s=bpy.context.scene
    return dict(nom=s.name,camera=s.camera.name,plage=[s.frame_start,s.frame_end,s.frame_current],moteur=s.render.engine,
        cadence=s.render.fps,sortie=[s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage],
        exposition=s.view_settings.exposure,vue=s.view_settings.view_transform,alpha=s.render.film_transparent,
        eclairage=sorted([o.name,o.data.type,o.data.energy,list(o.data.color)]for o in s.objects if o.type=='LIGHT'),
        reperes=[[m.name,m.frame,m.camera.name if m.camera else None]for m in s.timeline_markers],
        anim=len(bpy.data.actions),formes=len(bpy.data.shape_keys))

def monter(f,sortie):
    import controle,passage
    if sortie.exists():raise FileExistsError(sortie)
    assert sha(f)==REFERENCE
    bpy.ops.wm.open_mainfile(filepath=str(f),use_scripts=False,load_ui=True)
    s=bpy.context.scene
    assert s.get('msm_pinacles') and not s.get('msm_passages')
    d=sortie.parent/'mesures'
    etat=dict(source=f.name,empreinte=REFERENCE,film=film())
    rendre_compte(d/'inventaire-avant.json',controle.inventaire())
    for nom in ('culees','plots','granite','murets','sols','talus','fenetre','rampe','avantporte','hortensias'):
        etat[nom]=importlib.import_module(nom).appliquer()
        print(nom,'en place',flush=True)
    bpy.context.view_layer.update()
    cadres.installer(s)
    etat['cameras']=list(cadres.lire())
    assert film()==etat['film']
    s['msm_passages']='Du haut de la Grande Rue au Châtelet. Piles du chevet et transept sud.'
    doc=bpy.data.texts.new('Lire • passages et chevet')
    doc.write("""La Traversée conserve sa caméra animée. Pour la relecture, à l’image 398, choisir dans Passages • caméras de contrôle les caméras Relecture • 04-Jardin, 06-Chatelet, 08-Dentelle et 13-AlSepPhoenix.
Les couronnements et le parapet du jardin ont été repris. Le portillon est ouvert et la rampe latérale pour laisser passer la visite. Les réservations sur les anciens ouvrages sont réversibles.
Maçonnerie du chevet et de l’avant-porte d’après Drones-Center pour le CMN, 2022, CC BY 4.0. Détails et vieillissement interprétés. Voir le carnet photographique et les mesures de la revue.
""")
    doc.use_fake_user=True
    noms=[n for cle in ('murets','fenetre','rampe','avantporte','hortensias') for n in etat[cle]['objets']]
    noms.extend(etat['sols'][k]['nom'] for k in ('retour','grille'))
    etat['ajouts_montee']=noms
    rendre_compte(d/'operations.json',etat)
    bilan=passage.verifier(s,noms)
    rendre_compte(d/'circulation-apres.json',bilan)
    assert bilan['conforme'],bilan['grille_ajouts']
    print('Circulation conforme',flush=True)
    assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(sortie),compress=True,relative_remap=False,copy=True)
    etat.update(fichier=sortie.name,sha256=sha(sortie))
    rendre_compte(d/'operations.json',etat)
    print('Copie',etat['sha256'],flush=True)

if __name__=='__main__':monter(*(Path(x).resolve() for x in sys.argv[-2:]))
