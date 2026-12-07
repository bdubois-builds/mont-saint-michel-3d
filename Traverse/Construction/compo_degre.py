"""Positions et cibles en mètres dans le repère du bourg."""
import degre_nav as d
def reg(p):return d.world(p[:2],p[2])
CAMERAS={nom:(reg(p),reg(q),lens,vertical)for nom,p,q,lens,vertical in [
 ('Mâchicoulis',(60.08,-10.87,66.37),(52.76,-15.38,69.70),22,True),
 ('Passerelle',(21.36,-22.315,74.55),(31.59,-21.814,76.07),26,True),
 ('Gardes',(*d.G(8.73,2.39),62.19),(*d.G(.58,2.66),62.78),19,False),
 ('Maquettes',(-12.61,-13.19,81.537),(-8.44,-11.23,81.224),28,False),
 ('Gaultier',(3.49,-20.007,81.66),(3.68,-9.49,83.59),32,True),
 ('Belle-Chaise',(56.37,-13.55,66.97),(62.176,-8.99,70.55),22,True)]}
