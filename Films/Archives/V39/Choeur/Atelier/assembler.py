"""Créer un master dérivé, sans modifier les mouvements ou les lumières du film."""
from pathlib import Path
import sys,hashlib,json
import bpy
import numpy as np
from accord import appliquer,CLE,LIBRE,SOLEIL,cible
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def charger(f):
    bpy.ops.wm.open_mainfile(filepath=str(f),load_ui=False,use_scripts=False)
    bpy.context.preferences.filepaths.save_version=0
    return bpy.context.scene
def verifier(s):
    absent=[i.name for i in bpy.data.images if i.source=='FILE' and not i.packed_file and not Path(bpy.path.abspath(i.filepath,library=i.library)).is_file()]
    assert not absent and not any(x.is_missing for x in bpy.data.libraries)
    ret=dict(images=len(bpy.data.images),objets=len(s.objects),absentes=absent,duree=[s.frame_start,s.frame_end],monde=s.world.name,animation=[],maillages={},bibliotheques=[l.filepath for l in bpy.data.libraries])
    instant=s.frame_current
    for cadre in [1,131,398,710,1152,1458,1800,2031,2304]:
        s.frame_set(cadre)
        ret['animation'].append([cadre,s.camera.name,[round(x,5)for r in s.camera.matrix_world for x in r],round(s.camera.data.lens,5),s.view_settings.exposure])
    s.frame_set(instant)
    for o in s.objects:
        if o.type!='MESH' or not(o.name in ('Escalier de dentelle','Chevet • pinacles et corbeaux des chapelles','Abbatiale','Châtelet et logis','Merveille','Tribunes et bâtiments monastiques') or o.name.startswith(("Chevet • ","Les Fanils • ",'Porte des Fanils • ','Fanils • fenêtres du logis','Logis des Fanils • drapeau','Logis des Fanils • arcad','Arcs-boutants • ','Pinacle • ','Logis V35 • ','Élévation ','Travée '))):continue
        v=np.empty((len(o.data.vertices),3),'f')
        o.data.vertices.foreach_get('co',v.ravel())
        ret['maillages'][o.name]=hashlib.sha256(v.tobytes()).hexdigest()
    return ret
src=Path(sys.argv[1]).resolve();dest=Path(sys.argv[2]).resolve()
assert not dest.exists()
assert sha(src)=='e8a4a83370743e9ab5f9da0fe7a483f19916a4baf91a4f45ec4c8f2efb4a091d'
s=charger(src)
inv=verifier(s)
k=s.frame_current
s.frame_set(398)
def intacts(s):
    return {o.name:[t.name for t in o.material_slots if not t.name.startswith(('V39','Baie • Chevet')) and not t.name.endswith(' • revers')] for o in s.objects if cible(o)}
def eclairage(s):
    return {o.name:[o.hide_render,round(o.data.energy,5),list(o.data.color)] for o in s.objects if o.type=='LIGHT' and o.data.type=='SUN'}
def tester(s,q):
    soleil=s.objects[SOLEIL]
    initial=soleil.hide_render
    assert initial
    valeurs=[]
    for etat in (True,False,True):
        soleil.hide_render=etat
        bpy.context.view_layer.update()
        for mat in q['materiaux'].values():
            nt=bpy.data.materials[mat].node_tree
            assert nt.animation_data.drivers[0].is_valid
            v=nt.nodes[LIBRE].inputs[1].default_value
            assert abs(v-(1-int(etat)))<.001,(mat,v,etat)
        valeurs.append(v)
    return valeurs
lumiere=eclairage(s)
autres=intacts(s)
reprises=appliquer(s)
print('Reprises',len(reprises['materiaux']),reprises['terrasse'])
assert reprises==appliquer(s)
print('Test état soleil',tester(s,reprises))
s.frame_set(k)
assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,relative_remap=False)
print('Ecrit',dest,dest.stat().st_size)
s=charger(dest)
assert json.loads(s[CLE])==reprises
s.frame_set(398)
test=tester(s,reprises)
assert lumiere==eclairage(s) and autres==intacts(s)
for n,slots in reprises['emplacements'].items():
    for i in slots:
        slot=s.objects[n].material_slots[i]
        assert slot.link=='OBJECT' and slot.name in reprises['materiaux'].values()
for nom,nombre in reprises['lots'].items():
    o=s.objects[nom]
    assert o.visible_get() and not o.hide_render and not o.data.validate()
    assert nombre==[len(o.data.vertices),len(o.data.polygons)]
    assert o.data.attributes['Oxydation'] and o.data.uv_layers.active and o.material_slots[0].material
    assert all(p.area>0 for p in o.data.polygons)
    if 'Bacs' in nom:assert min(p.normal.z for p in o.data.polygons)>.99
s.frame_set(k)
apres=verifier(s)
inv['objets']+=len(reprises['lots'])
assert apres==inv,[x for x in inv if inv[x]!=apres[x]]
rapport=dict(origine=sha(src),master=sha(dest),reprises=reprises,verifications=apres,soleils=lumiere,
             controle_soleil_masque_actif_masque=test,autres_materiaux=autres)
(Path(__file__).resolve().parents[1]/'Mesures/master.json').write_text(json.dumps(rapport,ensure_ascii=False,indent=1)+'\n')
print('Contrôles conformes',rapport['master'])
