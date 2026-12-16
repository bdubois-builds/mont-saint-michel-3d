"""Vérifier les livrables sur disque. Aucune écriture dans les masters."""
import csv,json,hashlib,gzip,math,sys
from pathlib import Path
d=Path(__file__).resolve().parents[1]
if '--blender' in sys.argv:
    import bpy
    for name in ['Escaliers','Mont-Saint-Michel-Nord']:
        bpy.ops.wm.open_mainfile(filepath=str(d/(name+'.blend')),load_ui=False,use_scripts=False)
        S=bpy.data.scenes
        if name=='Escaliers':
            assert len(S)==1 and not bpy.data.libraries
            s=S[0];cams=[]
            for i in range(1,5):s.frame_set(i);cams.append(s.camera.name)
            assert len(set(cams))==4 and not any(o.is_missing for o in bpy.data.objects)
            print('Vues',cams)
        else:
            ctrl=json.loads((d/'Controle-master.json').read_text())
            assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==ctrl['master']
            assert len(S)==32 and len(bpy.data.libraries)==9
            assert not any(o.is_missing for o in bpy.data.objects)
            for s in S:
                assert ('AQ • Mortier des deux repos' in s.objects)==(s.name in ctrl['scenes_modifiees'])
    print('Blender conforme')
else:
    import fitz
    from boucle import comparer
    from dessins import apps,act,vol,routes,res
    assert len(apps)==128 and sum(float(i['Deport_m'])>0 for i in apps)==14
    assert max(abs(float(i['Delta_m'])) for i in apps)<.016
    assert len(vol)==25 and sum(abs(int(a['Hauteurs_signees'])) for a in vol)==265
    assert sum(len(j) for j in routes.values())*5==80005
    assert sum(len(j) for k,j in routes.items() if k!='04')==15456
    assert len(act['sondes_22_corrigees'])==5 and act['effet']==2257 and act['tests']==9620
    assert set(int(i[0]) for i in act['sondes_22_corrigees'])==set(range(2120,2125))
    assert len(list((d/'Plans').glob('*.dxf')))==12
    for n,m in [('Niveaux-Nord',9),('Fiche-terrain',1)]:
        with fitz.open(d/(n+'.pdf')) as f:
            assert len(f)==m
            p=f[-1];w=list(p.widgets())
            assert len(w)==18 and all(not g.field_value for g in w)
            for a in w:
                if a.field_name in ['CN','NS','SC']:
                    a.field_value={'CN':'1,20','NS':'−0,45','SC':'-0.745'}[a.field_name];a.update()
            with fitz.open(stream=f.tobytes(),filetype='pdf') as ff:
                r={row[0]:row[3] for row in comparer({i.field_name:i.field_value for i in ff[-1].widgets()})}
                assert r['somme']==.005 and r['SN']==.45
    print('Contrôles réussis')

