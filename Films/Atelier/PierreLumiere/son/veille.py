"""La Veille · Vue nocturne de la Merveille, douze secondes à 24 images par seconde.

Exécuter « python3 veille.py destination --pistes » près de cloitre.py.
Synthèse déterministe avec NumPy et SciPy. Les quatre pistes stéréo à gain
unitaire restituent exactement le prémix PCM 24 bits, 48 kHz.
"""
import argparse
from pathlib import Path

import numpy as np

from cloitre import (
    FS, FPS, N, T, TAU, D, A, E, bruit, espace, exporter, filtrer,
    intonation, mode, placer, rampe, regler, souffle, variation,
)

F, G, SI_BEMOL = 86.4, 96., 115.2
CORDE, VOIX, LUEUR, CLOCHE = np.array([36, 84, 204, 224])/FPS
NOMS = ('ressac', 'cordes', 'choeur', 'bronze')


def vide():
    return np.zeros((N, 2))


def baie(rng):
    """Réponses du rocher et des façades au-dessus de l'eau, puis diffusion."""
    t = T[:int(5.5*FS)]
    ir = np.zeros((len(t), 2))
    # Les premiers rebonds remontent des rochers et des terrasses décalées.
    for dl, pan, e in ((8.3, -.49, .15), (18.9, .33, .22), (33., -.24, .17),
                       (53.4, .73, .11), (81.1, -.78, .08), (119.5, .13, .055)):
        for c, cote in enumerate((-1, 1)):
            n = round(FS*(dl-.088*cote*pan)/343)
            ir[n, c] += e*np.sqrt(.5+.5*pan*cote)
    for grave, aigu, rt, force in ((43, 227, 5.4, .41), (227, 1080, 4.75, .51),
                                   (1080, 3330, 3.9, .52), (3330, 9700, 2.08, .32)):
        commun = bruit(t, rng, (grave, aigu))
        forme = rampe(t, .049, .168)*np.exp(-6.908*t/rt)
        for c in (0, 1):
            p = .90 if aigu < 300 else .36
            retour = forme*(p*commun+(1.-p)*bruit(t, rng, (grave, aigu)))
            ir[:, c] += force*retour/np.linalg.norm(retour)
    return ir


def rivage(rng):
    """Vagues étagées, retour de la lame et petits éclats de l'écume."""
    x = vide()
    vent = bruit(T, rng, (68, 266))*np.exp(.23*variation(T, rng, .79))
    placer(x, .5*vent, 0.)
    for cote in (-1., 1.):
        horizon = bruit(T, rng, (189, 811))+.18*bruit(T, rng, (682, 2680))
        placer(x, .42*horizon*np.exp(.13*variation(T, rng, .57)), .83*cote)
    for i, (a, gain, pan) in enumerate(((.48,1.,-.45), (2.95,.77,.4),
                                         (5.14,.57,-.36), (8.02,.66,.43),
                                         (10.49,.83,-.14))):
        t = T-a
        pas = 1.+.14*np.sin(i)
        monte = souffle(t,-.82*pas,-.01,.15,.91*pas)
        roule = souffle(t,-.13,.31,.58,1.81*pas)
        fuit = souffle(t,.24,.84,1.1,2.38*pas)
        front = bruit(T,rng,(42,165))+.6*bruit(T,rng,(139,628))
        plage = bruit(T,rng,(220,1490))+.35*bruit(T,rng,(1200,5730))
        eau = bruit(T,rng,(697,3560))+.42*bruit(T,rng,(3710,10210))
        placer(x,gain*front*monte,pan*.39)
        placer(x,.83*gain*plage*roule*np.exp(.12*variation(T,rng,.091)),pan)
        placer(x,.49*gain*eau*fuit*np.exp(.19*variation(T,rng,.057)),-pan)
        # De très courtes résonances à fréquences dispersées dans chaque reflux.
        for _ in range(130):
            debut = a+rng.uniform(.23,1.69)
            u = T[:int(.055*FS)]
            f = np.exp(rng.uniform(np.log(715),np.log(5300)))
            e = np.exp(-u/rng.uniform(.002,.014))*rampe(u,0,.0009)
            touche = e*np.sin(TAU*f*(u+u*u*rng.uniform(1.,5.)))
            placer(x,touche*rng.uniform(.04,.28)*gain,rng.uniform(-.92,.92),debut)
    # Une échancrure dans le vent pendant la tenue du chœur.
    x *= (1.-.57*souffle(T,2.35,5.49,9.2,11.03))[:, None]
    return regler(x,-30.3)


def archet(rng, ir):
    """Pédale grave de ré. Sous la montée des voix, si bémol et la se répondent."""
    cordes = vide()
    for ligne, (a,b,c,d), ajout, pan in (
            ([(0,D)], (CORDE,3.53,9.45,11.46), .97, -.19),
            ([(0,A),(5.49,SI_BEMOL),(7.51,A)], (2.39,4.01,9.54,11.02), .61, .32),
            ([(0,E),(4.68,2*F),(6.33,2*G),(7.5,E),(8.51,2*D)], (3.19,4.48,9.55,11.18), .61, -.41),
            ([(0,D),(5.48,SI_BEMOL/2),(7.47,A/2),(8.49,D)], (4.12,5.37,9.34,10.76), .77, .21),
            ([(0,2*D),(6.37,2*G),(7.5,2*A)], (5.14,6.79,9.55,11.25), .38, .52),
            ([(0,A),(8.47,2*D)], (7.11,8.44,9.39,10.98), .47, -.25)):
        t = T[round(a*FS):round(d*FS)]
        force = souffle(t,a,b,c,d)
        phi = intonation(t-a,rng,[(u-a,f) for u,f in ligne],4. if ligne[0][1]<100 else 9.)
        phi += .0031*bruit(t,rng,(63,308))
        p = .79+.12*force+.039*rampe(t,6.74,LUEUR)
        dent = np.arctan2(p*np.sin(phi),1.-p*np.cos(phi))
        corps = .41*filtrer(dent,2260,'lowpass')
        for centre,largeur,gain in ((108,71,.37),(193,77,.71),(401,137,.52),
                                     (636,155,.42),(1078,378,.36),(1710,405,.15)):
            corps += gain*mode(dent,centre,largeur)
        crin = bruit(t,rng,(1340,6140))
        pression = .66+.42*rampe(t,4.82,8.51)+.038*variation(t,rng,.29)
        for point in (a,5.53,7.43,9.57):
            if a <= point <= d:
                friction = np.exp(-((t-point-rng.normal(0,.081))/.083)**2)
                pression *= 1.-.31*friction
                corps += .034*crin*friction
        placer(cordes,regler(corps+.014*crin,0.)*pression*force*ajout,pan,a)
    # Le soubassement entre sous la corde, sans attaque percussive.
    basse = vide()
    for f,a,b,c,d,gain in ((D/2,2.03,4.11,5.07,6.34,.6),
                            (SI_BEMOL/2,5.09,5.88,6.88,7.83,.47),
                            (A/2,6.98,7.67,7.97,8.79,.53),
                            (D/2,7.91,8.68,9.61,11.23,1.)):
        phi = TAU*f*T+.034*np.sin(TAU*T*.63)
        corps = np.sin(phi)+.41*np.sin(2*phi+.87)+.23*np.sin(3*phi-.34)
        placer(basse,corps*souffle(T,a,b,c,d)*gain,0.)
    return regler(espace(cordes,ir,.84,.67),-23.4)+regler(basse,-28.8)


def voix(rng, ir):
    """Cinq pupitres en canon. Le mi rejoint le ré, laissant la quinte à nu."""
    x = vide()
    for ligne, a,b,c,d,pan,poids in (
            ([(0,D)], VOIX,5.83,9.01,10.39,-.15,.84),
            ([(0,A),(5.52,SI_BEMOL),(7.45,A)], 4.11,6.41,9.29,10.84,.25,.88),
            ([(0,2*D)], 4.55,6.93,9.54,10.97,-.34,.94),
            ([(0,2*F),(6.34,2*G),(7.5,2*A)], 5.19,7.92,9.51,10.94,.41,.83),
            ([(0,2*A),(7.52,2*E),(8.51,4*D)], 6.45,8.53,9.13,10.51,-.52,.47)):
        for _ in range(4):
            debut, fin = a+rng.uniform(0,.149),d+rng.normal(0,.083)
            t = T[round(debut*FS):round(fin*FS)]
            phi = intonation(t-debut,rng,[(u-debut,f) for u,f in ligne],rng.uniform(6.,13.))
            pulse = filtrer(np.maximum(0,np.sin(phi))**1.79,55,'highpass')
            pulse += .026*bruit(t,rng,(460,3900))
            e = rng.uniform(.925,1.075)
            o = 2.12*mode(pulse,344*e,101)+1.08*mode(pulse,787*e,137)
            ah = 1.73*mode(pulse,644*e,126)+1.33*mode(pulse,1100*e,154)
            ouverture = .097+.79*souffle(t,6.61,8.68,9.34,10.62)
            voix = .26*pulse+o*(1.-ouverture)+ah*ouverture
            voix += .78*mode(pulse,2290*e,271)+.58*mode(pulse,2984*e,303)
            forme = souffle(t,debut,b,c,fin)*(.81+.047*variation(t,rng,.17))
            placer(x,regler(voix,0.)*forme*poids,pan+rng.uniform(-.33,.33),debut)
    return regler(espace(x,ir,.37,1.11),-22.65)


def bronze(rng, ir):
    """Résonance du marteau de pierre. Les partiels aigus précèdent la cloche."""
    x = vide()
    for i,f in enumerate((D,A,E)):
        t = T[:round(3.14*FS)]
        y = np.zeros_like(t)
        for mult,force,tau in ((2.,.58,1.12),(4.,.62,.91),(6.01,.37,.83),
                               (8.,.31,.72),(12.11,.26,.49),(17.3,.09,.39)):
            y += force*np.sin(TAU*mult*f*t+rng.uniform(0,TAU))*np.exp(-t/tau)
        placer(x,y*souffle(t,0,.17,2.74,3.11),(-.6,.5,-.22)[i],3.03+1.49*i)
    eclats = regler(espace(x,ir,.24,.84),-38.1)
    x.fill(0.)
    t = T[:int(2.68*FS)]
    for k,volume,tau in ((1.,.52,1.09),(2.,.94,1.52),(2.4,.28,1.04),(3.,.34,1.19),
                         (4.,.72,1.32),(6.,.57,1.04),(8.,.65,.89),(12.11,.19,.56),(17.4,.09,.32)):
        phase = rng.uniform(0,TAU)
        for s in (-1.,1.):
            f = k*D+s*(.153+.043*k)
            corps = np.sin(TAU*f*t+phase+s*.24)*np.exp(-t/tau)
            placer(x,corps*volume*rampe(t,0,.042),s*.32,CLOCHE)
    return eclats+regler(espace(x,ir,.29,.92),-33.8)


def composer(dossier, pistes):
    dossier.mkdir(parents=True,exist_ok=True)
    premix = dossier/'veille.wav'
    noms = [dossier/f'veille-{nom}.wav' for nom in NOMS]
    if premix.exists() or (pistes and any(n.exists() for n in noms)):
        raise FileExistsError('Utiliser un dossier de sortie neuf.')
    rng = np.random.default_rng(177089)
    ir = baie(rng)
    bus = [rivage(rng), archet(rng,ir), voix(rng,ir), bronze(rng,ir)]
    for i,x in enumerate(bus):
        depart = (0.,CORDE,VOIX,3.03)[i]
        x[:] = filtrer(x,25,'highpass')*souffle(T,depart,depart+.19,11.22,T[-1])[:,None]
    gain = min(1.,10**(-2.7/20)/np.max(np.abs(sum(bus))))
    mix = np.zeros((N,2),dtype='i4')
    for x,nom in zip(bus,noms):
        q = np.rint(x*gain*(2**23-1)).astype('i4')
        if pistes:
            exporter(nom,q)
        mix += q
    exporter(premix,mix)
    print('Crête dBFS',round(20*np.log10(np.abs(mix).max()/2**23),2))
    print('Corrélation stéréo',round(np.corrcoef(mix.T)[0,1],3))


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('dossier',type=Path)
    cli.add_argument('--pistes',action='store_true')
    a = cli.parse_args()
    composer(a.dossier,a.pistes)
