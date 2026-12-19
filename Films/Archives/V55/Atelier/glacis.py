"""Le plan incliné se raccorde au versant à côté de la voie du traîneau."""
from taille import *
def gauche(z):return -44.17+.36*(z-50.)
def droite(z):return -30.216+.143*(z-50.)
def tapis(soubassement,lits,eclats):
    # Face en retrait de la pierre. Référence du plan déterminée sur le LiDAR de classe 2.
    z0=49.815;z1=59.758
    grad=decal(talus,-.027)
    contour=[(gauche(z0),z0),(droite(z0),z0),(droite(z1),z1),(gauche(z1),z1)]
    soubassement.panneau(contour,decal(talus,-.471),grad,'joint')
    def ton_local():return R.choices(['pav1','pav2','pav3','pav4','pav5'],[4,5,7,4,3])[0]
    # Appareil irrégulier, légèrement bousculé. Les petits éléments suivent le même plan.
    for z,Z in assises(z0,z1,.168):
        m=(z+Z)/2
        for a,b in coupe(gauche(m),droite(m),R.uniform(.223,.324),.125):
            def lip(x,bord):
                return (x+.235*(bord-m)+R.uniform(-.013,.013),bord+R.uniform(-.005,.005))
            x=a+.006;X=b-.006;y=z+.005;Y=Z-.005
            l=min(.031,(X-x)*.132)
            q=[lip(x+l,y),lip(X-l,y),lip(X,y+.024),lip(X,Y-.017),lip(X-l,Y),lip(x+l,Y),lip(x,Y-.019),lip(x,y+.02)]
            h=R.uniform(-.008,.019)
            lits.panneau(q,decal(talus,-.084),decal(talus,h),ton_local(),.009,.012)
    # Extrémités décalées et assises noyées dans le sol autour de la rupture de pente.
    for c in [gauche,droite]:
        sens=-1 if c==gauche else 1
        for z,Z in assises(z0,z1,.164):
            X=c(z)
            if R.random()<.22:continue
            L=R.uniform(.093,.375)
            a,b=sorted([X+sens*.002,X+sens*L])
            q=[(a,z+.004),(b,z+.004),(b+.03,Z-.01),(a+.055,Z-.003)]
            lits.panneau(q,decal(talus,-.292),decal(talus,R.uniform(-.04,.009)),ton_local(),.009,.009)
    # Pierres de rupture et plaques de lichens, davantage sur le bas de la pente.
    for _ in range(660):
        h=z0+(z1-z0)*R.random()**1.45
        p=R.uniform(gauche(h)+.01,droite(h)-.01)
        if sin(h*1.47+p*.76)+cos(h*2.896-p*.322)<-.29:continue
        r=R.uniform(.019,.096);s=r*R.uniform(.38,.737)
        q=[(p+r*R.uniform(.59,1.18)*cos(a),h+s*R.uniform(.69,1.19)*sin(a))for a in np.linspace(0,2*pi,8)[:-1]]
        eclats.panneau(q,decal(talus,-.018),decal(talus,R.uniform(.018,.034)),R.choice(['pav4','mousse','mousse','lichen','pav5']),.005)
    # Étroite arase au pied du renfort. Les pentes ne portent pas de parapet.
    for x,X in coupe(gauche(z1),droite(z1),.61):
        lits.panneau([(x+.004,z1-.026),(X-.004,z1-.026),(X-.004,z1+.089),(x+.004,z1+.089)],decal(talus,-.664),decal(talus,.013),ton_local(),.012)
def repli(x,z):
    return (x>gauche(z)-.3)&(x<droite(z)+.37)
def assise(v):
    x,y,z=v.T;d=-y
    h=cote(x,d)
    def fondu(t):
        t=np.clip(t,0.,1.)
        return t*t*(3.-2.*t)
    # Uniquement sous les moellons. N'affecte ni la voie ni les escaliers.
    p=fondu((h-49.51)/.525)*fondu((60.026-h)/.41)*fondu((x-gauche(h)+.24)/.48)*fondu((droite(h)+.247-x)/.442)
    delta=np.maximum(z-(h-.122),0)
    # Fondu du pied de pente entre les deux inclinaisons relevées, hors voie.
    lit=(x>gauche(z)+.12)&(x<droite(z)-.13)&(z>48.62)&(z<51.25)
    base=50.847-.815*(d-(29.+(53.114+.5633*(x+35)-50.86)/1.384))
    bande=np.clip(base-z-.086,0.,.353)
    roche=.459*fondu((50.461-z)/.654)*fondu((1.986-abs(x+34.72))/1.286)*fondu((1.86-abs(d-33.22))/1.03)
    reprise=np.maximum(bande,roche)*fondu((z-48.62)/.68)*fondu((51.27-z)/.57)*lit
    correction=-p*delta*((z>49.4)&(z<60.66)&(delta<.888))
    return np.where(h<50.46,reprise,correction)

