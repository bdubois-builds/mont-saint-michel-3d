"""LiDAR HD, jardin sud. Le résidu sur les points ajustés ne mesure pas la précision absolue."""
import numpy as np, json, hashlib, sys
from pathlib import Path
from laspy import CopcReader
from laspy.copc import Bounds

def ajuster(path):
    with path.open('rb') as f:
        h=hashlib.file_digest(f,'sha256').hexdigest()
    if h!='c5b7a1dc1a8397403d415f4518fcac00af122e8348e6f19ff248a7f48622242b':raise ValueError('Autre édition de dalle')
    with CopcReader.open(path) as r:
        p=r.query(bounds=Bounds(np.array([367720,6846710,18]),np.array([367800,6846770,60])))
        x,y,z,k=np.asarray(p.x)-367760,np.asarray(p.y)-6846810,np.asarray(p.z),np.asarray(p.classification)
    u,v=(x+6.2)*.928+(y+78.5)*.372,-(x+6.2)*.372+(y+78.5)*.928
    bon=(u>-4.2)&(u<24)&(v>-1)&(v<13)&(k==2)&(abs(z-(35.58+.02*v))<.18)
    a=np.column_stack([u*0+1,u,v,u*u,v*v,u*v])
    coeff=np.linalg.lstsq(a[bon],z[bon],rcond=None)[0]
    erreur=abs(a[bon]@coeff-z[bon])
    sortie=dict(source=path.name,sha256=h,origine_L93=[367760,6846810],Z='IGN69',points_interroges=len(u),
        points_sol=int(bon.sum()),ordre=['1','u','v','u²','v²','uv'],coefficients_m=coeff.tolist(),
        residu_absolu_sur_echantillon_m=dict(mediane=float(np.median(erreur)),p90=float(np.percentile(erreur,90))),
        definition='Repère de projection u, v de la dalle. Écart avec le repère orthonormé inférieur à 1,3 cm dans le jardin.',
        controle_pente_m=float(12*coeff[2]+144*coeff[4]+120*coeff[5]),profils=[],bancs=[],arbres=[])
    for i,u0 in enumerate([-1.,6.4,13.8,20.7],1):
        t=(abs(u-u0)<1.30)&(v>-1.14)&(v<.38)&(z>35.78)
        sortie['bancs'].append(dict(numero=i,centre_fenetre_u=u0,points=int(t.sum()),
            min_mediane_max_uvz=np.round(np.percentile(np.c_[u[t],v[t],z[t]],[0,50,100],axis=0),3).tolist()))
    for i,u0,v0 in [(0,25.5,3.1),(4,19.3,-6.1),(9,18.1,.6)]:
        t=(abs(u-u0)<1.5)&(abs(v-v0)<1.5)
        sortie['arbres'].append(dict(instance=i,u=u0,v=v0,points=int(t.sum()),p99_m=round(float(np.percentile(z[t],99)),3)))
    for v0 in range(13):
        t=bon&(abs(v-v0)<.5)&(abs(u-10.)<2.)
        sortie['profils'].append(dict(v=v0,z_median=round(float(np.median(z[t])),3),
            z_ajuste=round(float(np.dot([1,10.,v0,100.,v0**2,10.*v0],coeff)),3),points=int(t.sum())))
    return sortie

if __name__=='__main__':
    out=ajuster(Path(sys.argv[1]))
    print(out['points_sol'],out['residu_absolu_sur_echantillon_m'],out['controle_pente_m'])
    (Path(__file__).resolve().parents[1]/'Mesures'/'releve.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
