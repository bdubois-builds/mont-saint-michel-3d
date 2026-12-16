"""Vérification locale de l'édition monopage. Aucun site distant n'est ouvert."""
from dessins import *
from playwright.sync_api import sync_playwright
from shutil import which
def tester():
    capt=D/'calculs'
    capt.mkdir(exist_ok=True)
    with sync_playwright() as p:
        b=p.chromium.launch(headless=True,executable_path=which('chromium'))
        for w,h in [(1440,1000),(375,812)]:
            page=b.new_page(viewport={'width':w,'height':h},offline=True)
            erreurs=[]
            page.on('pageerror',lambda err:print(err) or erreurs.append(str(err)))
            page.set_default_timeout(4500)
            page.set_content((D/'Coupes.html').read_text())
            page.wait_for_selector('#vue[src]')
            page.screenshot(path=str(capt/f'test-{w}.png'))
            assert page.locator('#titre').inner_text()=='Colonne'
            for i,k in enumerate(axes):
                page.locator('#lettres button').nth(i).click()
                assert page.locator('#sous').inner_text()=='Coupe '+k
                assert page.locator('#metres tr').count()==len(lignes(k))
                assert page.locator('#coupe path').count()>3
                assert page.evaluate('document.body.scrollWidth<=innerWidth')
            page.locator('#dev').click()
            assert page.locator('#sous').inner_text()=='Profil développé'
            page.locator('#dev').click()
            for n in cal:
                page.select_option('#fonds',n)
                assert nb(cal[n]['delta_local'],3) in page.locator('#calcul').inner_text()
            page.locator('#fonds').scroll_into_view_if_needed()
            page.screenshot(path=str(capt/f'fond-{w}.png'))
            for i in range(11):
                page.locator('#etapes button').nth(i).click()
                page.wait_for_function('document.getElementById("vue").naturalWidth===1120')
                page.locator('#plein').click()
                assert page.locator('#zoom').is_visible()
                page.locator('#fermer').click()
            assert not erreurs,erreurs
            assert page.evaluate('[...document.images].filter(i=>!i.complete||!i.naturalWidth).length')==0
            print(w,'8 coupes, profil, 11 vues, 3 calages');page.close()
        b.close()
if __name__=='__main__':tester()
