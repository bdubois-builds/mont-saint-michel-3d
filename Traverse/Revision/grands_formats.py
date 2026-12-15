"""Vues complémentaires de lecture, avec un cadrage depuis la baie à marée haute."""
from pathlib import Path
import sys
import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
import rendre


def calculer(blend,dossier):
    bpy.ops.wm.open_mainfile(filepath=str(blend),use_scripts=False,load_ui=False)
    # Trois-quarts sud-est. L'axe relie la flèche à la descente du village.
    rendre.TOUR['Baie']=((211.,-550.,30.),(0.,-12.,71.),54.)
    rendre.VUES['Baie']=(16,10)
    formats={'Baie':(1280,10),'Portail':(800,8),'Toits':(860,8)}
    rendre.rendre(dossier,448,4,list(formats),formats)


if __name__=='__main__':
    calculer(*(Path(x).resolve() for x in sys.argv[sys.argv.index('--')+1:]))
