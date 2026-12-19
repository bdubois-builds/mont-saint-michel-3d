"""Petite travée occidentale et sa couverture accolée au comble existant."""
from taille import *
def loge(muraille,table,fer,bois,ardoises,toit):
    x0=-44.988;x1=-41.518
    u=-43.53;v=-42.287
    d=lambda x,z:18.514-.018*(x+43)
    # Le mur se retire au-dessus du bandeau. Les deux joues reviennent sur le mur intérieur.
    for x,X in [(x0,u),(v,x1)]:
        mur(muraille,x,X,76.188,83.978,d,.246,.421,3.446)
    mur(muraille,u,v,76.18,77.035,d,.234,.46,3.44)
    mur(muraille,u,v,83.49,83.977,d,.205,.46,3.46)
    mur(muraille,u-.04,v+.04,77.024,83.538,15.132,.212,.47,.332)
    for z,Z,e in [(76.162,76.521,19.241),(76.514,76.744,18.974),(76.72,77.12,18.716)]:
        for x,y in coupe(x0,x1,.535):pierre(table,x,y,z,Z,18.324,e,rive())
    for a,b in [(u-.149,u),(v,v+.149)]:
        for z,Z in assises(77.035,83.49,.327):
            pierre(table,a,b,z,Z,17.572,decal(d,.026),rive())
    # Garde-corps au niveau bas et double vantail à claire-voie au-dessus.
    for z,h in ((77.054,.041),(77.992,.054),(80.305,.042),(81.247,.061)):
        fer.bloc(u-.04,v+.04,z,z+h,18.186,18.263,'zinc',.005)
    for x in np.linspace(u+.052,v-.052,13):
        fer.bloc(x-.012,x+.012,77.079,78.,18.212,18.244,'zinc',.002)
        fer.bloc(x-.012,x+.012,80.331,81.289,18.212,18.244,'zinc',.002)
    for h in (77.02,80.091):
        bois.bloc(u-.044,v+.044,h,h+.218,14.991,18.213,'chene',.013)
        for j in range(7):
            a=u+j*(v-u)/7
            bois.bloc(a,a+(v-u)/7-.007,h+.218,h+.247,15.021,18.181,'planches',.003)
    for x in (u+.045,v-.051,(u+v)/2):
        bois.bloc(x-.039,x+.038,80.11,83.531,16.832,16.976,'chene',.007)
    for a,b in ((u-.627,u-.025),(v+.022,v+.63)):
        bois.bloc(a,b,80.297,83.458,18.504,18.574,'chene',.008)
        for k in range(24):
            z=80.33+k*.129
            bois.bloc(a+.024,b-.024,z,z+.111,18.536,18.621,'planches',.005)
        for x in (a,b-.042):bois.bloc(x,x+.042,80.3,83.462,18.521,18.638,'chene',.005)
        for z in (80.742,82.948):fer.bloc(a,b,z,z+.054,18.606,18.654,'fer',.004)
    # Les petits pignons sont visibles sur deux côtés du comble.
    a=x0-.052;b=x1+.008
    for z,Z in assises(83.974,86.599,.201):
        def ext(x,h):return 18.527-(h-83.968)/.84-.016*(x+43)
        mur(muraille,x0,x1,z,Z,ext,.31,.41,min(.87,ext(-42.,Z)-15.263))
    def rampant(x,z):
        return 18.601-(z-84.)/.839-.018*(x+43)
    toit.bloc(a,b,83.951,86.734,decal(rampant,-.128),decal(rampant,.001),'schiste2')
    for i in range(24):
        z=83.959+.115*i;Z=z+.116
        pas=.187;pos=a+pas*(.49 if i%2 else 1.)
        L=a
        while L<b-.011:
            U=min(b,pos);j=R.uniform(-.002,.003)
            ardoises.panneau([(L+.002,z+j+.013),(L+.017,z+j),(U-.017,z+j),(U-.002,z+j+.013),(U-.002,Z),(L+.002,Z)],decal(rampant,-.036),lambda x,h:rampant(x,h)+.018+.103*(Z-h),'schiste'+str(R.randint(1,5)),.0015)
            L=U;pos+=pas
    for x in [a,b-.084]:toit.bloc(x,x+.084,83.933,86.73,decal(rampant,-.038),decal(rampant,.07),'solin',.004)
    toit.tube((a,83.936,18.621),(b,83.936,18.563),.065,'zinc',12)
    toit.tube((a,86.705,15.388),(b,86.705,15.327),.063,'solin',12)

