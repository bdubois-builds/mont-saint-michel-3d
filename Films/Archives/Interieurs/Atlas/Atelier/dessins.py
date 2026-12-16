"""Vecteurs réutilisables avec les calques intérieurs, détails et enveloppe."""
import ezdxf
from ezdxf import units,zoom
from registre import *
def generer():
    out=p/'DXF';out.mkdir(exist_ok=True)
    for f in sorted((p/'Geometrie').glob('*.json'))+[p/'Profil-V04.json']:
        n=f.stem
        doc=ezdxf.new('R2010',units=units.M)
        m=doc.modelspace()
        for g,num in [('Architecture',7),('Galerie',5),('Detail',9),('Enveloppe',8),('Controle',1)]:
            doc.layers.add(g,color=num)
        for typ,o,lignes in geom(n)['lignes']:
            for pts in lignes:
                if len(pts)<2:continue
                m.add_lwpolyline(pts,dxfattribs={'layer':typ})
        if n in ajout:
            k=['C15','C16','C17'][ajout.index(n)]
            for o,d in analyse(k).items():
                x,y=model[o]
                m.add_line((x,y),point(k,o),dxfattribs={'layer':'Controle'})
                m.add_circle((x,y),.12,dxfattribs={'layer':'Controle'})
                m.add_text(o,height=.26,dxfattribs={'layer':'Controle'}).set_placement((x+.2,y+.17))
        zoom.extents(m,1.03)
        doc.saveas(out/(n+'.dxf'))
        print(n,len(m))
if __name__=='__main__':generer()
