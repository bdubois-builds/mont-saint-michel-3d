"""Approche de la porte du Roy. Les grilles de la Poste et le passage sont existants."""
from ornements import *
def galerie():
    for k,x0 in [(791,2.231),(792,1.86)]:
        a=f(k,'Essentes et dents de rive '+str(k))
        # Les deux fenêtres, l'essentage existant et le clair de passage sont conservés.
        for j in range(8):
            n=31;w=4.054/n
            for i in range(n):
                x=.015+i*w;h=x+w-.003
                z=11.284+j*.117+u(-.006,.006);d=.148-j*.005+u(-.004,.004)
                a.pr([(x,z+.135),(x,z+.01),((x+h)/2,z-(.086 if not j else .002)),(h,z+.006),(h,z+.135)],.062,d,choix(bois[1:5]))
                if j%2==0:a.disc(x+w*.5,z+.068,d-.003,d+.003,.004,'Fer',6)
                stats['Essentes de la passerelle']+=1
        for y in (11.195,11.164,11.147):a.rect(.002,4.089,.009,.102,y,y+.015,'Noyer')
        a.ferme(.0011)
        a=f(k,'Petits losanges du châssis '+str(k))
        for u0 in [-.61,.04]:
            for i in (-1,1):
                for p in np.arange(-.96,2.19,.189):
                    q=[r for r in np.linspace(.02,.54,55) if 0<p+1.62*i*r<1.173]
                    if len(q)>1:a.courbe([(x0+u0+t,.071,12.516+p+i*t*1.62)for t in (q[0],q[-1])],.005,'Plomb',5)
        a.fin()
    # R011, R077. Une potence latérale à deux bras et fanal vitré à quatre panneaux.
    a=f(791,'Potence de la lanterne')
    a.rect(3.773,3.861,.089,.273,11.19,11.976,'Fer')
    a.courbe([(3.831,.137,11.798),(3.807,.547,11.798),(2.012,.547,11.798),(1.982,.547,11.769)],.022)
    a.courbe([(3.816,.163,11.246),(3.792,.546,11.246),(3.656,.546,11.26),(2.947,.546,11.798)],.017)
    volute(a,3.524,11.566,.173,.178,.546,-1)
    a.courbe([(2.12,.546,11.798),(2.12,.546,11.488)],.016);a.fin()
    a=f(791,'Fanal de la passerelle');p=a.p(2.12,.546,10.829)
    for rz,m in [([(.227,0),(.247,.028),(.247,.058)],'Fer'),([(.303,.466),(.354,.498),(.344,.523),(.082,.649),(.063,.68)],'Fer'),([(.045,.642),(.072,.693),(.04,.729)],'Plomb'),([(.228,.045),(.295,.486)],'Opale')]:
        a.tourne(p,rz,m,4)
    for j in range(4):
        u1=az(j*tau/4)
        a.rond(p+u1*.237+Z*.04,p+u1*.315+Z*.50,.018,'Fer',6)
    a.tourne(p,[(.024,-.109),(.057,-.055),(.042,.021)],'Fer',9)
    a.fin()
def reception():
    # R117. Le panneau est lu du côté du bureau de poste.
    bandeau(62,6.042,8.027,10.36,.646,.265,'Noyer',[],'Avoine','Panneau de réception')
    a=f(62,'Hôtel Les Terrasses Poulard')
    for z,txt,w,h in [(10.884,'Hôtel',.579,.136),(10.682,'Les Terrasses Poulard',1.641,.123),(10.482,'Réception',1.005,.135)]:
        a.texte(txt,6.983,z,w,h,.271,'Ivoire','Serif-Italic')
    ligne(a,[(7.79,10.484),(7.595,10.484)],.278,.012,'Avoine')
    ligne(a,[(7.704,10.542),(7.79,10.484),(7.704,10.436)],.278,.012,'Avoine')
    a.rect(6.547,7.552,.073,.122,8.977,10.292,'Ombre')
    a.cadre(6.532,7.576,.096,.17,8.956,10.323,.064,'Chêne')
    a.rect(6.976,7.075,.113,.148,9.04,10.307,'Chêne')
    for y in [9.274,9.599,9.936]:a.rect(6.526,7.539,.10,.151,y,y+.027,'Chêne')
    vitre(a,6.613,7.525,.136,9.014,10.307)
    a.fin()
    a=f(62,'Tableau et petits menus')
    for x,w in [(7.971,.45),(6.126,.42)]:
        a.rect(x-w/2,x+w/2,.012,.236,8.84,9.929,'Noyer')
        a.cadre(x-w/2,x+w/2,.193,.28,8.84,9.933,.036,'Chêne')
        a.rect(x-w*.389,x+w*.389,.23,.245,8.925,9.691,'Ivoire')
        for y in np.arange(9.005,9.609,.041):
            a.rect(x-w*u(.17,.34),x+w*u(.24,.32),.244,.247,float(y),float(y+.005),'Fer')
        a.texte('HÔTEL',x,9.79,w*.689,.046,.24,'Ivoire')
        a.rect(x-w/2,x+w/2,.084,.336,9.913,9.972,'Zinc')
    a.fin()
def poste():
    # Préserver la plaque en pierre, le messager à cheval et le guichet bleu déjà en place.
    a=f(14,'Soupiraux et serrures')
    for x in (1.216,3.623,6.043):
        a.rect(x-.766,x+.766,.033,.255,8.98,9.074,'Veine')
        a.rect(x-.801,x+.801,.048,.272,9.045,9.089,'Gris clair')
        for i in [-1,1]:
            p=x+.599*i;a.rect(p-.044,p+.044,.106,.164,9.47,9.524,'Tavelé')
            a.disc(p,9.493,.144,.178,.02,'Fer')
        for h in (9.485,10.347):
            a.rect(x-.658,x+.66,.136,.167,h,h+.02,'Tavelé')
            a.clous([x+j*.127 for j in range(-4,5)],[h+.009],.172,.009)
    for i in range(4):a.rect(8.465,8.476,.045,.066,8.496+i*.499,8.989+i*.499,'Tavelé')
    for x in [8.36,8.554]:
        a.disc(x,9.408,.058,.088,.047,'Or');anneau(a,x,9.353,.037,.109,'Or',.008,ry=.074)
    a.rect(7.801,9.138,.014,.318,8.191,8.345,'Gris chaud')
    a.ferme(.001)
    a=f(14,'Boîte murale et cartouche du guichet')
    a.rect(7.103,7.526,.103,.213,9.119,9.658,'Safran')
    a.cadre(7.105,7.527,.195,.232,9.119,9.656,.019,'Bronze')
    a.rect(7.143,7.493,.213,.22,9.445,9.496,'Noir')
    a.rect(7.119,7.497,.202,.251,9.485,9.523,'Or')
    a.rect(7.191,7.426,.209,.22,9.217,9.364,'Porcelaine')
    for j in range(5):a.rect(7.204,7.401,.219,.223,9.24+j*.023,9.244+j*.023,'Fer')
    a.texte('POSTE',7.316,9.578,.264,.049,.217,'Marine')
    a.fin()
def entree():
    # La teinte côté nord est lue sur R006. Organisation des vitrines héritée du modèle.
    bandeau(13,.407,12.375,10.825,.506,.287,'Marine',[('LA PORTE DU ROY',6.342,2.895,.175)],'Avoine','Corniche bleue')
    a=f(13,'Boiseries bleu nuit et hauts vitrages')
    for i in range(7):
        g=.543+i*1.498;h=g+1.498
        z=8.27+.013*i
        a.rect(g,h,.096,.158,z-.073,8.963,'Marine')
        a.cadre(g+.126,h-.126,.151,.176,z+.142,8.872,.039,'Vinyle')
        a.rect(g+.132,h-.119,.158,.19,8.851,8.888,'Marine')
        a.rect(g,h,.059,.233,8.92,9.014,'Marine')
        a.rect(g,h,.062,.136,10.474,10.514,'Marine')
        for x in [g+.488,g+1.004]:
            a.rect(x,x+.018,.071,.113,10.501,10.878,'Marine')
        if i%2==0:a.rect(g+.21,h-.21,.065,.071,10.677,10.742,'Opale')
    for x in [.477+i*1.498 for i in range(8)]+[12.135]:
        a.rect(x-.071,x+.071,.005,.203,8.237,10.869,'Marine')
        a.rect(x-.04,x+.04,.197,.219,8.789,10.622,'Marine')
        for h in (8.701,10.602,10.728):a.rect(x-.113,x+.113,.064,.234,h,h+.061,'Marine')
    a.cadre(11.169,12.131,.043,.172,8.488,10.852,.066,'Marine')
    a.rect(11.233,12.14,.072,.145,8.491,9.544,'Marine')
    a.cadre(11.359,12.003,.138,.175,8.707,9.307,.042,'Vinyle')
    a.rond(a.p(11.355,.193,9.387),a.p(11.355,.193,9.697),.018,'Or')
    a.ferme(.0014)
    a=f(13,'Profils de consoles et rinceaux')
    for x in [1.239,5.769,10.184]:
        a.rect(x-.052,x+.052,.011,.067,11.53,12.039,'Fer')
        a.courbe([(x,.063,11.946),(x,.57,11.946),(x,.569,11.69)],.014)
        a.courbe([(x,.029,11.576),(x,.431,11.946)],.016)
        a.tourne(a.p(x,.571,11.402),[(.115,-.031),(.121,.003),(.149,.216),(.06,.279)],'Fer',6)
        a.tourne(a.p(x,.571,11.402),[(.128,.008),(.158,.218)],'Opale',6)
        for j in range(6):
            u1=az(j*tau/6)
            a.rond(a.p(x,.571,11.402)+u1*.127,a.p(x,.571,11.621)+u1*.158,.009,'Fer')
    a.fin()
def eclairage():
    # De petites sources orientées uniquement vers les étals et le sol.
    # Les autres lumières de la scène et la courbe d’exposition du film sont conservées.
    for i,(k,x,d,z,p,largeur,dy) in enumerate([
        (791,2.12,.55,10.71,34,.39,-.28),(62,7,.29,10.307,6,.74,-.17),
        (16,1.48,.672,9.948,7,1.78,-.32),(160,4.488,.684,9.94,12,3.28,-.29),
        (37,3.878,.801,10.511,27,4.89,-.61),(18,3.68,.436,14.248,11,2.77,-.28),
        (35,2.669,.333,10.132,8,2.9,-.176),(13,6.297,.49,10.727,16,5.58,-.384)
    ]):
        a=f(k,'Clarté douce '+str(i+1));source=bpy.data.lights.new(a.titre,'AREA')
        source.energy=p;source.color=(1.,.645,.347);source.shape='RECTANGLE';source.size=largeur;source.size_y=.108
        o=bpy.data.objects.new(a.titre,source);a.c.objects.link(o);o.location=a.p(x,d,z)
        o.rotation_euler=(a.N*dy-Z*.637).to_track_quat('-Z','Y').to_euler();stats['Éclairages locaux']+=1
