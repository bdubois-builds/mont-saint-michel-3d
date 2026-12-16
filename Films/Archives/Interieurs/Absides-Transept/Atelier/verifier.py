"""Contrôler chiffres, calages, DXF, PDF et lecteur. Aucune requête réseau."""
import csv,sys,math,json,os,shutil
from pathlib import Path
import fitz
import numpy as np
import ezdxf
D=Path(__file__).resolve().parents[1]
def rows(n):
    with (D/n).open(encoding="utf-8-sig") as f:return list(csv.DictReader(f))
def check():
    m=json.loads((D/'Mesures.json').read_text())
    c=rows('Cordes.csv')
    assert len(c)==156 and len(rows('Intrados.csv'))==6
    assert len(rows('Amers.csv'))==len(rows('Retraits.csv'))==24
    assert len(rows('Traces.csv'))==sum(int(v['points']) for v in rows('Intrados.csv'))
    obs={}
    for k in c:
        lo=float(k['sud']);hi=float(k['nord'])
        assert lo<hi and abs((lo+hi)/2-float(k['milieu']))<1.1e-6
        obs.setdefault((k['E'],k['ecart_Z']),{})[k['zone']]=float(k['milieu'])
    nw=[v['TC']-v['SM'] for v in obs.values() if len(v)==2]
    assert len(nw)==75 and abs(np.median(nw)-m['variant']['mediane'])<1e-6
    assert abs(obs['5.85','0']['TC']-obs['5.85','0']['SM']-28.22451)<1.1e-5
    for k,q in m['plans'].items():
        Q=np.array(q['Q']);T=np.array(q['T'])
        assert np.allclose(Q.T@Q,np.eye(2)/q['local_ppm']**2) and np.linalg.det(Q)>0
        assert np.allclose((np.array(q['centres'])@Q+T),q['model'])
        assert abs(q['local']-(q['model'][1][0]-q['model'][0][0]))<1.e-7
        assert max(q['secteurs'])-min(q['secteurs'])<.01
        assert q['retrait'][0]<q['local']<q['retrait'][1]
    assert (m['plans']['D148']['ecart']<0<m['plans']['C16']['ecart'])
    assert m['plans']['D148']['lecture']>np.median(nw)
    model=ezdxf.readfile(D/'Plans'/'Absides.dxf')
    assert model.units==6 and not model.audit().has_errors
    assert len(model.modelspace().query("CIRCLE[layer=='BLENDER']"))==8
    doc=fitz.open(D/'Absides.pdf')
    assert len(doc)==3 and len(doc.get_toc())==3
    for page in doc:
        assert abs(page.rect.width*25.4/72-420)<.01 and abs(page.rect.height*25.4/72-297)<.01
        assert all(page.rect.contains(fitz.Rect(*block[:4])) for block in page.get_text('blocks'))
    print('OK • échantillons, matrices, entraxes, DXF en mètres et trois feuilles A3')
    if '--web' not in sys.argv:return
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True,executable_path=os.getenv('CHROMIUM') or shutil.which('chromium'))
        for w in [1360,390]:
            page=browser.new_page(viewport={'width':w,'height':940},offline=True)
            errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
            page.set_content((D/'Comparer.html').read_text())
            for k,row in m['plans'].items():
                page.locator('[data-k="'+k+'"]').click()
                for mode in ['local','atlas']:
                    page.locator('#mode').select_option(mode)
                    target=row['lecture' if mode=='atlas' else 'local']
                    assert abs(float(page.locator('#span').inner_text().split()[0].replace(',','.'))-target)<=.00501
                    assert page.locator('#plan image').get_attribute('href').startswith('data:image/jpeg')
                    assert page.locator('#plan circle').count()==10
                    assert page.evaluate('document.documentElement.scrollWidth<=window.innerWidth')
            for k in ['model','arcs','piles']:page.locator('#'+k).uncheck()
            assert page.locator('#plan > *').count()==1
            assert not errors,errors
            page.close()
        browser.close()
    print('OK • six réglages et trois calques testés hors ligne à deux largeurs')
if __name__=='__main__':check()
