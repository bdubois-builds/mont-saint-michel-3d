"""Lancer dans l’éditeur de texte de Blender. Les grilles et les scripts d’origine doivent rester à côté du fichier .blend."""
import bpy,sys
from pathlib import Path
scripts=Path(bpy.data.filepath).resolve().parent/"scripts"
if not (scripts/"visite.py").is_file():raise RuntimeError('Replacez le dossier scripts à côté de Traverse.blend.')
sys.path.insert(0,str(scripts));sys.dont_write_bytecode=True
import visite
visite.lancer()
