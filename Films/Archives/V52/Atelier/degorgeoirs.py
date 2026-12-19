"""Gargouilles à col nervuré, tête et deux ailes. Forme sculptée interprétée."""
from moulures import *

def bestiaire(m,k,a,z,d,x=0,haut=False):
    m.face(a)
    l=.688 if haut else 1.152
    h=(.635 if haut else 1.)*R.uniform(.944,1.053)
    flex=R.uniform(-.035,.036);profil=R.uniform(-.015,.022)
    def p(u,f,t):
        return (x+h*(u+flex*t**2),z+h*(f+profil*t*t),d+l*t)
    def courbe(pts,r,matiere='cu',n=8):
        m.courbe([p(*q)for q in pts],h*np.array(r),matiere,n)
    def bosse(y,b,t,i,j,n,mat):
        m.boule(p(y,b,t),(i*h,j*h,n*l),mat,9,6)
    def corps(tranches,mat):
        anneaux=[]
        for t,w,f,b in tranches:
            section=[]
            for j in range(12):
                theta=2*pi*j/12
                # Dépression du chéneau sur le dos de la bête.
                section.append(p(w*cos(theta),f+b*sin(theta)-(.048 if j==3 else 0.),t))
            anneaux.append(section)
        m.anneaux(anneaux,mat)
    corps([(-.143,.113,-.087,.16),(.06,.147,-.052,.165),(.23,.142,-.027,.138),(.33,.124,.004,.111),(.48,.084,.011,.082),(.607,.081,.024,.074),(.74,.096,.023,.089),(.785,.113,.012,.11),(.844,.091,.014,.102),(.895,.076,-.002,.078),(.979,.067,-.021,.057),(.998,.056,-.025,.051)],'cu')
    for s in [-1,1]:
        courbe([(s*.082,-.015,.028),(s*.079,.061,.27),(s*.045,.086,.541),(s*.069,.101,.697),(s*.076,.102,.809),(s*.037,.042,.959)],[.047,.039,.019,.021,.028,.016],'cv')
        # Aile plaquée et nervures de la membrane
        pts=[p(x0*s,z0,t0)for x0,z0,t0 in [(.101,-.158,-.01),(.173,.011,.133),(.222,.107,.302),(.214,.174,.45),(.162,.116,.491),(.126,.006,.409),(.11,-.091,.224)]]
        m.lame(pts,(s*.036*h,0.,0.),'co')
        for j in range(3):
            courbe([(s*.178,.028,.115),(s*(.219-j*.014),.08-j*.046,.24),(s*(.252-.024*j),.144-.043*j,.394),(s*(.226-.024*j),.167-.042*j,.436)],[.018,.016,.012,.008],'cu')
        # Cornes rabattues, arcade orbitaire, yeux, narines
        courbe([(s*.067,.07,.8),(s*.099,.107,.756),(s*.104,.137,.680),(s*.123,.158,.648)],[.036,.028,.014,.003],'co')
        courbe([(s*.077,-.024,.86),(s*.105,.059,.827),(s*.083,.104,.78),(s*.061,.098,.723)],[.017,.026,.021,.009])
        bosse(s*.091,.037,.848,.022,.023,.021,'cf')
        bosse(s*.107,.043,.848,.012,.012,.014,'co')
        bosse(s*.056,.003,.967,.026,.022,.024,'co')
        bosse(s*.065,.009,.984,.013,.013,.009,'cf')
        # Écailles et mâchoire retroussée
        for j in range(4):
            bosse(s*(.092-.005*j),-.006,.417+.065*j,.013,.016,.022,'cu')
        courbe([(s*.076,-.042,.787),(s*.072,-.085,.87),(s*.046,-.134,.949),(s*.033,-.129,.995)],[.037,.031,.022,.017],'cu')
        for t in (.881,.945):courbe([(s*.045,-.056,t),(s*.046,-.109,t+.014)],[.014,.004],'cv')
    bosse(0,-.04,1,.047,.033,.005,'cf')
    courbe([(0,-.044,.742),(0,-.071,.839),(0,-.115,.926),(0,-.117,.984)],[.049,.048,.038,.029],'cf')
    for j in range(3):
        courbe([(0,-.058,.603+j*.069),(0,-.137,.559+j*.068),(0,-.171,.485+j*.070)],[.035,.028,.009],'co')
def gargouilles(bas,haut):
    for j in range(8):
        a=j*PAS
        bestiaire(bas,j,a,128.961,2.591)
        bas.bloc(-.096,.096,128.62,129.152,2.393,2.693,'co',.01)
        bas.courbe([(0,128.237,2.158),(0,128.277,2.339),(0,128.476,2.55),(0,128.557,2.612),(0,128.85,2.73)],[.072,.083,.09,.074,.054],'co')
        for s in (-1,1):
            bestiaire(haut,j,a+s*.146,133.652,1.773,haut=True)

