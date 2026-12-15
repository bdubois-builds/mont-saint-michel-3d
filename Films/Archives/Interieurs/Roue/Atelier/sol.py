from taille import *
def sol(c,m):
    t=Taille()
    def tranche(a,b,y0,y1):
        t.pose(a,b,y0,y1,-.243,-.013,'fond')
        n=max(1,round((y1-y0)/.553))
        for k in range(n):
            y=y0+k*(y1-y0)/n;v=y0+(k+1)*(y1-y0)/n
            x=a
            while x<b-.001:
                r=x+alea.uniform(.68,1.15)
                if x==a and k%2:r=x+.438
                if b-r<.31:r=b
                t.pose(x+.0035,r-.0035,y+.0035,v-.0035,-.081,alea.uniform(-.0023,.0018),'sol'+str(alea.randrange(5)))
                x=r
    tranche(-5.22,6.22,1.943,4.71)
    tranche(-5.22,6.22,11.173,13.46)
    tranche(-5.22,-1.15,4.71,11.173)
    # Retour de trémie derrière la grille du bâti.
    tranche(3.568,6.22,4.71,11.173)
    tranche(2.073,3.568,4.71,6.464)
    tranche(2.073,3.568,9.436,11.173)
    tranche(-.93,.93,1.021,1.943)
    t.fin(c,m,'Pavement • dalles à joints décalés',.0047)
    t=Taille()
    t.pose(-1.23,2.182,4.524,11.353,-1.68,-1.398,'fond')
    for y0,y1 in [(4.503,4.703),(11.177,11.377)]:
        t.pose(-1.18,2.147,y0,y1,-1.457,-.228,'joint')
        for i in range(5):
            for k in range(6):
                x=-1.16+.542*k
                t.pose(x,x+.534,y0-.02,y1+.02,-1.446+.248*i,-1.211+.248*i,bloc())
    t.pose(-1.221,-1.144,4.52,11.28,-1.49,-.162,'bloc1')
    for a,b in [(4.52,6.465),(9.435,11.28)]:t.pose(2.08,2.185,a,b,-1.49,-.162,'bloc1')
    t.pose(2.115,3.721,6.39,9.54,-1.68,-1.398,'fond')
    t.pose(3.568,3.798,6.39,9.54,-1.457,-.121,'bloc1')
    for z in (-1.396,-1.021,-.646,-.271):
        for j in range(5):
            y=6.409+.611*j
            t.pose(3.555,3.607,y,y+.604,z,min(-.02,z+.364),bloc())
    t.fin(c,m,'Trémie • joues et fond de fosse',.0043)
