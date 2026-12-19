"""Arrêter le nettoyage à la jonction des trois bâtiments, sous les baies.
Les pans voisins dans la source sont conservés à leur position d'origine."""
from degager import MASQUE,pts,local,np

def proteger(s,historique):
    niveaux={}
    for j in (4,5,6,7):
        o=s.objects[historique[j][0]]
        x,y,z=local(pts(o)).T
        champ=o.data.attributes[MASQUE].data
        avant=np.empty(len(champ),bool)
        champ.foreach_get("value",avant)
        # Le rampant au sud-est remonte de 75 à 82 m vers la chapelle d’axe.
        toit=(x>27.52)&(y<.83)&(z<83.32)&((y<-2.06)|(x>31.63))
        # Retour du passage nord et son couronnement à l’est du petit rond-point.
        nord=(x>5.9)&(x<11.1)&(y>14.45)&(z<81.72)&(y<18.2)
        apres=avant&~(toit|nord)
        if (avant!=apres).any():
            champ.foreach_set("value",np.ascontiguousarray(apres))
            o.data.update()
        niveaux[o.name]=dict(toit=int(sum(avant&toit)),nord=int(sum(avant&nord)),masque=int(apres.sum()))
    return niveaux
