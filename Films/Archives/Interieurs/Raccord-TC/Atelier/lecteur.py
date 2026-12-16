from dessins import *
import base64
def jpg(n):
    return 'data:image/jpeg;base64,'+base64.b64encode((D/'Rendus'/(n+'.jpg')).read_bytes()).decode()
def paths(k):
    d=dict(PM=[],MV=[],TC=[])
    for f,q in traits(k):d[f].append('M'+'L'.join(f'{x},{-y}' for x,y in q))
    return dict(rect=cp[k]['rect'],p=[''.join(m) for m in d.values()])
def faire():
    vues=[('A',1,'Dans la dernière travée'),('B',145,'Sous l’arc du promenoir'),('B',219,'Le vestibule oriental'),('C',329,'De la porte vers l’avant-salle'),('D',449,'Sous la corbeille'),('E',549,'Au-delà de l’arc rampant'),('F',594,'Dans le berceau'),('G',674,'Le seuil occidental'),('G',731,'À hauteur du premier banc'),('H',810,'Dans la nef'),('H',970,'Le chevet, au-delà du plan')]
    notes=['La dernière pile sert de repère pour comparer les plans. Le parapet réduit la largeur disponible au sud.',
    'La caméra entre au nord de la file des piles. Le vestibule dessert aussi les volées vers les Chevaliers.',
    'La coupe suit le biais du vantail. Ce passage présente la plus petite largeur des huit coupes à un mètre du sol.',
    'Le cheminement reste au nord du fût. Les deux demi-travées sont mesurées séparément.',
    'Le passage quitte l’avant-salle sous un arc dont les appuis démarrent à des hauteurs différentes.',
    'La section suit la normale à l’axe du berceau, orienté en biais vers la chapelle.',
    'Le seuil se resserre à hauteur de tête. Après la porte, la caméra dévie légèrement pour dégager le premier banc.',
    'La caméra entre dans la nef. La première mesure inclut le mobilier, au-dessus duquel la largeur augmente.']
    serie=[dict(k=k,frame=i,titre=t,url=jpg('Traversee-'+str(i)),x=float(cam[i-1]['X']),y=float(cam[i-1]['Y'])) for k,i,t in vues]
    ax={k:dict(**{a:cp[k][a] for a in ['titre','angle','x','y']},note=notes[j],vue=next(b for b,v in enumerate(serie) if v['k']==k),s=chainage(k)) for j,k in enumerate(axes)}
    calage={k:dict(**v,choc=len(controle['deplacements'][k]['intersections'])) for k,v in cal.items()}
    doc=dict(plans={k:paths(k) for k in cp},axes=ax,arrivee=[[float(c['X']),float(c['Y'])] for c in cam[::3]],serie=serie,
        calages=calage,stations={k:lignes(k) for k in axes},origin=data['camera'][::3])
    root='https://raw.githubusercontent.com/bdubois-builds/mont-saint-michel-3d/main/Films/Archives/Interieurs/Raccord-TC'
    src=(D/'Atelier/lecteur.html').read_text().replace('@@ROOT@@',root).replace('@@ZIP@@',root+'-Atelier.zip')
    src=src.replace('@@DETAIL@@',jpg('Coupe-D-1')).replace('@@DATA@@',json.dumps(doc,ensure_ascii=False,separators=(',',':')))
    assert '@@' not in src
    (D/'Coupes.html').write_text(src)
if __name__=='__main__':faire()
