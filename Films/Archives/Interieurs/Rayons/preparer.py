"""Insérer les cinq caméras et le soleil choisi dans une nouvelle copie de tournage."""
from pathlib import Path
import bpy,sys,json
from reglages import fixer,soleil
import cameras,jour

def preparer(source):
    bpy.ops.wm.open_mainfile(filepath=str(source.resolve()),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    s.frame_set(398)
    fixer(s)
    soleil(s,'VM')
    jour.regler(s)
    s.cycles.texture_limit_render='OFF'
    s.world.cycles.sampling_method='MANUAL'
    s.world.cycles.sample_map_resolution=2048
    for m in list(s.timeline_markers):
        s.timeline_markers.remove(m)
    poses=json.loads(Path(__file__).with_name('parcours.json').read_text())
    cameras.construire(s,poses)
    for i in (1,144,145,240,241,360,361,480,481,600):
        s.frame_set(i)
        c=s.camera
        assert c['plan']==poses[i-1]['plan']
        print(i,c.name,c.data.lens,flush=True)
    s.frame_set(1)
    return s
if __name__=='__main__':
    cible=Path(sys.argv[2]) if len(sys.argv)>=3 else None
    if cible and (cible.exists() or cible.suffix!='.blend'):
        raise SystemExit('Indiquer une nouvelle copie .blend')
    preparer(Path(sys.argv[1]))
    if cible:bpy.ops.wm.save_as_mainfile(filepath=str(cible.resolve()),copy=True,compress=True)
