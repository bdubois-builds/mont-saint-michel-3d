"""Contrôler la circulation au moyen des sources de Traverse, dans une copie temporaire."""
from pathlib import Path
import os
import runpy
import shutil
import subprocess
import sys
import tempfile

import bpy

def verifier(traverse, fichier):
    dossier = Path.cwd()
    with tempfile.TemporaryDirectory() as zone:
        copie = Path(zone) / "test"
        copie.mkdir()
        for fichier_py in (traverse / "Construction").glob("*.py"):
            shutil.copy(fichier_py, copie)
        for ressource in ("trajet.npz", "passages.cpp"):
            shutil.copy(traverse / "Construction" / ressource, copie)
        shutil.copytree(traverse / "scripts", copie / "scripts")
        shutil.copy(traverse / "scripts" / "degre_nav.py", copie)
        shutil.copy(traverse / "Revision" / "verifier_instances.py", copie)
        subprocess.run(["c++", "-O3", "-std=c++17", "-fPIC", "-shared", "passages.cpp", "-o", "passages.so"],
                       cwd=copie, check=True)
        try:
            os.chdir(copie)
            sys.path.insert(0, str(copie))
            import verifier_instances
            os.environ["ETENDRE"] = "1"
            bpy.ops.wm.open_mainfile(filepath=str(fichier), use_scripts=False, load_ui=False)
            resultats = runpy.run_path("preuve.py")
            n = verifier_instances.verifier(resultats, copie / "instances.npz")
            assert n == 0
            print("PASSAGES VALIDÉS")
        finally:
            os.chdir(dossier)

if __name__ == "__main__":
    verifier(*(Path(p).resolve() for p in sys.argv[-2:]))
