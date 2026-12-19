"""
Pignons et raccord transversal au dos du piédroit du Saut-Gaultier.
Les cotes intérieures de la liaison ne sont pas mesurées.
"""
from taille import *
def raccord(lot):
    # Le retour ouest, apparu nu à travers une coupure du maillage photographique.
    def habiller(z0,z1,largeur,face,pas=.248):
        for z,Z in assises(z0,z1,pas):
            m=(z+Z)*.5
            a,b=largeur(m)
            if b-a<.01:continue
            for g,h in coupe(a,b,.487):
                def section(k):
                    u,v=largeur(k)
                    a0=u+(v-u)*(g-a)/(b-a)+.004
                    b0=u+(v-u)*(h-a)/(b-a)-.004
                    x=face(k)
                    return [(x-.012,k,a0),(x-.012,k,b0),(x+.168,k,b0),(x+.168,k,a0)]
                lot.anneaux([section(z+.005),section(Z-.005)],ton())
    # Socle, tête en retrait, pignon adossé aux ardoises.
    lot.bloc(-44.956,-44.42,66.6,76.33,14.96,19.24,'mortier')
    habiller(66.6,76.33,lambda h:(15.11,19.324),lambda h:-44.995)
    habiller(76.33,83.959,lambda h:(15.12,18.547),lambda h:-44.995)
    habiller(83.959,86.66,lambda h:(15.09,18.64-(h-84.)/.838),lambda h:-44.992)
    # La loge se rattache au mur haut V51, sous le solin de rive.
    lot.bloc(-41.714,-41.265,76.201,84.634,15.096,18.575,'mortier')
    lot.bloc(-41.743,-41.293,84.627,86.689,15.06,lambda x,z:18.578-(z-84.624)/.77,'mortier')
    # Chaînage latéral intérieur. La face déjà restituée du gros piédroit V48
    # reste intacte. Le retour est calé sur les profils de la mission 2022.
    def angle(z):
        return -31.735-.008*(z-74.)-.0174*max(67.-z,0)
    def cote(z):return 22.842+.058*max(73.-z,0)
    for a,b in [(59.648,66.9),(66.9,73.),(73.,76.33),(76.33,81.09)]:
        def empreinte(z):
            x=angle(z)
            return [(x,z,18.366),(x,z,cote(z)),(-30.609,z,cote(z)),(-30.609,z,18.366)]
        lot.anneaux([empreinte(a),empreinte(b)],'mortier')
        habiller(a,b,lambda z:(19.146,cote(z)),angle,.291)
        for z,Z in assises(a,b,.283):
            for x,X in coupe(angle((z+Z)/2),-30.895,.414):
                pierre(lot,x,X,z,Z,22.61,lambda x,h:cote(h)+.02,ton())
    # Pied du retour à la jonction du terrain.
    lot.bloc(-31.68,-30.562,58.277,59.661,19.03,23.34,'bas')
