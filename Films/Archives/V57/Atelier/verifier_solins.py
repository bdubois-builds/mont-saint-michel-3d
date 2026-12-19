"""Vérifier chaque point où la première découpe du relevé avait retiré une toiture voisine."""
from altitude import *
from repere import local
def etude():
    cibles=[t for t in csv.DictReader(open(base/'epreuve-solins.csv'))]
    q=np.array([[float(t[s])for s in ('x','y','z_ign')]for t in cibles])
    x,y,z=q.T
    erreurs=[]
    for s in ['avant-z','cmn','apres-z']:
        Z=np.load(s+'.npz')['z']
        erreurs.append(Z[np.floor(-y*10+1750).astype(int),np.floor(x*10+1820).astype(int)]-z)
    avant,cmn,fin=erreurs
    debut=np.array([float(t['dz_v57'])for t in cibles])
    assert len(q)==78 and (debut<-5.).all() and np.allclose([float(t['dz_v56']) for t in cibles],avant,atol=.0001)
    cote=local(q)[:,0]>25
    lignes=[]
    for nom,k in [('Toiture du logis',cote),('Passage nord',~cote)]:
        lignes.append([nom,int(k.sum()),median(abs(debut[k])),median(abs(fin[k])),round(max(abs(fin[k])),3),int(sum(abs(fin[k])<1))])
    print(lignes)
    tableau('controle-solins.csv','ouvrage,n,med_abs_essai,med_abs_final,max_abs_final,sous_1m',lignes)
    tableau('solins.csv','x,y,z_ign,dz_v56,dz_essai,dz_v57,dz_cmn',np.round(np.c_[q,avant,debut,fin,cmn],4))
if __name__=='__main__':etude()
