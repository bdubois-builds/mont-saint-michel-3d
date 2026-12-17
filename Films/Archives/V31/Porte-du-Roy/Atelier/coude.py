from haut import *
def cles():
    # La même coque 039 porte deux traitements de bois. R070, R109 et R136.
    cre=drapeau(35,4.08,11.32,.973,.78,.729,'Deux clés R070',.589)
    a=cre(1,'Écu à la pointe arrondie')
    a.pr([(-.231,.168),(.231,.168),(.231,-.126),(.164,-.208),(.054,-.266),(0,-.283),(-.113,-.249),(-.231,-.132)],-.035,.035,'Marine')
    for i in (-1,1):
        a.pr([(i*x,z)for x,z in [(.16,.163),(.292,.234),(.399,.158),(.377,.085),(.292,.062),(.376,-.078),(.337,-.163),(.209,-.13)]],-.021,.021,'Laiton clair')
        a.disc(i*.277,.106,-.026,.026,.056,'Noyer',24,.045)
    a.disc(0,.214,-.023,.023,.097,'Laiton clair',30,.09)
    a.fin()
    for i in [-1,1]:
        a=cre(i,'Crosse et clés • '+str(i))
        anneau(a,-.164,.258,.055,.04,'Laiton clair',.013,j=-pi/2,t=pi*1.15)
        a.trait(-.21,.26,-.169,.138,.036,.057,.024,'Laiton clair')
        for j in range(3):a.rect(-.104+j*.018,.104-j*.018,.023,.042,.18+j*.05,.193+j*.05,'Noyer')
        a.rect(-.008,.008,.012,.036,.29,.37,'Laiton clair');a.rect(-.03,.03,.016,.036,.329,.344,'Laiton clair')
        clefs(a,0,-.022,.037,.924);a.fin()
    bandeau(35,.10,4.72,10.16,.352,.251,'Tavelé',[],'Avoine','Linteau du pan rouge')
    bandeau(35,4.72,9.318,10.181,.492,.207,'Émeraude',[('BAR',8.438,.737,.144),('PIZZAS',6.627,1.242,.145)],'Ivoire','Comptoir du pan gris')
    a=f(35,'Vantaux repliables en bois rouge')
    for i in range(4):
        x=.27+i*.986;h=x+.978
        a.rect(x,h,.02,.164,7.739,8.774,'Tavelé')
        a.cadre(x,h,.041,.191,7.791,10.179,.072,'Rouille')
        a.cadre(x+.104,h-.104,.166,.184,7.99,8.681,.021,'Rouille')
        for j in range(2):
            a.rect(x+.084,h-.084,.108,.161,9.203+.455*j,9.238+.455*j,'Rouille')
        a.rect(x+.478,x+.509,.106,.176,8.731,10.141,'Rouille')
        a.disc(x+.488,8.447,.189,.222,.071,'Or',16,.098)
        anneau(a,x+.488,8.437,.049,.224,'Laiton clair',.006,ry=.063)
        vitre(a,x+.077,h-.077,.086,8.727,10.149)
    for x in [4.19,4.677,6.052,7.585,9.134]:
        a.rect(x-.054,x+.052,.01,.202,7.732,10.192,'Jade')
        for z in [7.91,10.06]:a.rect(x-.075,x+.076,.012,.229,z,z+.081,'Peinture')
    for x in [5.28,6.81,8.36]:
        a.cadre(x-.698,x+.699,.016,.116,7.963,8.489,.046,'Peinture')
        a.rect(x-.721,x+.716,.024,.208,8.52,8.582,'Jade')
        a.rect(x-.729,x+.722,.044,.157,9.864,9.894,'Émeraude')
        for i in range(3):a.rect(x-.365+i*.364,x-.34+i*.364,.042,.13,9.882,10.181,'Émeraude')
    a.fin()
def sirene():
    # Remplissage de l’imposte basse. Le commerce, le vitrage et le fût de la V30 restent présents.
    a=f(37,'Imposte de la crêperie et claire-voie')
    for j in range(10):
        x=.477+.666*j
        a.rect(x,x+.649,.134,.276,10.668,11.47,'Ombre')
        a.cadre(x,x+.649,.231,.387,10.684,11.49,.08,'Noyer')
        for y in [x+.188,x+.325,x+.466]:a.rect(y,y+.014,.268,.323,10.717,11.461,'Plomb')
        for y in [10.908,11.19]:a.rect(x+.03,x+.6,.269,.321,y,y+.013,'Plomb')
        vitre(a,x+.065,x+.602,.307,10.742,11.43)
    for y in (10.677,11.48):a.rect(.396,7.207,.162,.413,y,y+.079,'Noyer')
    a.ferme(.002)
    bandeau(37,.394,7.22,10.173,.493,.342,'Noyer',[('BAR   CRÊPERIE',3.805,2.06,.159)],'Avoine','Commerce sous les poutres')
    a=f(37,'Appliques et poteaux')
    for x in [.486,1.67,3.034,4.35,5.683,7.11]:
        a.rect(x-.045,x+.041,.063,.155,7.69,10.21,'Noyer')
        if x in [.486,1.67,5.683,7.11]:applique(a,x,.393,10.374,.158)
    a.ferme(.001)
    store(37,.23,7.319,10.985,.402,.664,.342,'Ficelle')
    plaque(37,6.647,11.23,.929,.658,.738,'Noyer',[('MAGASIN',.198,.494,.071),('La Sirène',.045,.522,.122),('CRÊPERIE',-.121,.472,.057),('au 1er étage',-.216,.39,.049)],'Ivoire','Commerce R160',mode=1,pt=.405)
    cre=drapeau(37,4.952,11.992,1.025,.802,.816,'Sirène R136',.354)
    a=cre(1,'Médaillon ajouré')
    for j in range(48):a.pr([(r*cos(k*tau/48),r*sin(k*tau/48))for r,k in [(.293,j),(.406,j),(.406,j+1),(.293,j+1)]],-.026,.026,'Marine')
    anneau(a,0,0,.403,0,'Fer',.015)
    a.pr([(.03,.121),(-.072,.12),(-.064,.02),(-.136,-.026),(-.183,-.026),(-.238,.033),(-.276,.118),(-.282,.009),(-.254,-.102),(-.17,-.199),(-.056,-.224),(.044,-.19),(.108,-.116),(.13,-.04),(.09,.021)],-.02,.02,'Argent')
    a.pr([(-.262,.056),(-.238,.186),(-.167,.266),(-.157,.18),(-.084,.175),(-.154,.11)],-.016,.016,'Argent')
    a.disc(-.014,.177,-.029,.029,.068,'Argent',20,.081)
    a.trait(.035,.088,.218,.183,-.019,.019,.027,'Argent')
    a.trait(.215,.175,.225,.303,-.023,.023,.019,'Argent')
    a.disc(.224,.257,-.021,.021,.033,'Argent',14,.041);a.fin()
    for i in [-1,1]:
        a=cre(i,'Devise de la sirène '+str(i))
        plaque_arc(a,'LA SIRÈNE',0,0,.341,.398,pi-.398,.027,'Ivoire',.077)
        plaque_arc(a,'CRÊPERIE',0,0,.346,-.5,-pi+.5,.027,'Ivoire',.064)
        a.fin()
    a=f(37,'Grilles à cartes et vues de la baie')
    for x in [2.516,6.281]:
        a.rect(x-.34,x+.34,.104,.206,8.501,9.921,'Noyer')
        for j in range(10):
            for i in range(4):
                g=x-.309+i*.157;z=8.546+j*.135;d=u(.212,.224)
                a.rect(g,g+.151,.204,d,z,z+.121,'Ivoire')
                a.rect(g+.007,g+.144,d,d+.002,z+.018,z+.115,choix(['Bleu','Ciel','Avoine','Vinyle','Galet']))
                a.rect(g+.007,g+.144,d+.002,d+.004,z+.018,z+.044,choix(['Marine','Azur','Ficelle','Galet']))
                a.pr([(g+.02,z+.041),(g+.061,z+.069),(g+.078,z+.072),(g+.085,z+.108),(g+.092,z+.062),(g+.13,z+.041)],d+.004,d+.006,choix(['Noyer','Gris','Gris chaud','Fer']))
                stats['Petites vues du Mont']+=1
            a.courbe([(x-.344,.209,z+.026),(x-.309,.235,z+.026),(x+.314,.235,z+.026),(x+.347,.201,z+.026)],.004,'Plomb')
    a.fin()
def vetement(a,x,z,d,e,m,b):
    # Marinière en volume sous verre, encolure et rayures.
    p=[(-.156,-.271),(.156,-.271),(.155,.094),(.25,-.136),(.339,-.083),(.223,.201),(.091,.252),(.056,.213),(-.053,.213),(-.106,.252),(-.23,.20),(-.339,-.083),(-.25,-.136),(-.155,.094)]
    a.pr([(x+e*y,z+e*t)for y,t in p],d,d+.026,m)
    for i in range(8):
        a.rect(x-.15*e,x+.15*e,d+.025,d+.028,z+e*(-.238+i*.055),z+e*(-.218+i*.055),b)
    a.trait(x-.111*e,z+.251*e,x,z+.202*e,d+.017,d+.033,.015,b)
    a.trait(x+.111*e,z+.251*e,x,z+.202*e,d+.017,d+.033,.015,b)
    stats['Marinières']=stats['Marinières']+1
def lutins():
    # R010, R192 et R196. Boutique au retour du coude, deuxième devanture sur la placette.
    for k,xs,z in [(16,[.005,.888,1.994,3.088],7.753),(160,[1.761,2.572,4.655,5.493,6.943,7.29],7.711)]:
        a=f(k,'Menuiserie et soubassement '+str(k));v=f(k,'Vitrines à marinières '+str(k));D=.363 if k==16 else .472
        haut=10.063
        for j,(x,y) in enumerate(zip(xs,xs[1:])):
            p=(x+y)*.5;w=y-x
            porte=(k==16 and j==1)or(k==160 and j==2)
            a.rect(x,y,-.036,D-.17,z-.29,haut+.10,'Ombre')
            if porte:
                a.rect(x,y,.016,D+.064,z-.32,z+.012,'Gris clair')
                a.rect(x,y,D-.168,D-.095,z+.004,z+.627,'Peinture')
                a.cadre(x+.081,y-.081,D-.113,D-.067,z+.095,z+.551,.046,'Jade')
                a.rect(x,y,D-.133,D-.057,z+1.997,z+2.091,'Peinture')
                a.cadre(x+.042,y-.042,D-.113,D-.047,z,z+2.309,.057,'Peinture')
                for i in [-1,1]:a.disc(x+.168,z+1.042+i*.077,D-.09,D+.014,.024,'Or')
                a.rond(a.p(x+.168,D+.009,z+.962),a.p(x+.168,D+.009,z+1.122),.013,'Or')
                vitre(v,x+.098,y-.098,D-.152,z+.61,z+2.25)
                v.rect(x+.13,y-.13,D-.17,D-.168,z+.68,z+1.95,'Reflet')
                continue
            a.rect(x,y,.001,D-.011,z-.35,z+.62,'Émeraude')
            if w>.732:
                a.cadre(x+.056,y-.056,D-.04,D+.018,z+.038,z+.558,.036,'Jade')
                if j==0 or k==16:
                    for i in [-1,1]:a.trait(x+.11,z+.302-.187*i,y-.11,z+.302+.187*i,D-.014,D+.016,.071,'Peinture')
            a.rect(x,y,D-.10,D+.066,z+.599,z+.682,'Peinture')
            v.rect(x,y,D-.169,D-.156,z+.636,haut,'Galet' if k==16 else 'Chêne')
            v.rect(x,y,D-.148,D-.079,haut-.099,haut-.082,'Opale')
            if w>.65:
                size=1 if k==16 else .882
                for i in range(max(1,int(w/.569))):
                    xc=x+w*(i+.5)/max(1,int(w/.569))
                    for n in range(2):
                        h=z+.995+n*.664;v.courbe([(xc-.14,D-.13,h+.226),(xc,D-.132,h+.33),(xc+.142,D-.13,h+.226)],.007,'Bronze')
                        m=choix(['Marine','Ivoire','Porcelaine','Bordeaux','Jade','Safran'])
                        vetement(v,xc,h,D-.109,size,m,'Marine' if m in ['Ivoire','Porcelaine','Safran'] else 'Ivoire')
            vitre(v,x+.035,y-.035,D-.031,z+.68,haut-.03)
        for x in xs:
            a.rect(x-.05,x+.05,-.02,D+.015,z-.181,haut,'Peinture')
            for h in (z+.035,z+.647,z+2.18):a.rect(x-.079,x+.079,.095,D+.039,h,h+.081,'Jade')
        a.ferme(.002);v.fin()
        bandeau(k,xs[0]-.044,xs[-1]+.03,9.973,.309,D+.038,'Émeraude',[(('LES LUTINS'if k==16 else 'TRICOTS   •   MARINE'),(xs[-1]+xs[0])/2,1.486 if k==16 else 2.665,.138)],'Laiton clair','Fronton '+str(k))
    store(16,.048,3.038,10.656,.425,.531,.204,'Jade','TRICOTS',False)
    store(160,1.794,6.99,10.598,.468,.52,.137,'Peinture','LES LUTINS',False)
    # Petite vitrine en avancée et couvre-joint du retour.
    a=f(16,'Retour de rive et rang d’ardoises')
    a.rect(-.096,.071,.015,.44,7.532,10.407,'Émeraude')
    for i in range(5):
        for j in range(8):
            x=2.041+j*.152;d=.32+(4-i)*.128;z=10.669+i*.11
            a.fac([a.p(x,d,z),a.p(x,d-.145,z+.125),a.p(x+.148,d-.145,z+.125),a.p(x+.148,d,z)],choix(schistes))
    a.fin()
    cre=plaque(16,2.957,10.882,.966,.661,.708,'Azur',[('LES LUTINS',.203,.413,.062)],'Ivoire','Médaillon R196',mode=1,pt=.461)
    for i in [-1,1]:
        a=cre(i,'Personnages de la boutique '+str(i))
        for j,color in [(-1,'Jade'),(0,'Safran'),(1,'Vermillon')]:
            x=j*.129;z=-.048+.04*(j==0)
            a.pr([(x-.065,z-.089),(x+.061,z-.082),(x+.034,z+.054),(x-.041,z+.041)],.036,.045,color)
            a.disc(x,z+.071,.036,.054,.046,'Avoine',19)
            a.pr([(x-.061,z+.081),(x+.056,z+.103),(x-.058,z+.163)],.043,.061,color)
            for t in [-1,1]:a.trait(x+t*.021,z-.086,x+t*.035,z-.149,.038,.05,.017,'Ivoire')
        a.fin()
    a=f(16,'Corbeille du seuil');panier(a,.166,.544,7.645,.143,'Ficelle');feuillee(a,.166,.541,7.71,51,.406);a.fin()
def meneaux():
    # Fenêtres au plomb en face de la boutique. La cuisine reste visible derrière.
    a=f(38,'Petits losanges et pilastres R160')
    for x in [.108,1.047,1.986,2.925]:
        a.rect(x-.047,x+.047,.073,.242,7.612,9.817,'Gris clair')
        a.rect(x-.092,x+.092,.047,.269,9.624,9.811,'Quartz')
        a.rect(x-.071,x+.071,.065,.258,7.603,8.327,'Veine')
    for j in range(3):
        x=.108+j*.939
        a.rect(x,x+.94,.12,.274,8.162,8.239,'Gris clair')
        for i in (-1,1):
            for t in np.arange(-1.15,2.9,.237):
                xx=[q for q in np.linspace(.058,.88,70)if 0<=t+i*1.512*q<=1.439]
                if len(xx)>2:
                    a.courbe([(x+e,.141,8.226+t+i*e*1.512)for e in (xx[0],xx[-1])],.0041,'Plomb',5)
    a.fin()
