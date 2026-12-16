"""Rétablir les chemins relatifs si le master est généré sur un volume de travail."""
from pathlib import Path
import bpy,sys
entree,sortie,dossier=map(lambda p:Path(p).resolve(),sys.argv[1:4])
assert not sortie.exists()
bpy.ops.wm.open_mainfile(filepath=str(entree),load_ui=True,use_scripts=False)
assert not any(v.is_missing for v in bpy.data.user_map())
bpy.context.preferences.filepaths.save_version=0
sc=bpy.context.scene
assert sc.name.startswith('24 •')
for lib in bpy.data.libraries:
    if lib.parent:continue
    path=Path(bpy.path.abspath(lib.filepath)).resolve()
    assert path.is_file()
    lib.filepath=bpy.path.relpath(str(path),start=str(dossier))
    print(lib.filepath)
bpy.ops.wm.save_as_mainfile(filepath=str(sortie),compress=True,relative_remap=False)
print(sortie.stat().st_size,'octets')
