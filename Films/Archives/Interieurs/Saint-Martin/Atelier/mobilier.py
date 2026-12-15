"""Le mobilier suit l'état actuel des photos. L'implantation est interprétée."""
from crypte import *
def poser(B):
    # Autel sur une marche de pierre à carreaux et fine croix de métal.
    a=B.lot('Autel • emmarchement',.0064,3,'Mobilier')
    a.bloc(3.954,5.587,C-.821,C+.821,.003,.189,'joint')
    for i in range(6):
        for j in range(6):
            x=3.946+i*.274;y=C-.822+j*.274
            a.bloc(x,x+.27,y,y+.27,.146,.209,'pave')
    for j in range(6):
        y=C-.822+.274*j
        a.bloc(3.925,3.959,y,y+.269,-.006,.209,'arc')
    a.bloc(4.757,5.507,C-.671,C+.671,.209,.977,'autel')
    a.bloc(4.716,5.543,C-.709,C+.709,.972,1.03,'arc')
    a.bloc(4.659,5.6,C-.77,C+.77,1.024,1.151,'autel')
    f=B.lot('Croix • hampe et traverse',.0017,2,'Métal')
    f.bloc(5.28,5.471,C-.141,C+.141,1.151,1.166,'bronze')
    f.bloc(5.332,5.397,C-.035,C+.035,1.16,1.224,'bronze')
    f.bloc(5.355,5.384,C-.022,C+.022,1.213,2.666,'bronze')
    f.bloc(5.348,5.384,C-.309,C+.309,2.383,2.424,'bronze')
    # Garde-corps à maillons alternés posés sur une chaînette.
    a=B.lot('Garde-corps • maillons forgés',0,1,'Métal')
    for sign in (-1,1):
        x=4.563;y=C+sign*1.094
        for r,z,Z in [(.133,.001,.016),(.077,.016,.029),(.029,.028,.058),(.014,.054,.949),(.024,.911,.988)]:
            a.barre((x,y,z),(x,y,Z),r,'fer',24)
        for t,k in [((4.58,C+sign*2.056,.932),.235),((6.145,C+sign*1.74,.86),.294)]:
            p=V((x,y,.936));q=V(t)
            def courbe(u):return p.lerp(q,u)+V((0,0,-4*u*(1-u)*k))
            v=[courbe(i/200) for i in range(201)];lens=[0]
            for u,w in zip(v,v[1:]):lens.append(lens[-1]+(u-w).length)
            n=round(lens[-1]/.034)
            import bisect
            for j in range(n):
                tt=bisect.bisect_left(lens,(j+.5)*lens[-1]/n)/200
                axe=(courbe(tt+.001)-courbe(tt-.001)).normalized()
                u=axe.cross(V((0,0,1))).normalized()
                a.tore(courbe(tt),axe,u if j%2 else axe.cross(u),.0219,.0127,.00327,'fer',12,5)
    b=B.lot('Bancs des pèlerins • chêne',.005,2,'Mobilier')
    cl=B.lot('Chevilles, ferrures et clous',0,1,'Métal')
    def banc(x,y,L,angle,haut):
        def p(u,v,z):return (x+u*cos(angle)-v*sin(angle),y+u*sin(angle)+v*cos(angle),z)
        def part(l,r,a,h,z,Z):
            b.prisme([[p(u,v,t) for u,v in [(l,a),(r,a),(r,h),(l,h)]] for t in [z,Z]],'bois')
        for j in range(3):part(-L,L,-.231+j*.152,-.083+j*.152,.405,.467)
        for u in (-L+.145,0,L-.145):
            part(u-.043,u+.043,-.176,.171,.009,.408)
            part(u-.061,u+.061,-.201,.195,.002,.061)
            part(u-.056,u+.056,-.201,.208,.361,.404)
            for v in [-.126,.093]:cl.barre(p(u-.048,v,.284),p(u+.048,v,.284),.016,'fer')
            if haut:
                part(u-.034,u+.034,.215,.269,.128,.891)
                cl.barre(p(u,.205,.819),p(u,.273,.819),.011,'fer')
        part(-L+.066,L-.066,-.203,-.154,.289,.405)
        if haut:
            part(-L,L,.19,.231,.755,.89)
            part(-L,L,.175,.251,.886,.924)
    banc(-2.239,3.989,1.556,0,True)
    banc(-2.347,-3.993,1.62,pi,True)
    banc(1.867,-4.01,1.288,pi,False)
    banc(-4.042,1.615,1.291,pi/2,False)
    # Deux portes sur le revers. L'une est ouverte dans l'épaisseur de l'embrasure.
    bois=B.lot('Menuiseries • portes occidentales',.0026,2,'Mobilier')
    for i in range(11):
        y=1.929-.593+i*.108
        pan=cintre(1.929,2.065,.592,.182).intersection(rect(y,.18,y+.106,2.84))
        bois.extrusion(pan,murx(O-.548),-.103,0,'bois')
    bois.extrusion(cintre(1.929,2.065,.62,.162),murx(O-.682),-.034,.014,'noir')
    for z in [.402,1.243,1.972]:
        cl.bloc(O-.543,O-.522,1.438,2.485,z,z+.043,'fer')
        for i in range(8):
            y=1.486+i*.133
            cl.barre((O-.53,y,z+.021),(O-.514,y,z+.021),.012,'bronze')
    cl.tore((O-.493,2.311,1.173),(0,1,0),(0,0,1),.056,.056,.009,'fer')
    for j in range(12):
        x=O-1.78+j*.113
        bois.bloc(x,x+.111,-3.167,-3.095,.431,2.825,'bois')
    for z in [.72,1.628,2.455]:
        cl.bloc(O-1.827,O-.413,-3.094,-3.073,z,z+.066,'fer')
        for j in range(12):
            x=O-1.731+j*.113;cl.barre((x,-3.09,z+.034),(x,-3.057,z+.034),.015,'fer')
    cl.tore((O-.669,-3.023,1.414),(1,0,0),(0,0,1),.082,.082,.014,'fer')
    # Socles discrets des éclairages du sanctuaire et du passage.
    for y in [C+.93,C-.93]:
        cl.bloc(5.66,6.071,y-.122,y+.122,0,.086,'fer')
        cl.bloc(5.8,5.964,y-.092,y+.092,.086,.113,'bronze')
    cl.bloc(3.922,4.125,3.628,3.773,.822,1.021,'fer')
    for x,s in [(-.782,-1),(1.411,1)]:
        cl.bloc(x-.28,x+.28,min(s*3.926,s*4.31),max(s*3.926,s*4.31),3.368,3.468,'arc')
        cl.bloc(x-.122,x+.122,min(s*3.974,s*4.313),max(s*3.974,s*4.313),3.461,3.502,'fer')
    # Petit cartel sur la paroi septentrionale, comme sur la photo de détail.
    cl.bloc(-1.624,-1.282,4.232,4.264,.976,2.326,'signe')
    cl.bloc(-1.568,-1.338,4.229,4.232,2.117,2.122,'lettre')
    cl.tore((-1.455,4.229,2.02),(1,0,0),(0,0,1),.035,.035,.0023,'lettre')
    cl.bloc(-3.483,-1.633,4.073,4.236,.323,.452,'arc')
    for i in [-3.429,-2.554,-1.711]:cl.bloc(i,i+.032,4.114,4.172,0,.338,'fer')
    # Retour maçonné entre les deux arcs du degré.
    a=B.lot('Retour du passage de service',.0043,2,'Architecture')
    a.bloc(4.754,6.61,CG-.891,CG-.648,3.29,4.17,'granit')
    a.bloc(4.836,5.014,CG-.705,CG+.713,3.953,4.23,'joint')
    a.extrusion(rect(CG-.723,3.265,CG+.723,4.232)-cintre(CG,3.315,.665),murx(4.85),-.027,.123,'arc')

