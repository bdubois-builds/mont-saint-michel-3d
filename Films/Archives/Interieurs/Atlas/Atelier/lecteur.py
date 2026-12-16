"""Lecteur local. Les dessins et les planches sont incorporés une seule fois."""
from registre import *
def compiler():
    fiches=[]
    mailles={}
    profil=geom('Profil-V04')
    for k in ordre:
        n=clegeo(k)
        focal=ajout[niveau[k]] if k in niveau else n
        for z in (n,focal):
            if z in mailles:continue
            # Retenir la cote de l'étage haut dans l'église et la cote du préau dans la Merveille.
            mailles[z]={}
            for c,o,rr in geom(z)['lignes']:
                if c=='Detail':continue
                mailles[z].setdefault(c,[]).extend(rr)
        txt='Échelle ajustée sur les quatre appuis' if k.startswith('D') else 'Échelle lue sur la planche'
        if k in profils:txt+=' · ancrage au sol médian'
        else:txt+=' · '+str(bilan(k)[0])+' témoins retenus'
        points=[]
        if k in niveau:
            for o,delta in analyse(k).items():
                typ='pli' if pli(k,o) else ('appui' if o in appuis(k) else 'témoin')
                points.append([*model[o],*point(k,o),typ,o,noms[o[:2]],fmt(np.linalg.norm(delta))])
        im=photo(k)[1]
        cadre0=[-20,-17,56,16] if k in niveau else [-17,-9,17,22]
        fiches.append(dict(id=k,nom=titre(k),geo=n,focal=focal,alt=[fmt(geom(q)['axe'][1]) for q in (n,focal)],sous=leg(k),texte=info(k),source=url(k),methode=txt,
            points=points,cadre=cadre0,global0=[-48,-56,57,18] if k in niveau else cadre0,
            image='data:image/jpeg;base64,'+base64.b64encode(im).decode(),coins=cadre_image(k).tolist(),
            sondes=[[float(r["X_HT"]),float(r["Y_HT"]),bool(r["Premier impact"])] for r in lignes("Sondages.csv")] if k=="C16" else [],
            trajet=[(np.array(profil['origine'])+s*np.array(profil['direction'])).tolist() for s in (-2.5,11.1)] if k in ('C17','D137') else [],
            rep=[[*(np.r_[x,y,1]@mat(k)),lbl,name] for lbl,x,y,name in zones(k)],
            pli=(np.array([[0,1162,1],[1802,1162,1]])@mat(k)).tolist() if k in ('G392','G388') else []))
    chaine=(p/'Atelier'/'lecteur.html').read_text()
    donnees=json.dumps([fiches,mailles],ensure_ascii=False,separators=(',',':'))
    (p/'Comparer.html').write_text(chaine.replace('%%DATA%%',donnees).replace('%%RAW%%',raw).replace('%%GH%%',lien))
if __name__=='__main__':compiler()
