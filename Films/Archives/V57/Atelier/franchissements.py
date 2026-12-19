"""Changement de côté du seuil 1 m aux mêmes échos. Un objet en surplomb peut masquer le sol."""
from altitude import *
def parcours():
    q,c,b=points()
    k,a,_,u,U=surface('avant',q)
    l,d,_,v,V=surface('apres',q)
    deb,fin=abs(a)>1.,abs(d)>1.
    passage=k&l&(deb!=fin)
    lignes=[]
    for i in np.where(passage)[0]:
        x,y,z=q[i]
        lignes.append([int(c[i]),int(b[i]),'entre' if fin[i] else 'sort',round(x,2),round(y,2),round(z,2),round(a[i],4),round(d[i],4),U[u[i]],V[v[i]]])
    tableau('franchissements.csv','classe,bande,seuil_1m,x,y,z_ign,dz_v56,dz_v57,premier_v56,premier_v57',lignes)
    suivi=json.loads((base/'memes-points.json').read_text())
    for classe in (2,6):
        sub=passage&(c==classe)
        plus=sub&fin
        moins=sub&deb
        ref=suivi[str(classe)]
        assert ref['apres']['gt_1m']-ref['avant']['gt_1m']==int(plus.sum())-int(moins.sum())
        print(classe,'entre',plus.sum(),'sort',moins.sum())
        for t in (plus,moins):
            print(Counter((U[u[i]],V[v[i]]) for i in np.where(t)[0]).most_common(8))
if __name__=='__main__':parcours()
