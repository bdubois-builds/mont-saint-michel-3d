"""Dépouiller un exemplaire rempli de la feuille de terrain. Aucun champ personnel n’est exporté."""
from pathlib import Path
import argparse,csv,sys,math
import fitz
def comparer(d):
    def val(k):
        u=(d.get(k) or '').strip().replace('−','-').replace(',','.')
        if not u:return None
        try:x=float(u)
        except ValueError:raise ValueError('Valeur en mètres attendue pour '+k)
        if not math.isfinite(x):raise ValueError('Nombre non fini pour '+k)
        return x
    t=[('CN','Chevaliers vers nord',0.),('NS','Nord vers sud',.70),('SC','Sud vers Chevaliers',-.70),('CP','Chevaliers vers palier',1.86),('H','Hôtes vers palier',2.44),('AQ','Aquilon vers promenoir',6.36)]
    M={k:val(k) for k,n,v in t}
    if all(M[k] is not None for k in ['CN','NS','SC']):
        M['somme']=math.fsum(M[k] for k in ['CN','NS','SC'])
        t.append(('somme','Fermeture calculée C–N–S–C',0.))
        if val('fermeture')!=None and abs(M['somme']-val('fermeture'))>.00051:
            print('La fermeture inscrite diffère de la somme. Contrôler les trois mesures.',file=sys.stderr)
    if M['NS']!=None:
        M['SN']=-M['NS'];t.append(('SN','Nord moins sud',-.70))
    return [[k,n,v,round(M[k],5),round(M[k]-v,5)] for k,n,v in t if M[k] is not None]
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('fiche',type=Path);a=parser.parse_args()
    with fitz.open(a.fiche) as f:fields={w.field_name:w.field_value for p in f for w in p.widgets()}
    if not all(k in fields for k in ['CN','NS','SC']):raise SystemExit('Formulaire absent ou aplati.')
    try:rows=comparer(fields)
    except ValueError as e:raise SystemExit(e)
    if not rows:raise SystemExit('Aucune mesure renseignée.')
    w=csv.writer(sys.stdout);w.writerow(['Id','Écart de niveau','Maquette_m','Mesure_m','Mesure_moins_maquette_m']);w.writerows(rows)

