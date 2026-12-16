"""Le rocher apparent dans la baie orientale sud. Les fractures et les lits sont en relief."""
from tailleur import *
def roche(b,mp,c,zone):
    p=b.lot('Granodiorite • affleurement au chevet','Sanctuaires')
    # Les lignes de fracture sont relevées en proportion sur les photographies du fond.
    lignes=[(.45,.48,.56,.506,.491),(.592,.744,.659,.798,.711),(1.168,1.259,1.191,1.202,1.164),
            (1.678,1.793,1.721,1.884,1.966),(2.149,2.131,2.191,2.155,2.061),(2.56,2.646,2.538,2.623,2.589)]
    from mathutils.noise import noise_vector
    def rail(k,t):
        a=min(3,int(t*4))
        d=t*4-a
        l=lignes[k]
        return l[a]*(1-d)+l[a+1]*d+.024*sin(16*t+3*k)+.012*cos(37*t+2*k)
    for k,lim in enumerate([[0,.185,.583,1],[0,.47,.812,1],[0,.07,.874,1],[0,.067,.913,1],[0,.21,.572,.844,1]]):
        for j,(t0,t1) in enumerate(zip(lim,lim[1:])):
            verts=[];faces=[];nz=11;nt=max(5,round(48*(t1-t0)))
            a0=uni(-.055,.052);d0=uni(.015,.081)
            for i in range(nz+1):
                for l in range(nt+1):
                    u=i/nz; t=t0+(t1-t0)*l/nt
                    w=(t-.5)*1.76
                    w+=.021*sin(u*3+11*t)+.026*sin(u*8+5*t)
                    w+=.003 if not l else (-.003 if l==nt else 0)
                    z=(1-u)*rail(k,t)+u*rail(k+1,t)
                    z+=.004 if not i else (-.005 if i==nz else 0)
                    h=.101*noise_vector(V((w*2.9,z*2.6,1.52)))[0]+.034*noise_vector(V((w*8.,z*8.,5.81)))[1]
                    d=d0+h+(u-.5)*.067+w*a0
                    if i in (0,nz) or l in (0,nt):d+=.026
                    verts.append(mp(c+w,z,d))
                    a=len(verts)-1
                    if l and i:faces.extend([(a-nt-2,a-1,a),(a-nt-2,a,a-nt-1)])
            # Fermer chaque éclat contre le fond, y compris dans les fissures.
            n=len(verts)
            verts.extend([(v[0]+.272,v[1],v[2]) for v in verts[:]])
            faces.extend([tuple(i+n for i in reversed(f)) for f in faces[:]])
            peri=list(range(nt))+[i*(nt+1)+nt for i in range(nz)]+[n-1-j for j in range(nt)]+[i*(nt+1) for i in range(nz,0,-1)]
            faces.extend([(a,d,d+n,a+n) for a,d in zip(peri,peri[1:]+peri[:1])])
            p.piece(verts,faces,'brut')
