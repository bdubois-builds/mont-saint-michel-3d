from pathlib import Path
import os,json,csv,math
D=Path(__file__).resolve().parents[1]
J=json.loads((D/'Resultats.json').read_text())
G=J['coupes']
def tab(n):
    with (D/(n+'.csv')).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def valeur(k,z,champ='sol_a_sol',cas='travees'):
    return next(r for r in tab('Confrontation') if (r['feuille'],r['zone'],r['cote'],r['profil'])==(k,z,champ,cas))
def champs(k):
    c=G[k];u,v,_,_=c['cadre'];r=J['ajustements'][0]
    if k=='T478':return 1522-u,1223.5-v,323/30,0
    assert k=='G341'
    return r['U']-u,r['V']-v,r['a']*323/3000,r['b']*323/3000
def project(k,n,z):
    u,v,a,b=champs(k)
    return u-a*n-b*(80.61-z),v-b*n+a*(80.61-z)
def repere(k,s,t):
    c=G[k];l,v,_,_=c['cadre']
    return c[s]['u_cle' if t=='cle' else 'u']-l,c[s][t]-v
def contours():
    v=Path(os.getenv('VOUTES',D.parent/'Voutes-Transept'))
    return json.loads((v/'Coupes.json').read_text())
def formatfr(x,dec=2):
    return ('%.*f'%(dec,float(x))).replace('.',',').replace('-','−')
