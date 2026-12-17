"""Ajoute la collection. Les anciennes potences restent dans le maître, masquées et récupérables."""
from metiers import *
import metiers as m
import csv
def masquer(s):
    bilan={}
    for nom in ['enseigne-poisson • 00','enseigne-voilier • 01','enseigne-voilier • 03','enseigne-clef • 01','lanterne • 07']:
        for o in s.objects:
            if o.name in [nom,'Abords • '+nom] or (nom.startswith('enseigne') and o.name.startswith('Abords • '+nom+'.')):
                o.hide_render=o.hide_viewport=True
                bilan[o.name]='ancienne instance'
    # Masques réversibles des enseignes solidaires des anciennes baies.
    for k,nom,x,g,h,z in [(17,"Restaurant L'Auberge Saint-Pierre",.686,11.296,12.48,.31),
          (34,'Hôtel - Restaurant La Vieille Auberge',.686,20.294,21.66,.265),(37,'Maison.017',6.90,10.702,11.801,.265),
          (35,'Maison.015',8.99,10.799,12.177,.225),(13,'Maison.001',12.09,11.306,12.415,.258)]:
        for debut in ['','Vitrage et détails · ']:
            o=s.objects.get(debut+'Baies   ·   '+nom)
            if not o:continue
            a,b=map(np.array,base[k]);u=b-a;u/=np.linalg.norm(u);n=np.array([-u[1],u[0]])
            v=vertices(o);j=(v[:,:2]-a)@u;d=(v[:,:2]-a)@n
            sel=(abs(j-x)<.117)&(v[:,2]>g)&(v[:,2]<h)&(d>-.021)&(d<1.5)
            ids=np.where(sel)[0].tolist()
            if not ids:continue
            grp=o.vertex_groups.new(name='V31 • potence antérieure');grp.add(ids,1.,'REPLACE')
            mod=o.modifiers.new('V31 • substitution locale','MASK');mod.vertex_group=grp.name;mod.invert_vertex_group=True
            bilan[o.name]=len(ids)
    return bilan
def appliquer(s,rebattre=False):
    assert not any(o.name.startswith('V31 •') for o in s.objects),'V31 déjà présente'
    fichier=D/'Scenes/Boutiques.blend'
    if not rebattre:
        print('MASQUES',masquer(s))
        with bpy.data.libraries.load(str(fichier),link=False) as (src,dst):
            dst.collections=[q for q in src.collections if q.startswith('V31   /')]
        assert len(dst.collections)==1
        c=dst.collections[0];s.collection.children.link(c)
        bpy.context.view_layer.update()
        return c
    from haut import vieille,mouton,auberge
    parent(s);vieille();mouton();auberge()
    from coude import cles,sirene,lutins,meneaux
    cles();sirene();lutins();meneaux()
    from bas import galerie,reception,poste,entree,eclairage
    galerie();reception();poste();entree();eclairage()
    for o in meshes:
        assert max((np.ptp(np.array(o.bound_box),axis=0)))<16, (o.name,tuple(o.dimensions))
    for f in fonts.values():
        if not f.users:bpy.data.fonts.remove(f)
    bpy.context.view_layer.update()
    print('NOUVEAU',len(meshes),sum(u[1]for u in journal),sum(u[2]for u in journal),stats,flush=True)
    return m.racine
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    c=appliquer(bpy.context.scene,True)
    bpy.data.libraries.write(str(D/'Scenes/Boutiques.blend'),{c},fake_user=True,compress=True)
    with open(J/'Maillages.csv','w') as f:csv.writer(f).writerows([['maillage','points','faces']]+journal)
    (J/'Ouvrages.json').write_text(json.dumps(stats,indent=2,ensure_ascii=False))
