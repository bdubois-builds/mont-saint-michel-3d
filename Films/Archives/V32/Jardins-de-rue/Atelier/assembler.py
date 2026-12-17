from base import *
def lier(s):
    with bpy.data.libraries.load(str(B/'Plantations.blend'),link=False)as(a,b):
        b.collections=[n for n in a.collections if n.startswith('V32 •')]
    assert len(b.collections)==1
    col=b.collections[0]
    s.collection.children.link(col)
    return col

if __name__=='__main__':
    mont='mont' in sys.argv
    nom='Mont-V32' if mont else 'Jardins'
    s=ouvrir(master if mont else src)
    def etat():
        return [s.camera.name,s.frame_start,s.frame_end,s.render.fps,s.render.resolution_x,s.render.resolution_y]
    avant=etat()
    assert s.frame_end==(2304 if mont else 216)
    assert not any(o.name.startswith('V32 •') for o in s.objects)
    collection=lier(s)
    assert len(collection.all_objects)==len(list(csv.DictReader(open(J/'Maillages.csv'))))
    s.name='V32 • '+('Mont complet • Jardins de rue' if mont else 'Jardins de rue • De la montée à la Croix')
    d=bpy.data.collections.new('32   Jardins de rue • Douze cadrages')
    s.collection.children.link(d)
    with (J/'Vues.csv').open('w') as f:
        table=csv.writer(f)
        table.writerow(['vue','x','y','z','qw','qx','qy','qz','focale','exposition','decentrement_y'])
        for i,cadre in enumerate(cadrages(),1):
            p,q,l,ev,dy=cadre
            nouvelle(s,d,'V32 / %02d • Jardins'%i,cadre)
            table.writerow([i,*p,*q,l,ev,dy])
    d.hide_viewport=True
    s['V32 / Études']='Activer la collection 32 pour les cadrages fixes, ratio 16:9 et exposition EV de chaque caméra, à l’image 39 du secteur.'
    s['V32 / Réversibilité']='Masquer la collection V32 • Jardins de rue et Croix de Jérusalem pour revenir au décor précédent.'
    s['V32 / Sources']='Interprétation visuelle du printemps. Crédits dans Etudes/Reperes.csv. Positions dans le repère du film.'
    if not mont:
        s.frame_set(39)
        s.render.filepath='//Images/Montee-'
    assert avant==etat()
    chemin=Path(os.getenv('SORTIE',B))/(nom+'.blend')
    print('Prêt',avant,chemin,[i.filepath for i in bpy.data.libraries],flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(chemin),compress=True,relative_remap=True)
    print('Écrit',chemin.stat().st_size)
