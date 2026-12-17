"""Créer la collection réutilisable. Aucune donnée de la scène d'origine n'est écrasée."""
from matiere import *
import support,bordures
support.init_sol()
collection=init()
bordures.cour();bordures.parements()
print('Parcelles et parements',inventaire)
if 'bas' not in sys.argv:
    import terrasse
    terrasse.creer()
for fn,entete,rows in [('Maillages',['objet','sommets','faces'],journal),('Racines',['objet','surface','categorie','x','y','z','profondeur','nx','ny','nz'],support.appuis)]:
    with open(J/(fn+'.csv'),'w')as f:
        w=csv.writer(f);w.writerow(entete);w.writerows(rows)
ecrire('Comptages.json',dict(inventaire))
print('Total',len(journal),sum(p[1]for p in journal),sum(p[2]for p in journal),inventaire,flush=True)
# Ne garder que les ajouts avec un repère commun, sans le sol de mesure.
sc=bpy.data.scenes.new('Jardins de rue • Collection à ajouter')
sc.collection.children.link(collection)
sc.unit_settings.system='METRIC'
bpy.data.libraries.write(str(B/'Plantations.blend'),{sc},compress=True)
print('Bibliothèque', (B/'Plantations.blend').stat().st_size)
