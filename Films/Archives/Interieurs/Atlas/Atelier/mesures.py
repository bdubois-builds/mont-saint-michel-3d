"""Pointés manuels des scans. X vers le réfectoire, Y vers la baie dans le repère HT.
Quatre points par plan servent à l’ajustement. La fonction appuis() les énumère."""
from pathlib import Path
import numpy as np,math,csv,json
p=Path(__file__).resolve().parents[1]
model={}
def suite(prefix,xy):
    for j,pt in enumerate(xy,1):model[prefix+str(j)]=pt
suite('BN',[(x,5.82+j*.005) for j,x in enumerate([11.18,7.33,3.48,-.38,-4.23,-8.07])])
suite('BS',[(x,.15-j*.005) for j,x in enumerate([11.19,7.34,3.49,-.36,-4.21,-8.06])])
suite('AU',[(x,3.275+.006*j) for j,x in enumerate([20.72,25.75,30.71,35.66,40.66,45.46])])
suite('MN',[(x,5.85-j*.005) for j,x in enumerate([11.18,7.32,3.48,-.38,-4.23,-8.07])])
suite('MC',[(x,.15-j*.005) for j,x in enumerate([11.19,7.34,3.49,-.36,-4.21,-8.06])])
suite('MS',[(x,-5.55) for x in [3.5,-.35,-4.2]])
suite('HO',[(x,3.47) for x in [21.92,26.71,31.49,36.27,41.05,45.84]])
suite('AQ',[(-35.535,-21.265),(-30.855,-20.465),(-26.365,-19.7)])
suite('PR',[model['AQ'+str(j)] for j in range(1,4)]+[(-21.32,-18.84),(-16.37,-18.)])
suite('GP',[(31.38,-23.28),(31.825,-25.97)])
suite('CO',[(31.38,-23.28),(31.825,-25.97)])
# Intersections estimées des lignes médianes des doubles files, puis passages.
suite('GA',[(10.97,7.36),(-9.62,7.36),(-9.62,-7.42),(10.97,-5.75)])
suite('PO',[(15.45,3.49)])
suite('RE',[(50.9,8.77),(50.9,-1.89)])
suite('MU',[(14.28,10.65),(-12.87,10.65),(-12.87,-10.92),(14.28,-8.80)])
noms={'BN':'Cellier · nord','BS':'Cellier · sud','AU':'Aumônerie','MN':'Chevaliers · nord','MC':'Chevaliers · milieu','MS':'Chevaliers · sud','HO':'Salle des Hôtes','AQ':'Aquilon','PR':'Promenoir','GP':'Gros Piliers','CO':'Chœur','GA':'Préau · axes','PO':'Portails','RE':'Réfectoire · fond','MU':'Cloître · murs'}
# Les deux feuilles de Gout sont lues après un quart de tour horaire.
# L'échelle est en pixels par mètre. Sur les feuilles de 1873 le facteur est estimé.
baremes={'C15':(1194-612)/50,'C16':(1267-672)/50,'C17':(1318-712)/50,
         'G388':(173.5-36.5)/10,'G392':(169-33)/10,'D136':None,'D148':None,'D137':None}
niveau={'C15':0,'C16':1,'C17':2,'G388':0,'G392':1,'D136':0,'D148':1,'D137':2}
balises=[['BN1','BS1','BN6','BS6'],['MN1','MC1','MN6','MC6'],['GA1','GA2','GA3','GA4']]
def appuis(k):
    # Sur les feuilles doubles aucun calage ne passe par le pli.
    if k=='G388':return ['BN1','BN3','BS1','BS3']
    if k=='G392':return ['MN1','MN3','MC1','MC3']
    return balises[niveau[k]]
planches={k:{} for k in niveau}
def note(k,org,pts,z=1):
    for famille,xys in pts.items():
        for j,pt in enumerate(xys,1):
            if pt:planches[k][famille+str(j)]=np.round(np.array(org)+z*np.array(pt),1).tolist()
note('C15',(410,450),{'BN':[(149,528),(140,573),(132,616),(124,661),(115,707),(107,752)],
 'BS':[(211,538),(202,584),(194,627),(186,672),(179,717),(170,763)],
 'AU':[(206,416),(216,361),(225,304),(236,246),(246,189),(258,128)]})
note('C15',(684,1380),{'AQ':[(98,189),(99,136),(99,82)]})
note('C16',(400,350),{'MN':[(144,542),(134,589),(126,636),(118,681),(110,726),(102,772)],
 'MC':[(211,553),(202,600),(194,647),(186,693),(176,738),(166,786)],
 'MS':[(261,659),(252,705),(244,750)],
 'HO':[(204,426),(217,369),(226,311),(237,251),(247,194),(256,133)]})
note('C16',(666,548),{'GP':[(283,171),(315,171)]})
note('C16',(580,1120),{'PR':[(193,382),(194,326),(193,267),None,(197,145)]})
note('C17',(430,340),{'GA':[(140,554),(98,789),(279,829),(300,579)],
 'PO':[(196,502)],'RE':[(210,69),(326,89)],
 'MU':[(109,509),(58,820),(311,876),(331,545)]})
note('C17',(800,647),{'CO':[(182,53),(217,53)]})
note('G388',(357,364),{'BN':[(213,641),(203,692),(193,742)],
 'BS':[(286,655),(276,706),(266,756)],
 'AU':[(276,514),(287,448),(299,381),(311,314),(324,246),(336,178)]})
note('G388',(673,1425),{'AQ':[(134,205),(135,139),(137,75)]})
note('G392',(320,390),{'MN':[(191,614),(181,664),(172,714)],
 'MC':[(265,627),(255,678),(246,728)],
 'MS':[(314,741)],
 'HO':[(256,482),(268,418),(279,354),(291,288),(303,225),(316,157)]})
# Les ruptures de rangs au pli interdisent d'utiliser les appuis ambigus.

note('G392',(825,731),{'GP':[(124,76),(160,76)]})
note('G392',(583,1308),{'PR':[(171,309),(172,243),(173,178),(174,108),(174,39)]})
note('D136',(593,1210),{'BN':[(124,398),(117,433),(110,468),(103,503),(96,538),(89,573)],
 'BS':[(176,409),(169,443),(162,478),(155,514),(148,548),(141,583)],
 'AU':[(171,313),(180,267),(189,221),(198,176),(207,131),(217,85)]},1640/490)
note('D148',(525,1180),{'MN':[(126,419),(119,455),(112,490),(106,526),(99,562),(92,597)],
 'MC':[(180,429),(173,465),(166,500),(159,536),(153,572),(145,607)],
 'MS':[(221,510),(214,546),(207,582)],'GP':[(448,281),(474,281)],'HO':[(176,330),(185,284),(194,237),(203,190),(212,144),(221,98)]},1590/490)
note('D137',(1647,1405),{'CO':[(158,240),(187,240)]},1390/472)
note('D137',(525,1160),{'GA':[(202,518),(157,746),(327,780),(354,548)],
 'PO':[(263,477)],'RE':[(280,69),(385,89)],
 'MU':[(173,471),(112,777),(358,826),(391,510)]},1480/550)
# Repointage des milieux des deux lignes de colonnettes et de la mi-épaisseur des jambages en pleine définition.
note('D137',(0,0),{'GA':[(1071,2552),(952,3171),(1397,3267),(1472,2640)],'PO':[(1215,2436)]})
note('C17',(0,0),{'GA':[(572,894),(527,1130),(710,1170),(729,918)],'PO':[(625,842)]})
def calage(k,ancres=None,libre=False):
    pts=planches[k];ancres=ancres or appuis(k)
    A=np.array([pts[o] for o in ancres],float)
    B=np.array([model[o] for o in ancres],float)
    a=A.mean(0);b=B.mean(0)
    U,S,V=np.linalg.svd((A-a).T@(B-b))
    T=U@V
    assert np.linalg.det(T)<0
    ppm=baremes[k] if not libre and baremes[k] else np.sum((A-a)**2)/sum(S)
    R=T/ppm
    return np.vstack([R,b-a@R]),ppm
def analyse(k):
    M,ppm=calage(k)
    return {o:np.r_[*v,1]@M-np.array(model[o]) for o,v in planches[k].items()}
def normes(k,prefix):
    return np.array([np.linalg.norm(v) for o,v in analyse(k).items() if o.startswith(prefix)])
def fichier():
    with (p/'Controles.csv').open('w',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(['Feuille','Point','Secteur','Usage','u_px','v_px','X_HT','Y_HT','dX_archive_modele_m','dY_archive_modele_m','Ecart_m'])
        for k in planches:
            for o,delta in analyse(k).items():
                w.writerow([k,o,noms[o[:2]],'Calage' if o in appuis(k) else 'Témoin',*planches[k][o],*model[o],*delta.round(3),round(np.linalg.norm(delta),3)])
    (p/'Matrices.json').write_text(json.dumps({k:dict(vers_HT=calage(k)[0].tolist(),quart_horaire=k.startswith('G'),pixels_m=calage(k)[1],echelle_graphique=baremes[k],appuis=appuis(k)) for k in niveau},ensure_ascii=False,indent=2))
if __name__=='__main__':
    fichier()
    for k in planches:
        a=analyse(k)
        print(k,'px/m',round(calage(k)[1],2),'libre',round(calage(k,libre=True)[1],2),[(q,round(float(np.median(normes(k,q))),2)) for q in noms if len(normes(k,q))])
