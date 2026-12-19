"""Rayon du tambour. Même champ horizontal pour parements, mâchicoulis,
talus, marches, dallage et terrain, sans changer les altitudes.
L'axe et l'abri mesuré au droit du départ d'escalier restent fixes."""
import numpy as np,json
from repere import D
C=np.array([-114.037,-49.005])
def transition(a,b,x):
    return np.clip((x-a)/(b-a),0.,1.)
def champ(v):
    xy=v[:,:2]-C
    r=np.linalg.norm(xy,axis=1)
    a=np.degrees(np.arctan2(xy[:,1],xy[:,0]))%360.
    # Du raccord oriental vers le nord. Le retour sous l'abri conserve une
    # réservation de 7,29 m pour le passage et les montants. La largeur
    # de la volée se réduit progressivement sur les dernières marches.
    b=np.interp(a,[0,6,13,18,22,36,51,62,70,80,91,98,106,122,290,299,307,360],
                  [0,0,.045,.357,.934,1.036,1.066,1.125,1.081,1.009,.964,.827,.735,.726,.726,.538,0,0])
    appui=np.interp(a,[0,15,44,61,72,80,96,260,325,360],[6.91,7.298,7.298,7.298,6.215,5.63,4.92,4.92,6.,6.])
    appui-=transition(18.37,16.38,v[:,2])*transition(70.,52.,a)*.88
    # Différence du rayon entre points hauts LiDAR et enveloppe V56, lissée
    # entre les contreforts. Les arases anciennes ne sont pas concentriques.
    ouest=np.interp(a,[0,92,102,108,118,143,153,168,186,202,222,238,252,271,287,295,300,306,312,360],
                      [0,.89,1.21,1.466,1.506,1.429,1.423,1.454,1.593,1.716,1.814,1.903,1.966,2.041,2.117,2.124,1.382,.565,0,0])
    u=transition(94.,111.,a)*transition(313.,295.,a)
    est=b*transition(appui,9.474,r)
    ouest*=transition(4.435,9.12,r)
    # Atténuer sur la grève et sous les soubassements. Les chemins
    # hors du tambour et la tête de courtine gardent leurs coordonnées.
    delta=(est+(ouest-est)*u)*transition(13.35,10.92,r)*transition(2.5,6.05,v[:,2])
    return -xy*(delta/np.maximum(.01,r))[:,None]
LIES=(388,409,1023,1049,1050,1051,1052)
def tablette(o):
    # Deux dalles de l'ancien parapet se chevauchent à la tête du retour.
    # La pierre entrant dans la suivante passe un centimètre plus haut.
    v=__import__('degager').pts(o,False)
    indices=set()
    for f in o.data.polygons:
        ids=list(f.vertices);p=v[ids]
        if not (abs(p[:,2]-19.42)<.001).all():continue
        x,y,_=p.mean(0)
        if abs(x+102.21)<.62 and abs(y+50.24)<.64:
            print('Tablette',f.index,[round(x,3),round(y,3)],ids)
            if y< -50.22 and x> -102.49:indices.update(ids)
    if not indices:return 0
    for i in indices:
        o.data.vertices[i].co.z+=.012
    o.data.update()
    return len(indices)
def recalage(sc,finition=False):
    from degager import pts,array
    hist=json.load((D/'v46.json').open())
    noms=[hist[i][0] for i in [70,71,330,336,337,383,1008,1024,1027,*LIES]]
    noms.extend(o.name for o in sc.objects if o.name.startswith("V57 • Gabriel"))
    if finition:noms=[hist[i][0]for i in LIES]
    r={}
    for n in noms:
        o=sc.objects.get(n)
        if not o:continue
        assert o.data.users==1
        v=pts(o,False)
        k=np.flatnonzero(np.sum((v[:,:2]-C)**2,axis=1)<13.36**2)
        dv=champ(v[k]);u=np.linalg.norm(dv,axis=1)>1.e-6
        k,dv=k[u],dv[u]
        if not len(k):continue
        # Les anciennes assises ont déjà des clés. Déplacer simultanément
        # leurs bases et leurs variantes évite toute discontinuité.
        if o.data.library or not o.data.is_editable:o.data=o.data.copy()
        loc=dv@np.linalg.inv(np.array(o.matrix_world)[:3,:3])[:,:2].T
        donnees=[key.data for key in o.data.shape_keys.key_blocks]if o.data.shape_keys else []
        for m in donnees+[o.data.vertices]:
            a=array(m,'co',3,'f');a[k]+=loc
            m.foreach_set('co',a.ravel())
        o.data.update()
        r[n]=[len(k),round(float(np.linalg.norm(dv,axis=1).max()),3)]
        relus=pts(o,False)[k]
        assert abs(relus[:,2]-v[k,2]).max()<1.e-4
        assert abs(relus[:,:2]-v[k,:2]-dv).max()<1.e-4,n
    if finition:
        anciens=json.load((D/'Mesures/tambour.json').open())
        r={**anciens,**r}
    print('Pierres du raccord',tablette(sc.objects[hist[336][0]]))
    print('Calage du tambour',len(r),'objets',sum(l[0] for l in r.values()))
    if len(r)>10:(D/'Mesures/tambour.json').write_text(json.dumps(r,ensure_ascii=False,indent=2))
    return r
