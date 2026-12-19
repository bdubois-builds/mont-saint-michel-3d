"""Hauteur extérieure des versants. Tir vertical sur les mêmes échos, indépendant de l'épaisseur de volige."""
from mesures import *
from comble import toit
def controle(etats):
    q,i,cl,bande=nuages()
    x,z,d=proj(q).T
    h=np.stack([toit(k,x,d)for k in range(3)],1)
    pan=h.argmin(1)
    k=(cl==6)&(i==4)&(z>=76.58)&(z<=81.65)&(d>-11.49)&(x>-4.31)&(x<3.731)&(np.diff(np.sort(h,1),axis=1)[:,0]>.311)
    e={};r={};s=[]
    for et,v in zip(etats,('V55','V56')):
        m=batir(et);a,_,id,ma,infos=m
        u=[];n=[]
        for p in q[k]:
            t,_,j,b=a.ray_cast((p[0],p[1],86.3),(0,0,-1),11.286)
            u.append(np.nan if t is None else t.z-p[2])
            n.append('vide' if j is None else infos[str(id[j])][0])
        e[v]=np.array(u);r[v]=n;del m,a
    commun=np.isfinite(e['V55'])&np.isfinite(e['V56'])
    tableau('peau','x_nef,y_nord,z_ngf,bande,pan,ecart_z_V55,ecart_z_V56,contact_V55,contact_V56',
            [[*w,A,B]for w,A,B in zip(np.round(np.c_[q[k],bande[k],pan[k],e['V55'],e['V56']],5),r['V55'],r['V56'])])
    out={'points':int(sum(k)),'commun':int(sum(commun))}
    for j,nom in enumerate(['Croupe','Sud','Nord','Ensemble']):
        m=(pan[k]==j)&commun if j<3 else commun
        out[nom]={}
        for ver,vec in e.items():
            out[nom][ver]=stats(vec[m])|{'biais_m':round(float(np.median(vec[m])),4),'sans_contact':int(sum(~np.isfinite(vec)&((pan[k]==j) if j<3 else True)))}
        print(nom,out[nom])
    (D/'Mesures/peau.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=='__main__':controle(sys.argv[1:]or['avant','apres'])

