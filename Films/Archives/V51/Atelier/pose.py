"""Camera de vérification. Clics manuels approximatifs sur le cliché de H. Junghans, 900 × 675 px."""
from repere import *
from scipy.optimize import least_squares
import csv, json
def marques():
    return [
    ('Arête ouest',-15.16,15.25,84.01,426,469),
    ('Angle haut',-14.86,20.26,84.01,662,420),
    ('Fin sud',-7.83,20.21,84.01,774,447),
    ('Bandeau ouest',-15.16,15.25,79.87,440,637),
    ('Angle bas',-14.86,20.26,79.87,696,621),
    ('Bandeau sud',-7.83,20.21,79.87,806,592),
    ('Nef 3 tête',-14.39,6.08,95.61,182,153),
    ('Nef 3 appui',-14.39,6.08,91.47,178,241),
    ('Nef 4 tête',-8.66,5.83,95.61,312,213),
    ('Nef 4 appui',-8.66,5.83,91.47,311,282),
    ('Collatéral 1 tête',-20.07,10.80,86.25,45,369),
    ('Collatéral 1 appui',-20.07,10.80,81.8,32,589),
    ('Collatéral 2 tête',-14.35,10.57,86.25,284,402),
    ('Collatéral 2 appui',-14.35,10.57,81.8,287,568),
    ('Orgue tête',-5.8,17.06,90.90,657,296),
    ('Orgue appui',-5.8,17.06,87.45,669,378)]
def axes(a,b,r):
    f=np.array([math.sin(a)*math.cos(b),math.cos(a)*math.cos(b),math.sin(b)])
    v=np.array([math.cos(a),-math.sin(a),0.])
    u=np.cross(v,f)
    return np.column_stack((v*math.cos(r)+u*math.sin(r),-v*math.sin(r)+u*math.cos(r),f))
def project(z,p):
    xyz=(p-z[:3])@axes(*z[3:6])
    return xyz[:,:2]/xyz[:,2,None]*[z[6],-z[6]]+[450,337.5]
data=marques()
a=np.array([r[1:]for r in data])
p=a[:,:3]*[1,-1,1]
def ajuster():
    # La caméra doit rester en amont du parapet, à hauteur d'œil dans l'emprise de la cour.
    res=least_squares(lambda z:(project(z,p)-a[:,3:]).ravel(),[-26,-22,82.22,1.,.31,0,685.],loss='soft_l1',f_scale=14,
        bounds=([-32,-23,82.12,.8,.13,-.12,440],[-22,-20,82.62,1.4,.56,.12,930]))
    assert res.success
    z=res.x;xy=project(z,p);e=np.linalg.norm(xy-a[:,3:],axis=1)
    M=(T@axes(*z[3:6]))*[1,1,-1]
    assert abs(np.linalg.det(M)-1)<1.e-7
    c=monde(z[:3])
    v=dict(source='abbaye-exterieur-divers_020.jpg',auteur='Hermann Junghans',
        format=[900,675],median_px=float(np.median(e)),max_px=float(max(e)),position=c.tolist(),
        visee=(c-17*M[:,2]).tolist(),rotation=M.tolist(),focale=float(z[6]*36/900))
    Path('Mesures/repere.json').write_text(json.dumps(v,ensure_ascii=False,indent=2))
    with open('Mesures/repere.csv','w',newline='')as f:
        w=csv.writer(f);w.writerow(['repère','x_nef','sud','altitude','u_image','v_image','u_modele','v_modele','erreur_px'])
        for k,r in enumerate(data):
            w.writerow([*r,*np.round(xy[k],1),round(e[k],2)])
    print('Écart de reprojection (px)',v['median_px'],v['max_px'])
if __name__=='__main__':ajuster()
