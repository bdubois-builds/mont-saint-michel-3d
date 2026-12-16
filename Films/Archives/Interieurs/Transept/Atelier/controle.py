"""Contrôles indépendants du fichier d'étude après réouverture et sensibilité des axes."""
import bpy,math
from calage import *
def test():
    bpy.ops.wm.open_mainfile(filepath=str(D/'Transept.blend'),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    assert not bpy.data.libraries and len(bpy.data.scenes)==1 and len(s.collection.children)==7
    assert not any(o.is_missing for o in s.objects)
    assert not any(i.source=='FILE' and not i.packed_file for i in bpy.data.images)
    plans=lire('Etude.json')
    def find(prefix):return next(o for o in s.objects if o.name.startswith(prefix))
    sta=[]
    for j in (1,2,3,4):
        s.frame_set(j);bpy.context.view_layer.update()
        move=j%2==0
        a,b=find('TC • Deux travées'),find('CR • SM • Joints')
        tr=[o.matrix_world.translation.z for o in (a,b)]
        assert abs(find('Croisée et deux bras').matrix_world.translation.z)<1e-6
        assert find('Pénétration').hide_render!=move
        assert s.camera==next(q.camera for q in s.timeline_markers if q.frame==j)
        for el,k in zip(tr,['TC','SM']):
            assert abs(el-move*plans['simulations'][k]['hausse'])<.00001
        p=D/'Rendus'/f'Coupe-{j}.png';assert Image.open(p).size==(1920,1080)
        sta.append([j,s.camera.name,*tr])
    print(sta)
    def centre(k,t,v):
        xy=[]
        for g,n,pol in R['traces']['Bas']:
            if g!=k:continue
            for L in pol:
                for (x,y),(u,w0) in zip(L,L[1:]):
                    if min(y,w0)<=t<max(y,w0):xy.append(x+(u-x)*(t-y)/(w0-y))
        a=max(x for x in xy if x<v);b=min(x for x in xy if x>v)
        assert b-a>2
        return (a+b)/2
    span=[]
    for x in np.arange(5.55,6.1501,.05):
        a,b=centre('TC',x,-11.55),centre('SM',x,12.61)
        span.append([round(x,2),round(a,5),round(b,5),round(b-a,5)])
    table('Cordes.csv',['Est','S_milieu_TC','S_milieu_SM','Distance'],span)
    print('Portées 3D',min(r[-1] for r in span),max(r[-1] for r in span))
    assert abs(span[6][-1]-24.1621)<.0001
    assert all(23.9<v[-1]<24.4 for v in span)
    assert len(list((D/'Plans').glob('*.dxf')))==10
    m=plans['simulations']
    for k,x in m.items():
        assert abs(x['0.05']['avant']-x['0.1']['avant'])<.001
        assert x['0.05']['n']==14645
    assert m['SM']['0.05']['intersections']==9119 and not m['TC']['0.05']['intersections']
    data=dict(blender=bpy.app.version_string,mailles=sum(o.type=='MESH' for o in s.objects),bibliotheques=0,images=sta,tests_milieux=span)
    ecrire('Controle.json',data)
if __name__=='__main__':test()
