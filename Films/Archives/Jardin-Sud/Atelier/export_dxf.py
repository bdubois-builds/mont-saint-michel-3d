"""Écrire le plan 3D dans le repère local du film. Unité mètre."""
import json,ezdxf
from pathlib import Path
D=Path(__file__).resolve().parents[1]/'Mesures'
doc=ezdxf.new('R2010',units=ezdxf.units.M)
plan=doc.modelspace()
data=json.loads((D/'contours_uvz.json').read_text())
for layer,idx in zip(data,[3,32,8,9,4,24,34,84]):
    doc.layers.add(layer,color=idx)
    for contour in data[layer]:
        pts=[(-6.2+.928*u-.372*v,-78.5+.372*u+.928*v,z) for u,v,z in contour]
        plan.add_polyline3d(pts,close=True,dxfattribs={'layer':layer})
doc.set_modelspace_vport(height=40,center=(0,-69))
dest=D/'Jardin-Sud.dxf'
doc.saveas(dest)
lecture=ezdxf.readfile(dest)
audit=lecture.audit()
assert not audit.errors and not audit.fixes and lecture.units==6
assert len(lecture.modelspace())==sum(map(len,data.values())) and all(o.is_closed for o in lecture.modelspace())
print(len(lecture.modelspace()),'contours 3D fermés, 8 calques de restitution, mètres')
