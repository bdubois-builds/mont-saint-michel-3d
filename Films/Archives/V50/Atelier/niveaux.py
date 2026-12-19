"""Ajustement altimétrique dans les plages dégagées, hors nez, socles et ressauts."""
from repere import *
import json, csv
F=D/'Mesures/niveaux.json'
def base(x,y,k):
    if k=='bas':
        a=x-24
        return np.array([a*0+1,a,np.minimum(a,0)**2,y])
    if k=='nef':
        a=x-8
        return np.array([a*0+1,a,a**2,y,y**2])
    if k=='nord':
        a=x-12
        return np.array([a*0+1,a,np.maximum(a-8,0)**2,(y-14)**2])
    return np.array([x*0+1,x-20,y])
def evaluer(co,x,y,k):
    return sum(c*t for c,t in zip(co,base(x,y,k)))
def ajuster():
    p,cl,b=nuage()
    x,y,z=p.T
    plages={
    'bas':(((x>18)&(x<23.8)&(y>-3.83)&(y<2.21))|((x>23.86)&(x<33)&(y>-7.48)&(y<5.45)))&(abs(z-79.23+.037*(x-23))<.235),
    'nef':(x>1)&(x<15.12)&(y>-8.55)&(y<7.75)&(abs(z-80)<.173),
    'nord':(x>1)&(x<24.1)&(y>11.64)&(y<17.9)&(abs(z-80.05+.014*x)<.169),
    'ailes':(x>16.6)&(x<22.27)&(((y>3.46)&(y<8.3))|((y>-8.63)&(y< -4.97)))&(abs(z-80.065)<.11)}
    data={}
    for k,masque in plages.items():
        A=base(x,y,k).T
        data[k]={}
        for nom in ('21','22','ensemble'):
            source=masque&(cl==6)
            if nom!='ensemble':source&=(b==int(nom))
            ok=source.copy()
            for i in range(6):
                co=np.linalg.lstsq(A[ok],z[ok],rcond=None)[0];e=A@co-z
                ok=source&(abs(e)<max(.04,3.8*np.median(abs(e[ok]))))
            data[k][nom]=dict(coefficients=co.tolist(),points=int(source.sum()),retenus=int(ok.sum()),
                mediane_absolue_m=round(float(np.median(abs(e[source]))),4))
        print(k,co,'retenus',ok.sum(),'P50',np.median(abs(e[source])))
    F.write_text(json.dumps(data,indent=2))
if __name__=='__main__':ajuster()
else:
    CO={k:d['ensemble']['coefficients'] for k,d in json.loads(F.read_text()).items()}
    def bas(x,y):return evaluer(CO['bas'],x,y,'bas')
    def nef(x,y):return evaluer(CO['nef'],x,y,'nef')
    def nord(x,y):return evaluer(CO['nord'],x,y,'nord')
    def ailes(x,y):return evaluer(CO['ailes'],x,y,'ailes')

