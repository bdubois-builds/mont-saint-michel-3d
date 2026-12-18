"""Choisir hors Blender les objets à charger pour un groupe de vues (emprise circulaire + fonds)."""
import json,sys
inv=json.load(open("sorties/inventaire.json")); reg=json.load(open("sorties/reglages.json"))
O=inv["objets"]; rend=set(reg["rendus"])
racine={}
def marche(a,top):
    for o in a["objets"]: racine.setdefault(o,top)
    for e in a["enfants"]: marche(e,top or e["nom"])
sc=list(inv["arbres"].values())[0]
for o in sc["objets"]: racine[o]="(racine)"
for e in sc["enfants"]: marche(e,e["nom"])
INTERIEURS={"Église haute","Cloître et réfectoire","Salles basses","Ateliers du Mont","Maisons ouvertes","Maisons ouvertes • compléments (bas de la rue)",
 "Maisons ouvertes • compléments (haut de la rue)","Maisons ouvertes • vie des intérieurs","V23   /   Saint-Pierre et accès","Portails et passage du cloître",
 "Photographies • intérieurs (compléments)","Habillage • gabarits du mobilier"}
FONDS={"Relief","Abbaye","Maisons","Couvertures • faîtages, solins et zinc","Littoral • IGN","Remparts","Estran • maçonnerie littorale","(racine)","Abbatiale • chœur flamboyant","Chevet • pinacles sculptés"}
def choisir(zone,sans=(),fonds=None,marge=45):
    x0,y0,R=zone; noms=[]; FONDS_=set(fonds) if fonds is not None else FONDS
    for n,o in O.items():
        if n not in rend or o["type"] not in("MESH","EMPTY","FONT","CURVE"): continue
        top=racine.get(n)
        if top in INTERIEURS or top in sans: continue
        if top in FONDS_: noms.append(n); continue
        Rz=R+marge if top in ('Maisons','Couvertures • faîtages, solins et zinc') else R
        if o["type"]=="MESH" and "bbmin" in o:
            dx=max(o["bbmin"][0]-x0,0,x0-o["bbmax"][0]); dy=max(o["bbmin"][1]-y0,0,y0-o["bbmax"][1])
            if (dx*dx+dy*dy)**.5<=Rz: noms.append(n)
        elif o["type"]=="EMPTY" and o.get("inst"):
            if ((o["loc"][0]-x0)**2+(o["loc"][1]-y0)**2)**.5<=Rz: noms.append(n)
    return noms
if __name__=="__main__":
    G=json.load(open(sys.argv[1])); M=inv["meshes"]
    for g,d in G.items():
        d["objets"]=[n for n in choisir(d["zone"],d.get("sans",()),d.get("fonds")) if n not in d.get("sans_objets",())]+[n for n in d.get("plus_objets",()) if n in O]
        t=sum(M[O[n]["data"]]["t"] for n in d["objets"] if O[n]["type"]=="MESH" and O[n]["data"] in M)
        print(g,len(d["objets"]),"objets",round(t/1e6,2),"M tri")
    json.dump(G,open(sys.argv[2],"w"),ensure_ascii=False)
