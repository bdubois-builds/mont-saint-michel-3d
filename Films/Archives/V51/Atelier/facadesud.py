"""Mur des infirmeries sous l'égout. Départs des creux relevés dans la maquette source."""
from infirmeries import *
def facade(mur,taille,verre):
    a,b=-41.666,-31.557
    def peau(x,z):return 19.122+biais(x)-.0048*(z-82.05)
    def fond(x,z):return peau(x,z)-.349
    def arriere(x,z):return peau(x,z)-.566
    def lit(u,v,l,h):
        if v-u<.02 or h-l<.008:return
        mur.bloc(u,v,l,h,arriere,decal(peau,-.014),'mortier')
        n=max(1,round((h-l)/.174))
        hauteurs=np.cumsum([0]+[R.uniform(.65,1.31)for i in range(n)])
        z=l+(h-l)*hauteurs/hauteurs[-1]
        for i in range(n):mur.rang(u,v,z[i],z[i+1],decal(peau,-.047),peau,R.uniform(.291,.414),ton,.0044)
    def fenetre(c,r,l,h):
        u,v=c-r,c+r
        taille.bloc(u-.207,v+.207,l-.12,l+.023,arriere,decal(peau,.069),rive(),.009,.011)
        taille.bloc(u-.207,v+.207,h-.008,h+.181,arriere,decal(peau,.025),ton(),.008,.01)
        for x,y in [(u-.21,u),(v,v+.21)]:
            taille.bloc(x,y,l,h,arriere,decal(peau,-.017),'mortier')
            for j in range(9):
                z=l+(h-l)*j/9
                taille.moellon(x,y,z,z+(h-l)/9,decal(fond,-.175),decal(peau,.008),ton(),.0038)
        verre.bloc(u-.03,v+.03,l,h,arriere,decal(fond,-.047),'fer')
        for i in range(2):
            for j in range(5):
                x=u+i*r;z=l+(h-l)*j/5
                verre.bloc(x,x+r,z,z+(h-l)/5,decal(fond,-.056),fond,'verre')
        for x in (u+.022,c,v-.022):
            verre.bloc(x-.026,x+.026,l,h,decal(fond,-.048),decal(fond,.061),'chene',.004)
        for j in range(6):
            z=l+(h-l)*j/5;t=.033 if j in (0,5,3) else .016
            verre.bloc(u,v,z-t,z+t,decal(fond,-.018),decal(fond,.037),'chene',.003)
        for dx in np.linspace(-r,r,7)[1:-1]:
            x=c+dx
            verre.tube((x,l,fond(x,l)+.158),(x,h,fond(x,h)+.158),.011,'fer',6)
        for z in [l+.19,l+.5*(h-l),h-.19]:
            verre.bloc(u-.013,v+.013,z-.014,z+.014,decal(fond,.137),decal(fond,.163),'fer')
    base=76.197
    for l,h,baies in [(77.623,79.946,[(-39.667,.446),(-37.147,.423),(-32.454,.247)]),(81.929,83.855,[(-38.635,.493),(-35.432,.459),(-32.339,.483)])]:
        lit(a,b,base,l-.119)
        x=a
        for c,r in baies:
            lit(x,c-r-.205,l-.119,h+.177)
            fenetre(c,r,l,h)
            x=c+r+.205
        lit(x,b,l-.119,h+.177)
        base=h+.177
    lit(a,b,base,84.623)
    # La souche repose sur une avancée de mur, plus large à sa base.
    c=-34.22
    for i in range(38):
        z=76.169+i*.223
        x=c-.625-.535*min(1,max(0,(80.409-z)*2.737));y=c+.641+.299*min(1,max(0,(80.409-z)*2.737))
        face=19.526+.1*min(1,max(0,(80.409-z)*2.737))
        mur.bloc(x,y,z,z+.223,18.959,face-.014,'mortier')
        mur.rang(x-.017,y+.017,z,z+.223,18.967,face,.48,rive,.0046)
    taille.bloc(c-1.191,c+.982,79.893,80.09,18.934,19.712,'rive1',.012,.008)
    # Gouttière du bord occidental et ses colliers.
    x=-41.318;d=19.421
    verre.tube((x,76.17,d),(x,85.398,d),.066,'zinc',12)
    verre.tube((x,85.39,d),(x,85.462,d-.049),.094,'zinc',12)
    for z in np.arange(76.46,85.39,1.445):
        verre.tube((x,z,d),(x,z+.04,d),.081,'fer',12)
        verre.bloc(x-.041,x+.041,z,z+.042,19.047,d,'fer')

