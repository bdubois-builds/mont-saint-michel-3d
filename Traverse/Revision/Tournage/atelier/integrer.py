from pathlib import Path
import inspect
import bpy
from Production.lent import inlay
from raccord import soleil
A=Path(__file__).resolve().parent

def installer():
    for nom,contenu in [
        ('Tournage • poses.json',(A.parent/'mesures/poses-films-tournage.json').read_text().replace('}, {','},\n{')),
        ('Tournage • choisir un plan.py',(A/'tourner.py').read_text().replace('if __file__:\n    sys.path.insert(0,str(Path(__file__).resolve().parent))\nfrom raccord import soleil\nfrom Production.lent import inlay',inspect.getsource(soleil)+'\n'+inspect.getsource(inlay))),
        ('Lire • dernier tournage',"""La Traversée reste le plan-séquence actif, avec ses 1 721 images à 20 i/s.
Les deux autres films sont intégrés. Dans Scripting, ouvrir le texte « Tournage • choisir un plan.py », modifier PLAN et lancer le texte avec Alt+P. Aucun script ne s’exécute automatiquement. Une prise remplace la caméra animée et le profil de lumière en mémoire. Garder la prise dans un fichier distinct, puis rouvrir le maître pour la suivante.
VM01–07  Vol sacré, de l’orbite au chœur via l’auberge et le fournil.
SC01–06  Sous le chœur, de la baie à la crypte.
Plans à 24 images/s, rendu PNG 16 bits. Les numéros d’image de la timeline commencent à 1 pour chaque plan.
Les prises utilisent les poses validées et le même profil de lumière que les témoins de tournage. Les épreuves légères sont réalisées à la marée de référence, sans flou. Les profils de mouvement et les masques de lumière nécessitent une validation finale sur le matériel de production.""")]:
        t=bpy.data.texts.new(nom)
        assert t.name==nom
        t.from_string(contenu)
        t.use_module=False
        t.use_fake_user=True
