"""Tour Gabriel • raccord de l’escalier à l’abri, fruit continu contre les mâchicoulis."""
from taille import *
from degager import pts,array
C=(-114.037,-49.005)
def angle(x,y):
    return np.degrees(np.arctan2(y-C[1],x-C[0]))%360
def degagement(o,j):
    x,y,z=pts(o).T
    m=array(o.data.polygons,'material_index')
    r=np.hypot(x-C[0],y-C[1])
    phi=angle(x,y)
    if j==1008:
        # Conserver les mâchicoulis, le rang de départ du talus, et toute l’échauguette.
        v=pts(o,False)
        me=o.data
        hauteurs=v[array(me.loops,'vertex_index'),2]
        debut=array(me.polygons,'loop_start')
        sommet=np.maximum.reduceat(hauteurs,debut)
        base=np.minimum.reduceat(hauteurs,debut)
        return (((m==4)&(base>17.88)&(sommet<19.56)&(sommet>19.34))|((m==3)&(z>19.41)&(z<19.55)))&(r>8.38)&(phi>106)&(phi<300)
    # Araser les deux retours verticaux à l’intérieur du blocage, sans agir sur le
    # toit, les ouvertures ou la Tour Boucle qui partagent le même objet source.
    assert j==336
    dessus=(m==7)&(z>19.31)&(z<19.44)&(r>5.28)&(r<10.37)&(x<-104.16)
    return dessus|(r>6.78)&(r<10.46)&(phi>95)&(phi<289)&(z>19.30)&(z<19.44)&np.isin(m,[4,7])
def araser(o):
    import bpy
    titre='V57 • Assise de la tour Gabriel'
    x,y,z=pts(o,False).T
    r=np.hypot(x-C[0],y-C[1])
    phi=angle(x,y)
    k=(r>6.79)&(r<10.27)&(phi>95.7)&(phi<289)&(z>19.30)&(z<19.44)
    assert k.sum()>75
    a=o.data.attributes.new(titre,'BOOLEAN','POINT')
    a.data.foreach_set('value',np.ascontiguousarray(k,dtype=bool))
    o.data.update()
    g=bpy.data.node_groups.new(titre,'GeometryNodeTree')
    for nom,sens in [('Origine','INPUT'),('Assise','OUTPUT')]:
        g.interface.new_socket(name=nom,in_out=sens,socket_type='NodeSocketGeometry')
    sel=g.nodes.new('GeometryNodeInputNamedAttribute');sel.data_type='BOOLEAN';sel.location=(-391,-110)
    sel.inputs['Name'].default_value=titre
    entree=g.nodes.new('NodeGroupInput');entree.location=(-390,102)
    fin=g.nodes.new('NodeGroupOutput');fin.location=(201,99)
    deplace=g.nodes.new('GeometryNodeSetPosition');deplace.location=(-78,106)
    deplace.inputs['Offset'].default_value=np.linalg.inv(np.asarray(o.matrix_world)[:3,:3])@np.array([0.,0.,-.998])
    l=g.links.new
    l(entree.outputs[0],deplace.inputs[0]);l(sel.outputs[0],deplace.inputs['Selection']);l(deplace.outputs[0],fin.inputs[0])
    o.modifiers.new(titre,'NODES').node_group=g
    o.modifiers.move(len(o.modifiers)-1,1)

def anneau(lots):
    lit=Lot();couvert=Lot();tour=Lot();sol=Lot();joint=Lot()
    def point(r,a):
        return C[0]+r*cos(a),C[1]+r*sin(a)
    def tuile(l,a,b,r,R,h,H,m,ch=0.,e=0.):
        l.panneau([point(r,a),point(R,a),point(R,b),point(r,b)],h,H,m,ch,e)
    def fruit(x,y):
        return 19.59-.840*(math.hypot(x-C[0],y-C[1])-8.301)
    # Chantepleure et calotte au-dessus du cordon de mâchicoulis conservé.
    A,B=np.radians([107.,299.])
    for a,b in zip(np.linspace(A,B,75)[:-1],np.linspace(A,B,75)[1:]):
        tuile(lit,a,b,8.24,10.257,17.86,decal(fruit,-.046),'mortier')
    for j in range(9):
        u,v=np.linspace(8.242,10.298,10)[j:j+2]
        for x,y in coupe(A*9,B*9,.452):
            tuile(couvert,x/9+.00061,y/9-.00061,u+.006,v-.005,decal(fruit,-.086),decal(fruit,R.uniform(-.005,.006)),ton(),.006,.012)
    # Le passage et les créneaux interrompent le rang de couronnement.
    for i,j in [(96.48,107.),(299.,301.18)]:
        a,b=np.radians([i,j])
        for u,v in coupe(a*8,b*8,.5):
            tuile(lit,u/8,v/8,8.21,9.446,18.335,19.45,'mortier')
            tuile(couvert,u/8+.0005,v/8-.0005,8.24,9.479,19.435,19.544,ton(),.009,.009)
    # Un seul mur de garde, lié au talus, avec six petites embrasures côté baie.
    A,B=np.radians([96.,296.45])
    baies=[112.,141.,175.,206.,237.,269.]
    coupes=[A]+[math.radians(d+j)for d in baies for j in (-1.85,1.85)]+[B]
    for i,(a,b) in enumerate(zip(coupes,coupes[1:])):
        Z=19.194 if i%2 else 19.65
        n=3 if i%2 else 5
        # L’embase repose directement sur la couronne.
        for j in range(n):
            f,g=np.linspace(18.51,Z-.14,n+1)[j:j+2]
            for u,v in coupe(a*8,b*8,.41):
                tuile(lit,u/8,v/8,7.568,8.279,f,g,'mortier')
                tuile(tour,u/8+.0007,v/8-.0007,7.538+R.uniform(-.005,.005),8.31,f+.006,g-.006,ton(),.005,.009)
        for u,v in coupe(a*8,b*8,.498):
            tuile(joint,u/8,v/8,7.55,8.397,Z-.161,Z-.023,'mortier')
            tuile(tour,u/8+.0005,v/8-.0005,7.49,8.43,Z-.142,Z+R.uniform(-.004,.008),rive(),.009,.016)
    # Refaire le dallage en éventail. Son disque intérieur est centré sur l'axe
    # du moulin excentré par rapport à la tour. Il bute contre le parement.
    for j in range(13):
        a,b=np.linspace(3.05,7.57,14)[j:j+2]
        for u,v in coupe(0,2*pi*a,.523):
            x=u/a;y=v/a
            def N(a,t):
                return a+(.91*cos(t)+.443*sin(t))*max(0,1-(a-3.05)/3.95)
            def point2(a,t):
                return point(N(a,t),t)
            p=[point2(a+.004,x+.004/a),point2(b-.005,x+.004/b),point2(b-.005,y-.004/b),point2(a+.004,y-.004/a)]
            if max(s[0] for s in p)>-107.9 and max(s[1]for s in p)>-47:continue
            if max(s[0]for s in p)>-109.95 and min(s[1]for s in p)<-52:continue
            sol.panneau(p,18.473,18.572+R.uniform(-.002,.004),ton(),.006,.008)
    for n,m in [('Assise continue',lit),('Fruit en appareil rayonnant',couvert),('Crénelage et tablette',tour),('Lits de couronnement',joint),('Dalles du moulin',sol)]:
        lots.ajouter('Gabriel • '+n,m)
def abri(lots):
    # Repère horizontal et ordre direct. Le perron est à l’est du moulin.
    def P(q):
        x,y,z=q.T
        return np.c_[-109.5+.816*x-.578*y,-45.4+.578*x+.816*y,z]
    murs=Lot();porte=Lot();toit=Lot()
    # Solin, rampant descendant à l’arrière et deux piédroits.
    def hauteur(x,y):
        return 20.632-.412*max(0,y-.144)
    a,b=-1.04,1.026
    c,d=-1.528,1.762
    for u,v in [(a,-.57),(.566,b)]:
        murs.bloc(u,v,c,d,18.439,lambda x,y:hauteur(x,y)-.124,'mortier')
    murs.bloc(-.57,.566,c+.329,d,18.506,lambda x,y:hauteur(x,y)-.124,'mortier')
    for u,v in [(a,-.577),(.571,b)]:
        for j in range(7):
            z,Z=18.55+.252*j,18.55+.252*(j+1)
            murs.bloc(u,v,c-.041,c+.314,z+.005,Z-.005,rive(),.006,.009)
    murs.bloc(a,b,c-.049,c+.325,20.315,20.497,'ter3',.011,.006)
    for x in (a-.042,b-.026):
        for i in range(9):
            z=18.495+i*.223
            fin=min(d,(20.516-z-.04)/.412+.144)
            for u,v in coupe(c+.3,fin,.394):
                f=lambda x,y:min(hauteur(x,y)-.114,z+.214)
                murs.bloc(x,x+.069,u+.005,v-.005,z,f,ton(),.004,.01)
    for i in range(6):
        z=18.48+.221*i
        for u,v in coupe(a,b,.412):
            murs.bloc(u+.005,v-.005,d-.023,d+.026,z,min(z+.211,19.849),ton(),.004,.009)
    porte.bloc(-.609,.601,c+.211,c+.363,18.553,20.359,'ombre')
    for j in range(8):
        u=-.56+j*.14
        porte.bloc(u+.003,u+.137,c+.151,c+.217,18.59,20.314,'chene',.005)
    for z in [18.89,19.986]:
        porte.bloc(-.548,.311,c+.132,c+.16,z,z+.053,'fer',.004)
        for i in range(5):porte.tube((-.51+.19*i,c+.153,z+.026),(-.51+.19*i,c+.113,z+.026),.011,'fer')
    porte.bloc(.307,.398,c+.116,c+.151,19.27,19.496,'fer')
    porte.tube((.352,c+.132,19.41),(.352,c+.052,19.41),.031,'laiton')
    for y,Y,n in [(c-.125,.144,4),(.144,d+.121,5)]:
        toit.bloc(a-.109,b+.1,y,Y,lambda x,y:hauteur(x,y)-.174,lambda x,y:hauteur(x,y)-.036,'mortier')
        for j in range(n):
            z,Z=np.linspace(y,Y,n+1)[j:j+2]
            for u,v in coupe(a-.136,b+.129,.553):
                toit.bloc(u+.005,v-.005,z+.004,Z-.004,lambda x,y:hauteur(x,y)-.065,hauteur,rive(),.006,.008)
    for n,m in [('Abri de l’escalier',murs),('Vantail et ferrures',porte),('Couverture de l’abri',toit)]:lots.ajouter('Gabriel • '+n,m,P)

def retours(lots):
    # Deux limites appariées par station. La tablette traverse la profondeur
    # de la maçonnerie. Aux angles les deux chants se rencontrent sur le même joint.
    nord=[
        ((-116.51,-39.81),(-114.842,-41.18)),
        ((-114.27,-39.443),(-114.63,-41.14)),
        ((-112.53,-39.535),(-112.86,-41.12)),
        ((-111.062,-39.85),(-111.08,-42.28)),
        ((-109.664,-40.41),(-109.97,-41.154)),
        ((-108.43,-41.198),(-108.895,-41.782)),
        ((-106.85,-42.683),(-107.41,-43.171)),
        ((-105.605,-44.442),(-106.23,-44.815)),
        ((-104.943,-45.69),(-105.61,-45.983)),
        ((-104.562,-46.778),(-105.17,-47.168)),
        ((-103.714,-47.43),(-104.198,-47.943))]
    sud=[
        ((-111.219,-58.074),(-111.77,-56.398)),
        ((-109.097,-57.037),(-111.285,-55.615)),
        ((-108.746,-54.006),(-110.341,-52.96)),
        ((-107.463,-53.119),(-107.676,-51.219)),
        ((-105.246,-51.45),(-105.74,-50.1))]
    bras=[
        ((-105.246,-51.45),(-105.74,-50.1)),
        ((-105.118,-50.291),(-105.854,-49.852)),
        ((-105.746,-47.791),(-106.437,-47.999))]
    t=Lot();b=Lot()
    for stations in [nord,sud,bras]:
        a=np.array(stations)
        for i,(q,w) in enumerate(zip(a,a[1:])):
            def P(u,v):return [q[0]+u*(w[0]-q[0]),q[0]+v*(w[0]-q[0]),q[1]+v*(w[1]-q[1]),q[1]+u*(w[1]-q[1])]
            b.panneau(P(0,1),18.47 if stations is sud else 18.817,19.404,'mortier')
            n=max(1,round(np.linalg.norm(w-q,axis=1).mean()/.53))
            for j in range(n):
                t.panneau(P((j+.009)/n,(j+.991)/n),19.362,19.503+R.uniform(-.004,.004),rive(),.009,.012)
    lots.ajouter('Gabriel • Liaison des deux retours',b)
    lots.ajouter('Gabriel • Pierres des retours',t)
