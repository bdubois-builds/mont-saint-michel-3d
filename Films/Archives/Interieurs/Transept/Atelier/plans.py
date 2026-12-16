"""Planches DXF en mètres. Les contours tests sont sur des calques éteints par défaut."""
from calage import *
import ezdxf
from ezdxf.enums import TextEntityAlignment as align
out=D/'Plans';out.mkdir(exist_ok=True);E=lire('Etude.json')
def doc():
    global dw,m
    dw=ezdxf.new('R2010');dw.units=ezdxf.units.M;dw.header['$MEASUREMENT']=1
    m=dw.modelspace()
    for k,co in dict(TC=126,SM=32,Gros=44,Bati=7,Peau=9,Dalle=12,Axe=8,Notes=7,Mesure=4,Test_NORD=110,Test_SUD=24,Archives=6).items():
        a=dw.layers.add(k,color=co)
        if k.startswith('Test'):a.off()
def poly(P,layer):
    m.add_lwpolyline(P,dxfattribs={'layer':layer})
def text(x,y,s,h=.28):
    m.add_text(s,height=h,dxfattribs={'layer':'Notes'}).set_placement((x,y),align=align.MIDDLE_CENTER)
def save(k,b,w,x,y):
    dw.set_modelspace_vport(height=w,center=(x,y))
    dw.saveas(out/(k+'.dxf'))
    test=ezdxf.readfile(out/(k+'.dxf'));a=test.audit()
    assert not a.errors and test.units==6 and not a.fixes,(k,a.errors,a.fixes)
    print(k,len(test.modelspace()))
def dim(x,X,y,lab):
    poly([(x,y),(X,y)],'Mesure')
    for i in (x,X):poly([(i-.11,y-.11),(i+.11,y+.11)],'Mesure')
    text((x+X)/2,y+.34,lab)
for k,(j,u) in R['plans'].items():
    doc()
    for g,n,pol in R['traces'][k]:
        for a in pol:poly(a,g)
        if g in ('TC','SM') and k!='Haut':
            dx=dy=0
            if j==2:
                pt0=E['plans']['D148'];title,r,x=pt0['points'][int(g=='SM')]
                dx=pt(np.array(pt0['local']),r)[0]-x
            else:dy=E['simulations'][g]['hausse']
            for a in pol:poly(np.array(a)+[dx,dy],'Test_NORD' if g=='TC' else 'Test_SUD')
    if j==2:
        bas=k=='Bas'
        poly([(-23,0),(23,0)],'Axe');poly([(0,-9),(0,10)],'Axe')
        text(0,12,('Cryptes' if bas else 'Transept')+'    /    Z = %.3f m    /    Nord à gauche, est en haut'%u,.44)
        a,b=(-11.54782,12.61432) if bas else (-17.777,19.26)
        dim(a,b,-10,'Maquette   %.3f m'%(b-a))
        for n,v in E['plans'].items():
            if v['haut']==bas:continue
            for name,r,c in v['points']:
                xy=pt(np.array(v['local'])@np.linalg.inv(rotation(n)),r)
                m.add_circle(xy,.10,dxfattribs={'layer':'Archives'})
        text(0,-11,'Cercles : pointés locaux des trois plans    /    m'.replace(' :',' •'))
        save(k,0,32,0,1)
    else:
        poly([(0,68.5),(0,102 if j==0 else 91)],'Axe')
        for z in [70.35,71.05,80.61]:
            b=24 if j==0 else 11
            poly([(-b,z),(b,z)],'Mesure');text(-b-1,z,'%.2f'%z)
        text(0,105 if j==0 else 92,k+('   /   E = %.3f m    /    Nord à gauche'%u if j==0 else '   /   N = %.3f m    /    Ouest à gauche'%u),.42)
        if j==0:
            text(-12.726,67.8,'Trente-Cierges');text(12.303,67.8,'Saint-Martin')
        save(k,0,42 if j==0 else 29,0,86 if j==0 else 80)
for k,a in lire('Portes.json').items():
    doc()
    y=a['Z'];q=a['S'];s=a['ecarts']['D148']
    for n,tr in a['traits']:
        for p in tr:
            poly(p,k);poly(np.array(p)+[s,0],'Test_NORD' if k=='TC' else 'Test_SUD')
    x=a['gauche'][0];X=a['droite'][0]
    dim(x,X,y,'%.3f m'%(X-x));poly([(x+s,y),(X+s,y)],'Archives')
    text(q,y+4,'Ouverture '+k+'   /   E = %.2f m'%a['E'],.21)
    text(q,y-2.62,'Magenta • position test D148 au même niveau',.17)
    save('Porte-'+k,0,8.3,q+s*.5,y+.62)

