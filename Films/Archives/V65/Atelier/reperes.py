"""Dans Blender, ouvrir Passages.blend puis lancer ce texte. Aucun enregistrement automatique."""
from pathlib import Path
import json
import bpy

def reperer():
    scene=bpy.context.scene
    src=Path(bpy.data.filepath)
    if src.name!='Passages.blend' or scene.name!='V65 • Marches et murets':
        raise ValueError('Ouvrir Village/Scenes/Passages.blend dans la restitution V65.')
    base=src.parents[2]/'Controle'
    def lire(nom):
        return json.loads((base/(nom+'.json')).read_text(encoding='utf8'))
    murs=lire('paralleles-apres')
    pentes=lire('reseau-apres')
    if murs['scene']!=lire('scene')['bilan']['scene']:
        raise ValueError('Les contrôles appartiennent à deux scènes différentes.')
    titre='V65 • Repères de contrôle'
    if titre in scene.collection.children:
        return scene.collection.children[titre]
    def creer(parent,nom):
        c=bpy.data.collections.new(nom)
        parent.children.link(c)
        c.hide_render=True
        return c
    principal=creer(scene.collection,titre)
    lots=[creer(principal,'V65 • '+nom) for nom in
        ['Murs près des voies','Murs hors des voies','Pentes à examiner']]
    def ajouter(k,nom,xyz,forme,donnees):
        o=bpy.data.objects.new(nom,None)
        lots[k].objects.link(o)
        o.empty_display_type=forme
        o.empty_display_size=.16
        o.location=xyz
        o.hide_render=True
        o.show_name=True
        o['Contrôle']=json.dumps(donnees,ensure_ascii=False)
        return o
    for i,q in enumerate(murs['groupes'],1):
        voie=q['voie'] or {}
        nom='B%03d'%i
        if voie:nom+=' · '+(voie['nom'] or voie['id'])
        o=ajouter(0 if voie else 1,nom,q['xyz'],'CUBE' if q['type']=='recouvrement' else 'SPHERE',q)
        o['Type']=q['type']
        o['Ouvrages']=' / '.join(dict.fromkeys(q['ouvrages']))
    i=0
    for voie in pentes['voies']:
        for alerte in voie['alertes']:
            if alerte['classe']!='pente':continue
            i+=1
            nom='S%03d · %s · station %d'%(i,voie['id'],alerte['station'])
            ajouter(2,nom,alerte['xyz'],'PLAIN_AXES',alerte)
    assert len(principal.all_objects)==murs['bilan']['groupes']+pentes['bilan']['classe']['pente']
    return principal

if __name__=='__main__':print(reperer().name)
