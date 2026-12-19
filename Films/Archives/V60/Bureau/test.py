import bpy,sys
sys.path.insert(0,'Atelier')
from tailler import *
o=bpy.data.objects['Cube']
a=o.data.attributes.new(name="MSM • bloc",type='FLOAT',domain='FACE')
for x in a.data:x.value=.65
n=tailler(o,[boite((0,0,0),(1,0),(0,1),(1,3,1))])
print(n,len(o.data.polygons),[round(x.value,4)for x in o.data.attributes["MSM • bloc"].data])
assert n==2 and len(o.data.polygons)==12
assert all(abs(x.value-.65)<1e-4 for x in o.data.attributes["MSM • bloc"].data)
assert abs(sum(x.area for x in o.data.polygons)-22)<1e-4
assert not o.data.validate(verbose=True)
print('Découpe contrôlée')
