from site33 import *
def active(me):
    vu=np.full(len(me.polygons),True)
    for a in me.attributes:
        if a.domain=='FACE' and a.data_type=='BOOLEAN' and not a.name.startswith('.'):
            mask=np.empty(len(vu),bool);a.data.foreach_get('value',mask)
            vu[mask]=False
    return vu
def exporter(s,nom):
    o=s.objects[mun];me=o.data
    for a in [o,s.objects['Moellons • '+mun]]:
        print(a.name,len(a.data.polygons),a.library,a.data.library,[(q.name,q.type)for q in a.modifiers],[(q.name,q.domain)for q in a.data.attributes if q.data_type=='BOOLEAN'])
    m=active(me)
    data=[]
    for i,f in enumerate(me.polygons):
        if not m[i] or f.material_index!=2 or f.normal.z<.01 or not (40<f.center.x<124 and 7<f.center.y<81 and f.center.z>13):continue
        a,b,c,d=[o.matrix_world @ me.vertices[j].co for j in f.vertices]
        p=(a+d)*.5;q=(b+c)*.5
        data.append([i,*p,*q,(b-c).length,(d-a).length])
    np.savetxt(C/(nom+'.csv'),data,fmt='%.5f')
    print(len(data),data[:1])
if __name__=='__main__':
    if 'mont' in sys.argv:exporter(ouvrir(master),'mont')
    else:exporter(secteur(),'pieces')
