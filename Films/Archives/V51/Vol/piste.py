"""Deux travellings en coordonnées de la nef, 24 images par seconde."""
from repere import xyz as p
from math import sin,cos,pi
N=288
COUPE=168
def cadre(i):
    t=i/(COUPE-1) if i<COUPE else (i-COUPE)/(N-COUPE-1)
    # Accélération continue, vitesse nulle aux deux bouts du plan.
    t=t*t*(3.-2.*t)
    u=sin(pi*t)
    if i<COUPE:
        return p(-52.+33*t,-57.+18*t-2*u,105.-11.5*t),p(-23+7.4*t,-12.+1.4*t,90.87-4.36*t),32.-1.35*t
    return p(-26.25+8.85*t,-23.43-1.63*t-.95*u,84.9-3.12*t),p(-13.+1.51*t,-14.25-2.63*t,83.79-1.91*t),27.2+.82*t

# Les arrêts sont indexés à partir de zéro. Les numéros d'images Blender débutent à 1.
REPERES={
 0:('Le comble cintré','Comparer les rangs d’ardoise au-dessus du chéneau et la petite lucarne des infirmeries.'),
 68:('La nef romane','Suivre les assises entre les quatre baies hautes et le relief des contreforts.'),
 113:('Les vitraux','Regarder les appuis et le dessin des plombs dans les deux registres de fenêtres.'),
 161:('Le collatéral','Repérer la dernière ouverture derrière le mur du Saut-Gaultier et le retour vers la tourelle.'),
 177:('Le bras sud','Comparer les deux parties de la tourelle et la verrière de l’orgue sur le mur à droite.'),
 223:('Les arcades','Quatre ouvertures à l’ouest, six au sud. Suivre le retour du couronnement au-dessus des colonnettes.'),
 280:('Le profil des arcs','Regarder les redents des arcs, le retrait des supports et les ombres portées sur le sol de la galerie.')
}

