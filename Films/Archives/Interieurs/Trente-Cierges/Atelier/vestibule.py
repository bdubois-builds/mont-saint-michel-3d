"""Prélever le vestibule au niveau du promenoir sans modifier la scène 23."""
from scene import *
import os
nporte='MV • Passage oriental et témoin du retour'
nouveau='TC • Vantail ouvert et balisage'
def fixe(o):
    if o.parent:return fixe(o.parent)@o.matrix_parent_inverse@o.matrix_basis
    return o.matrix_basis.copy()
def original():
    return Path(os.getenv('TC_BASE',out.parent/'Cloitre'/'Mont-Saint-Michel-Cloitre.blend')).resolve()
def ouvrir():
    bpy.ops.wm.open_mainfile(filepath=str(original()),use_scripts=False,load_ui=False)
    bpy.context.preferences.filepaths.save_version=0
    return next(s for s in bpy.data.scenes if s.name.startswith('00 •'))
def extraire():
    s=ouvrir()
    c=bpy.data.collections.new('TC • 00 • Vestibule du promenoir')
    materiaux={}
    for o in s.objects:
        if not o.name.startswith(('MV • Vestibule •',nporte,'MV • Deux volées •','MV • Berceau rampant et')):continue
        q=o.copy();q.data=o.data.copy();q.parent=None;q.matrix_world=fixe(o)
        q.name='TC • Reprise • '+o.name[5:]
        for i,m in enumerate(o.data.materials):
            if m not in materiaux:materiaux[m]=m.copy()
            q.data.materials[i]=materiaux[m]
        if o.name==nporte:
            q.name=nouveau
            a=V((-20.10,-27.037,0))
            for v in q.data.vertices:
                if v.co.x>-20.40 and v.co.y<-25.5:
                    v.co=a+Matrix.Rotation(pi/2,3,'Z')@(v.co-a)
            q.data.update()
        c.objects.link(q)
        print(q.name,flush=True)
    assert len(c.objects)==5
    bpy.data.libraries.write(str(out/'Vestibule.blend'),{c},compress=True)
if __name__=='__main__':extraire()
