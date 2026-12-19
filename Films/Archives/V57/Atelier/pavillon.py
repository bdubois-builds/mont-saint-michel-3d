"""Le retour des Fanils. Quatre pans calés sur les orientations du LiDAR IGN.
Coordonnées de la scène en mètres. Le cinquième égout court suit l'angle coupé côté route."""
from taille import *
PLAN=[(-95.51,-68.016),(-95.389,-75.58),(-90.821,-73.102),(-90.943,-66.606),(-91.941,-65.597)]
RIVE=[(-95.82,-67.862,15.393),(-95.649,-76.281,15.393),(-90.466,-73.02,15.393),(-90.643,-66.491,15.393),(-91.861,-65.248,15.393)]
A=(-93.257,-68.463,18.342)
B=(-93.144,-71.408,18.351)
def maçonnerie(lots):
    nord,sud,est,angle,pan=PLAN
    # Les trois registres sur la mer sont identifiés dans l'élévation Drones-Center.
    fen=[(1.778,13.105,.708,1.123),(3.583,13.105,.708,1.123),(1.976,11.169,.381,.646)]
    fentes=[(1.56,9.94,.89,.303),(5.15,9.94,.819,.285),(5.471,12.853,.26,.48),(2.18,6.199,.767,.405),(5.11,6.199,.773,.405)]
    vides=[vide(*t) for t in fen]+[(x-w/2,x+w/2,z,z+h)for x,z,w,h in fentes]
    p,L=repere(nord,sud)
    mur=Lot();dep=Lot();d=Lot()
    parement(mur,L,3.55,6.13,ep=.46,h=.305,pas=.574,mat=lambda:R.choice(['bas','bas','rive1','rive2','ter8','ter6']),fond='bas')
    parement(mur,L,6.13,10.919,vides,ep=.46,h=.271,pas=.567,mat=lambda:R.choice(['rive1','rive2','ter4','ter8','ter6','ter1','ter3']))
    parement(mur,L,10.919,15.299,vides,ep=.375,h=.19,pas=.362)
    for k,t in enumerate(fen):bati(d,*t,barres=k==2,n=5 if k!=2 else 3,peint='ivoire')
    for x,z,w,h in fentes:
        a=x-w/2;b=x+w/2
        d.bloc(a,b,z,z+h,-.468,-.342,'ombre')
        d.bloc(a-.082,b+.082,z+h,z+h+.087,-.032,.048,rive(),.007,.007)
        d.bloc(a-.026,b+.026,z-.075,z,-.407,.023,rive(),.01,.005)
    for t in [6.5,10.17,11.01,12.42,14.35]:
        for x in [4.421,6.725]:
            if R.random()<.48:continue
            d.bloc(x-.035,x+.035,t-.026,t+.026,-.015,.012,'fer',.006)
    lots.ajouter('Fanils • Front mer et pied de marée',mur,p)
    lots.ajouter('Fanils • Embrasures, grilles et petits bois',d,p)
    # Mur de cour. Les marches privatives restent entièrement hors de la chaussée.
    p,L=repere(est,angle)
    fen=[(3.275,13.168,.68,1.165),(4.928,13.168,.68,1.165)]
    m=Lot();d=Lot()
    parement(m,L,8.69,15.299,[vide(*t)for t in fen]+[(.457,2.191,11.12,13.632)])
    for t in fen:bati(d,*t,n=5,peint='ivoire')
    d.bloc(.31,2.322,13.632,13.888,-.32,.041,'ter4',.007,.009)
    for x in (.337,2.191):
        for i in range(8):
            d.bloc(x,x+.12,11.12+i*.314,11.426+i*.314,-.32,.028,ton(),.006,.006)
    d.bloc(.457,2.191,11.105,13.632,-.337,-.195,'ombre')
    for x in (.46,1.331):
        for j in range(6):
            a=x+j*.143
            d.bloc(a,a+.14,11.14,12.737,-.228,-.157,'peinture',.005)
        for u in [x,x+.78]:
            d.bloc(u,u+.076,12.718,13.623,-.213,-.138,'peinture',.003)
        d.bloc(x+.076,x+.78,12.722,13.596,-.222,-.169,'verre')
        for h in [11.197,12.632,13.521]:
            d.bloc(x,x+.855,h,h+.098,-.161,-.129,'ivoire',.003)
        for h in [11.418,12.521]:
            d.bloc(x+.023,x+.446,h,h+.035,-.162,-.118,'fer',.003)
        for u in range(1,6):
            d.tube((x+u*.138,12.724,-.113),(x+u*.138,13.527,-.113),.012,'fer')
    for i in range(3):
        d.bloc(.242,2.441,10.31,11.122-i*.151,-.326 if i==0 else .406+(i-1)*.287,.406+i*.287,rive(),.009,.006)
    lots.ajouter('Fanils • Porte sur cour et seuil',d,p)
    lots.ajouter('Fanils • Retours du petit logis',m,p)
    for i in (1,3,4):
        a,b=PLAN[i],PLAN[(i+1)%5]
        p,L=repere(a,b);m=Lot()
        parement(m,L,10.08 if i!=4 else 8.95,15.299,h=.235,pas=.449)
        lots.ajouter('Fanils • Retours du petit logis',m,p)
    for i,a in enumerate(PLAN):
        b=PLAN[(i+1)%5];p,L=repere(a,b);d=Lot()
        d.bloc(-.028,L+.028,15.201,15.353,-.178,.071,'mortier')
        for x,u in coupe(0,L,.51):
            d.bloc(x+.004,u-.004,15.103,15.238,-.064,.091,rive(),.007,.01)
        d.bloc(-.032,L+.032,15.242,15.315,-.091,.129,'chene',.008)
        lots.ajouter('Fanils • Corniche et gouttes de rive',d,p)
    # Deux tableaux de la terrasse intermédiaire, adossés au logis côté mer.
    p,L=repere(sud,(-93.423,-77.454));m=Lot()
    parement(m,L,10.57,14.66,[(1.17,1.52,11.47,12.13)],h=.213)
    m.bloc(1.17,1.52,11.47,12.13,-.262,-.13,'ombre')
    m.bloc(1.09,1.62,12.13,12.28,-.212,.057,'ter4',.008)
    for u,v in coupe(0,L,.582):m.bloc(u+.004,v-.004,14.567,14.721,-.361,.071,rive(),.012,.019)
    lots.ajouter('Fanils • Logette et jour sur le glacis',m,p)
    # Dallage contre le pignon, visible entre les deux toits
    dep.panneau([sud,(-93.42,-77.46),(-89.743,-73.849),est],14.326,14.599,'rive2')
    lots.ajouter('Fanils • Logette et jour sur le glacis',dep)

def toit(lots):
    # Des pureaux légèrement décalés. L’écartement à l’arêtier est inférieur à la largeur du couvre-joint.
    base=Lot();couverture=Lot();plomb=Lot()
    for i,a in enumerate(RIVE):
        b=RIVE[(i+1)%5];c,d=[(A,B),(B,B),(B,A),(A,A),(A,A)][i]
        a,b,c,d=[np.array(t)for t in(a,b,c,d)]
        def pt(t,u):return ((1-t)*a+t*c)*(1-u)+((1-t)*b+t*d)*u
        def pierre(l,q,h,H,m):
            bas=[p+[0.,0.,h]for p in q];haut=[p+[0.,0.,H]for p in q]
            l.anneaux([bas,haut],m)
        q=[a,b,d] if np.array_equal(c,d)else[a,b,d,c]
        pierre(base,q,-.178,-.008,'chene')
        pierre(base,q,-.013,.006,'schiste5')
        N=26
        for j in range(N):
            z=j/N;Z=(j+.991)/N
            L=np.linalg.norm(pt(z,0)-pt(z,1));n=max(1,round(L/.227));e=.005/L
            bords=[0]+[(k+(.4 if j%2 else -.122)+R.uniform(-.104,.104))/n for k in range(1,n)]+[1]
            for x,u in zip(bords,bords[1:]):
                x+=e;u-=e
                if u-x<.002:continue
                q=[pt(z,x),pt(z,u),pt(Z,u),pt(Z,x)]
                a1=R.uniform(.019,.028)
                m=R.choices(['schiste1','schiste2','schiste3','schiste4','schiste5','patine'],[15,14,17,16,8,1])[0]
                couverture.anneaux([[p+[0,0,.002]for p in q],[p+[0,0,val]for p,val in zip(q,(a1,a1,.013,.013))]],m)
        plomb.tube(a+[0,0,.015],c+[0,0,.015],.049,'solin',9)
        if i in (0,2,4):
            plomb.tube(a+[0,0,-.119],b+[0,0,-.119],.053,'zinc',11)
            for k in range(8):
                p=a+(b-a)*(k+.5)/8
                plomb.tube(p+[0,0,-.119],p+(b-a)*.006+[0,0,-.119],.061,'fer')
    for x,y in coupe(0,1,.113,.045):
        a=np.array(A);b=np.array(B)
        plomb.tube(a+(b-a)*x,a+(b-a)*y,.068,'solin',12)
        plomb.tube(a+(b-a)*x,a+(b-a)*(x+.011),.078,'zinc',12)
    # Petite souche enduite et son solin.
    c=Lot()
    for z,Z,w,m in [(15.18,15.94,.247,'solin'),(15.88,17.154,.195,'mortier'),(17.154,17.225,.251,'rive3'),(17.222,17.307,.204,'ter7')]:
        x,y=-94.225,-74.29;c.bloc(x-w,x+w,y-w,y+w,z,Z,m,.015,.013)
    c.tube((x,y,17.3),(x,y,17.383),.116,'solin',10)
    c.tube((x,y,17.382),(x,y,17.392),.083,'ombre',10)
    p,L=repere(RIVE[0][:2],RIVE[1][:2])
    # Tabatière sur le pan maritime
    x=-94.337;y=-70.85
    def nu(u,v):return 15.43+(u+95.758+.02*(v+70.85))*1.121
    for r,alt,s in [(.267,.074,'solin'),(.205,.108,'verre')]:
        c.bloc(x-r,x+r,y-r,y+r,nu,decal(nu,alt),s,.009)
    for g,lot in [('Volige et sous-face',base),('Ardoises des quatre versants',couverture),('Arêtiers, faîtage et égouts',plomb),('Souche et tabatière',c)]:lots.ajouter('Fanils • '+g,lot)

