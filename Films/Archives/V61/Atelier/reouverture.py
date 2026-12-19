"""Vérifier les six façades sur le fichier de restitution, après réouverture."""
import bpy, json, sys
from pathlib import Path
sys.path.insert(0,str(Path('Atelier').resolve()))
from mathutils import Vector
from facades import arbre, mesurer

def controler(s):
    d=json.loads(s['Baies V60'])
    n=sondes=tableaux=0
    poses=[]
    for nom,supports in d['details'].items():
        candidats=[o for o in s.objects if o.name.startswith('Baies   ·   ') and o.parent and o.parent.name[:3]==nom[:3]]
        assert len(candidats)==1,(nom,[q.name for q in candidats])
        ob=candidats[0]
        m=arbre(s.objects[nom])
        p=arbre(s.objects['Moellons • '+nom])
        iv={b.num:b for b in mesurer(ob)}
        for r in supports:
            n+=1
            b=iv[r['face']]
            # Sur les baies à nouveau tableau, le fond se trouve 64 mm
            # en arrière du plan des petits bois. Revenir au repère du nu.
            retrait=r['retrait_m']
            if retrait:
                b.o+=b.n*(retrait+.064)
                tableaux+=1
                assert b.sondage(m,retrait)==0,(nom,b.num,'obstacle')
                v=arbre(s.objects['Vitrage et détails · '+ob.name])
                impact=v.ray_cast(b.pt(.03,.02,b.h*.6),-b.n,retrait+.08)[3]
                assert impact and abs(impact-.02-retrait)<.004,(nom,b.num,'verre',impact)
                poses.append([nom,b.num,round(1000*(impact-.02),2)])
            assert (b.o-Vector(r['origine'])).length<.0002,(nom,b.num,'repère',b.o)
            assert b.sondage(p)==0,(nom,b.num,'moellons')
            sondes+=247
    assert n==d['total']['baies_degagees'] and tableaux==10
    q=dict(baies=n,sondes_sur_parement=sondes,sondes_sur_mur=tableaux*247,retraits_verre_mm=poses)
    print('Vérification des baies à la réouverture',q,flush=True)
    return q

if __name__=='__main__':
    bpy.ops.wm.open_mainfile(filepath=str(Path(sys.argv[1]).resolve()),load_ui=False,use_scripts=False)
    q=controler(bpy.context.scene)
    Path('Controle/reouverture-baies.json').write_text(json.dumps(q,ensure_ascii=False,indent=1))

