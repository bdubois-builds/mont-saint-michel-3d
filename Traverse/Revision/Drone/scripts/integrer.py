"""Rassembler les reprises dans une nouvelle copie autonome sous Blender 4.5.17."""
from pathlib import Path
import sys,json,hashlib,importlib
import bpy
ICI=Path(__file__).resolve().parent
sys.path.insert(0,str(ICI))
import cameras,lancette

ORDRE=('refectoire','revers','cloitre_ext','transept','chevet_ext','grisaille','beffroi',
       'tourelle','portail','consoles','sculptures','hotes','socle','jardins','remparts','saint_pierre',
       'lumiere','finition','rose_sud')
BASE='5ae5c18b6f011a6fa1224e008fac1c1b5e339b8eb00a84b12d55ff246b920d45'
PRECEDENT='807e3fdc789b577c2cb24651039878d61d618b2fa22000df3ca2f6ace8f7a0e8'
def sha(f):
    with f.open('rb')as h:return hashlib.file_digest(h,'sha256').hexdigest()
def ecrire(p,r):
    p.write_text(json.dumps(r,indent=2,ensure_ascii=False,default=lambda x:x.tolist())+'\n')
def plan():
    s=bpy.context.scene
    return dict(scene=s.name,camera=s.camera.name,debut=s.frame_start,fin=s.frame_end,image=s.frame_current,
                repères=[[m.name,m.frame,m.camera.name if m.camera else None]for m in s.timeline_markers],
                actions=len(bpy.data.actions),cles=len(bpy.data.shape_keys),
                rendu=[s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage],
                moteur=s.render.engine,transparence=s.render.film_transparent,
                lancette=bpy.data.objects[lancette.RELEVE].data.shape_keys.key_blocks[lancette.CLE].value)
def creer(entree,sortie):
    if sortie.exists(): raise FileExistsError(sortie)
    dossier=sortie.parent/'mesures'
    dossier.mkdir(parents=True,exist_ok=True)
    source=sha(entree)
    if source not in (BASE,PRECEDENT):raise ValueError("Utiliser la copie 150 ou la revue 360 conforme.")
    bpy.ops.wm.open_mainfile(filepath=str(entree),use_scripts=False,load_ui=True)
    s=bpy.context.scene
    if not s.get('msm_revision_360') or s.get('msm_drone'):raise ValueError('Version inattendue')
    bilan=dict(fichier=entree.name,sha256_entree=source)
    if source==PRECEDENT:bilan['lancette']=lancette.appliquer()
    bilan['plan_original']=plan()
    for nom in ORDRE:
        m=importlib.import_module(nom)
        assert Path(m.__file__).resolve().parent==ICI
        bilan[nom]=m.appliquer()
        assert bilan[nom],nom
        bpy.context.view_layer.update()
        print('REPRISE',nom,str(bilan[nom])[:200],flush=True)
        ecrire(dossier/'reprises.json',bilan)
    cameras.installer(s)
    bilan['prises']=len(cameras.cadres)
    assert plan()==bilan['plan_original']
    s['msm_drone']='Abbaye • contrôles drone | Réfectoire, cloître, croisée, chevet et parcours'
    doc=bpy.data.texts.new('Lire • contrôles drone')
    doc.write('Les caméras de la collection Abbaye • contrôles drone suivent les captures 01 à 14, les détails et les vues P du contrôle photo.\n')
    doc.write('Les rendus comparatifs utilisent le moteur Cycles et le temps 398. Les propriétés des caméras indiquent le rapport largeur/hauteur et l’exposition.\n')
    doc.write('Les maçonneries, reliefs et profils reconstitués sont interprétés. Consulter le livret et les notes de révision.\n')
    doc.use_fake_user=True
    assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(sortie),compress=True,copy=True,relative_remap=False)
    bilan['sha256_sortie']=sha(sortie)
    ecrire(dossier/'reprises.json',bilan)
    print('ENREGISTRE',sortie,bilan['sha256_sortie'],flush=True)
if __name__=='__main__':
    creer(*(Path(x).resolve()for x in sys.argv[-2:]))
