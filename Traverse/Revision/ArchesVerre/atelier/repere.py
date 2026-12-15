from math import atan2,cos,sin
ANG=atan2(.102,.994)+.162
CT,ST=cos(ANG),sin(ANG)
OX=-14.+(6.88+6.55)*CT+29.4*ST
OY=26.96+(6.88+6.55)*ST-29.4*CT
OZ=78.36
def position(x,y,z):
 return OX+x*CT-y*ST,OY+x*ST+y*CT,OZ+z
def eglise(x,y):
 return (x-OX)*CT+(y-OY)*ST,(y-OY)*CT-(x-OX)*ST
