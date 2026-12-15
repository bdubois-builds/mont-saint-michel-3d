"""Ajuster les panneaux pour conserver une séparation physique avec le décor."""
from mathutils import Vector as V
def placement(s):
    def orienter(nom,p,q,l,h=0,k=1):
        o=s.objects[nom];o.location=p
        o.rotation_euler=(V(q)-V(p)).to_track_quat('-Z','Y').to_euler()
        o.data.size=l
        if h:o.data.size_y=h
        o.data.energy*=k
    orienter('Le Poulain • ciel diffus',(0,1.925,1.357),(.959,7.833,1.16),1.23,1.585,.76)
    orienter('Lumière sur le tambour',(-.424,2.59,2.913),(1.34,5.616,1.454),.225,.704,.61)
    orienter('Le jour sur les dalles du passage',(5.385,7.185,3.29),(4.209,9.642,-.064),.808,k=.73)
    orienter('Liseré sur le revers du câble',(-.674,10.306,3.216),(-.356,7.966,1.432),.624,k=.81)
    orienter('Portillon nord • lumière rasante',(-.312,11.969,.551),(.416,10.944,1.863),.806,k=.84)
    orienter('Rebond sur le seuil',(.549,3.068,.601),(.772,5.391,4.107),1.076,k=.82)
    orienter('Rayons du revers',(1.79,7.84,3.723),(.485,7.718,4.625),.258,k=.678)
    orienter('Au revers de la roue',(2.037,7.122,.383),(.416,7.284,3.061),.642,k=.791)
    orienter('Voûte • retour est',(5.182,8.067,2.943),(4.116,7.684,1.781),1.056,k=.68)
