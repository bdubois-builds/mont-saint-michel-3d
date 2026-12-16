"""Vérification autonome sur le dossier décompressé. Les originaux sont facultatifs."""
from registre import *
import fitz,ezdxf,subprocess,hashlib,openpyxl
def verifier():
    if not __debug__:raise RuntimeError("Relancer sans l’option -O")
    for n,nb in [('Provenance',24),('Controles',150),('Stabilite',110),('Sondages',243),('Bibliographie',20),('Index-POP',22),('Niveaux',8),('Synthese',8),('Emprises',4495)]:
        assert len(lignes(n+'.csv'))==nb,n
    assert len(set((q['Feuille'],q['Point']) for q in lignes('Controles.csv')))==150
    assert Counter(q['Usage'] for q in lignes('Controles.csv'))=={'Témoin':110,'Calage':32,'Au-delà du pli':8}
    matrices=json.loads((p/'Matrices.json').read_text())
    for q in lignes('Controles.csv'):
        def xy(a,b):return np.array([float(q[a]),float(q[b])])
        z=np.r_[xy('u_px','v_px'),1]@np.array(matrices[q['Feuille']]['vers_HT'])-xy('X_HT','Y_HT')
        assert np.max(abs(z-xy('dX_archive_modele_m','dY_archive_modele_m')))<.000501
        assert abs(np.linalg.norm(z)-float(q['Ecart_m']))<.000501
    for k in niveau:
        test=[float(u['Ecart_m']) for u in lignes('Controles.csv') if u['Feuille']==k and u['Usage']=='Témoin']
        n,med,maxi,_=bilan(k)
        assert len(test)==n and abs(np.median(test)-med)<.000501 and abs(max(test)-maxi)<.000501
    print('Recalcul de 150 décalages depuis les matrices · 32 appuis, 110 témoins, 8 exclus au pli.')
    for k,v in [('B',0),('Avant-salle',6),('Chevaliers',81)]:
        s=[q for q in lignes('Sondages.csv') if q['Zone']==k]
        assert len(s)==81 and len({(q['X_HT'],q['Y_HT']) for q in s})==81
        assert sum(bool(q['Premier impact']) for q in s)==v
        print(f'{k} · {v}/81 impacts')
    r=lignes('Passage-V04.csv')
    assert len(r)==2725 and all(q['Résultat']=='Contrôle' for q in r)
    assert min(float(q['Échappée']) for q in r if q['Échappée'])==2.6124
    assert max(abs(float(q['Sol prévu'])-float(q['Impact bas'])) for q in r)<.05
    assert len({(q['s_m'],q['deport_m']) for q in r})==2725
    print('Descente V04–05 · 2 725 contrôles, hauteur libre minimale mesurée de 2,61 m.')
    files=sorted((p/'DXF').glob('*.dxf'))
    assert len(files)==13 and len(list((p/'Geometrie').glob('*.json')))==12
    for f in files:
        n=f.stem;doc=ezdxf.readfile(f)
        a=doc.audit()
        assert doc.units==ezdxf.units.M and not a.has_errors and not a.has_fixes
        d=doc.modelspace()
        pol=[(typ,pts) for typ,_,ls in geom(n)['lignes'] for pts in ls if len(pts)>=2]
        lines=[q for q in d if q.dxftype()=='LWPOLYLINE']
        assert len(lines)==len(pol)>0
        for q,(t,v) in zip(lines,pol):
            assert q.dxf.layer==t and np.array_equal(q.get_points('xy'),v)
        assert len(d)-len(lines)==(3*len(planches[['C15','C16','C17'][ajout.index(n)]]) if n in ajout else 0)
        print(f'{n} · {len(lines)} polylignes DXF en mètres conformes aux intersections JSON.')
    d=fitz.open(p/'Atlas.pdf');assert len(d)==15
    urls=[]
    for page in d:
        assert abs(page.rect.width*25.4/72-420)<.02 and abs(page.rect.height*25.4/72-297)<.02
        assert len(page.get_text())>250
        for z in page.get_links():
            u=z['uri'];assert u.startswith('https://')
            if u.startswith(web+'#'):assert u.split('#')[1] in ordre+['Trente-Cierges','Descente']
            if u.startswith(raw):assert (p/u[len(raw):]).is_file()
            urls.append(u)
    assert len(urls)>=18
    print(f'Atlas · 15 pages A3 paysage, {len(urls)} liens HTTPS contrôlés sur leur structure.')
    book=openpyxl.load_workbook(p/'Registre.xlsx',read_only=True)
    assert book['Contrôles'].max_row==151 and book['Sondages'].max_row==244
    print(f'Registre · {len(book.sheetnames)} feuilles, réouverture réussie.')
    book.close()
    if (p/'Archives').is_dir():
        for q in lignes('Provenance.csv'):
            f=p/'Archives'/(q['Repère']+Path(q['Chemin Git']).suffix)
            assert hashlib.sha256(f.read_bytes()).hexdigest()==q['SHA-256']
        print('Empreintes SHA-256 des 24 fichiers documentaires vérifiées.')
    subprocess.run(['node',str(p/'Atelier/test.cjs')],check=True)
if __name__=='__main__':verifier()
