"""Sous les ogives • partition originale de 288 images en quatre pistes stéréo."""
from pathlib import Path
import argparse

import numpy as np
from scipy import signal

from cloitre import (
    FS, FPS, N, T, TAU, D, A, E, NOMS,
    bruit, espace, exporter, filtrer, intonation, mode, niveau,
    placer, rampe, regler, souffle, variation,
)

F, G, BEMOL, DO = 86.4, 96., 115.2, 128.
APPUIS = (18, 68, 114)
OUVERTURE = 204


def silence():
    return np.zeros((N, 2))


def ogives(rng):
    """Réflexions précoces asymétriques puis champ diffus, plus long dans le grave."""
    t = T[:round(5.4*FS)]
    ir = np.zeros((len(t), 2))
    # Distances excédentaires en mètres. Les deux oreilles ne reçoivent
    # simultanément que les premiers retours proches de l'axe.
    for distance, pan, gain in (
            (3.1, -.48, .27), (5.8, .74, .23), (8.2, -.8, .19),
            (11.3, .24, .15), (14.8, -.15, .16), (19.3, .69, .13),
            (24.8, -.4, .14), (33., .95, .08), (41.2, -.86, .057)):
        for c, sens in enumerate((-1, 1)):
            i = round((distance-.09*sens*pan)*FS/343)
            ir[i, c] += gain*np.sqrt(.5+.5*sens*pan)
    for lo, hi, rt, dose in ((35, 220, 5.31, .29), (220, 1040, 4.83, .43),
                             (1040, 3700, 3.66, .53), (3700, 11400, 2.31, .36)):
        commun = bruit(t, rng, (lo, hi))
        enveloppe = rampe(t, .023, .106)*np.exp(-6.908*t/rt)
        for c in range(2):
            part = .89 if hi < 300 else .29
            retour = (part*commun+(1-part)*bruit(t, rng, (lo, hi)))*enveloppe
            ir[:, c] += dose*retour/np.linalg.norm(retour)
    return ir


def air(rng, ir):
    """Bruit de fond de la travée, courant d’air dans les ouvertures et inspiration."""
    bus = silence()
    fond = bruit(T, rng, (46, 129))*(.81+.13*variation(T, rng, .61))
    placer(bus, fond, 0.)
    for pan in (-.92, .92):
        haleine = bruit(T, rng, (232, 699)) + .38*bruit(T, rng, (758, 2910))
        seuil = souffle(T, .03, .47, .68, 2.26)
        seuil += .64*souffle(T, 4.77, 5.98, 6.29, 7.88)
        seuil += .78*souffle(T, 8.1, 9.95, 10.51, 12.15)
        placer(bus, haleine*(.4+.5*seuil)*np.exp(.22*variation(T, rng, .4)), pan)
    for a, b, c, d, pan in ((.17,.72,.92,1.7,.36), (5.36,6.04,6.31,7.39,-.28)):
        t = T[round(a*FS):round(d*FS)]
        vent = bruit(t, rng, (268, 1944))
        vent = .14*vent + 1.54*mode(vent, 590, 168) + .94*mode(vent, 1390, 203)
        vent += .085*bruit(t, rng, (1700, 5230))
        placer(bus, vent*souffle(t,a,b,c,d), pan, a)
    return regler(espace(bus,ir,.86,.56), -35.4)


def corde(rng, t, ligne, force):
    """Frottement et changement du point de contact au tiré. Caisse résonante."""
    grave = ligne[0][1] < 100
    phi = intonation(t-t[0], rng, [(a-t[0], f) for a,f in ligne], 3.8 if grave else 9.4)
    phi += .005*bruit(t, rng, (58, 241))
    p = .86+.10*force
    # Deux directions de propagation le long de la corde. La position de
    # l'archet creuse une série d'harmoniques qui évolue sous la main.
    ecart = TAU*(.106+.019*variation(t,rng,.39))
    dent = np.arctan2(p*np.sin(phi), 1.-p*np.cos(phi))
    dent -= .39*np.arctan2(p*np.sin(phi+ecart), 1.-p*np.cos(phi+ecart))
    corps = .65*filtrer(dent, 2310 if grave else 3820, 'lowpass')
    base = .79 if grave else 1.
    for centre, largeur, gain in ((98,66,.32), (179,82,.59), (285,118,.54),
                                  (494,136,.47), (807,172,.42), (1710,446,.21)):
        corps += gain*mode(dent, centre*base, largeur)
    fibre = bruit(t, rng, (893, 5730))
    peau = .028*force+.065*np.exp(-((t-t[0]-.057)/.06)**2)
    for rep in (2.83,4.62,7.67,9.57):
        if t[0]+.07 < rep < t[-1]:
            u = (t-rep-rng.normal(.0,.061))/.082
            corps *= 1.-.38*np.exp(-u*u)
            peau += .032*np.exp(-u*u)
    return regler(corps + peau*fibre, 0.)


def archets(rng, ir):
    bus = silence()
    # Descente ré, do, si bémol, la. La dernière montée reprend les deux
    # quintes du marteau. L’écart entre les pupitres se creuse à la sixième seconde.
    parties = (
        ([(0,D/2)], (.00,.48,1.68,2.96), .00, .79),
        ([(0,D),(2.56,DO/2),(4.5,BEMOL/2)], (.04,.84,4.88,5.95), -.18, 1.),
        ([(0,A),(2.58,G),(4.53,F)], (.73,1.88,4.76,5.74), .38, .53),
        ([(0,E),(2.46,2*D),(3.33,DO),(4.5,BEMOL)], (1.43,2.74,4.87,5.91), -.42, .48),
        ([(0,A/2)], (5.37,5.96,6.47,7.93), -.13, .41),
        ([(0,D/2)], (6.41,8.57,9.56,10.96), .00, .74),
        ([(0,D)], (6.70,8.67,9.38,11.33), .26, .82),
        ([(0,A)], (6.55,7.91,9.84,11.19), -.23, .71),
        ([(0,DO),(7.6,2*D),(8.49,E),(9.64,2*D)], (6.08,7.12,9.68,11.21), -.57, .54),
        ([(0,2*F),(8.47,2*G),(9.62,2*A)], (7.14,8.59,9.61,11.27), .53, .46),
        ([(0,2*A),(8.43,4*D),(9.63,2*E),(10.39,4*D)], (7.61,8.93,10.37,11.43), -.21, .29),
    )
    for ligne,(a,b,c,d),pan,poids in parties:
        t = T[round(a*FS):round(d*FS)]
        forme = souffle(t,a,b,c,d)
        x = corde(rng,t,ligne,forme)*forme
        placer(bus,x*poids*(.97+.048*variation(t,rng,.21)),pan,a)
    return regler(espace(bus,ir,.84,.6), -22.4)


def choeur(rng, ir):
    """Bouches fermées. À la remontée, la voyelle s’éclaire sans consonne."""
    bus = silence()
    parties = (
        ([(0,A),(2.51,G),(4.58,F)], (.84,2.41,4.51,5.81), .14, .50),
        ([(0,2*D)], (1.46,3.03,4.68,5.66), -.35, .48),
        ([(0,E),(4.47,2*D)], (2.83,3.51,4.63,5.45), .50, .39),
        ([(0,D)], (6.34,8.46,9.32,10.54), -.15, .83),
        ([(0,A)], (6.64,8.34,9.41,10.77), .31, .95),
        ([(0,2*D)], (6.12,8.24,9.72,11.17), -.39, 1.),
        ([(0,2*F),(8.46,2*G),(9.6,2*A)], (7.33,8.88,9.75,10.58), .54, .83),
        ([(0,2*A),(8.45,4*D)], (7.87,9.22,9.81,10.78), -.42, .55),
    )
    for ligne,(a,b,c,d),pan,gain in parties:
        for _ in range(3):
            debut = a+rng.normal(0,.057)
            fin = d+rng.normal(0,.067)
            t = T[round(debut*FS):round(fin*FS)]
            phi = intonation(t-debut,rng,[(u-debut,f) for u,f in ligne],rng.uniform(6.,13.))
            pulse = filtrer(np.maximum(0.,np.sin(phi))**1.9,54,'highpass')
            pulse += .041*bruit(t,rng,(337,4580))
            echelle = rng.uniform(.89,1.095)
            fermee = 1.48*mode(pulse,299*echelle,114)+.88*mode(pulse,773*echelle,135)
            ouverte = 1.76*mode(pulse,609*echelle,133)+1.43*mode(pulse,1110*echelle,155)
            lueur = .09+.84*souffle(t,6.78,8.74,9.23,10.77)
            x = .25*pulse+fermee*(1.-lueur)+ouverte*lueur
            x += .97*mode(pulse,2350*echelle,256)+.43*mode(pulse,3160*echelle,288)
            x = regler(x,0.)*souffle(t,debut,b,c,fin)*gain
            x *= .92+.046*variation(t,rng,.17)
            placer(bus,x,pan+rng.uniform(-.34,.34),debut)
    return regler(espace(bus,ir,.35,1.02), -23.8)


def pierre(rng, ir):
    bus = silence()
    for frame,f,pan,gain in zip(APPUIS,(D,A,E),(-.37,.29,-.12),(.85,.76,.56)):
        t = T[:2*FS]
        peau = bruit(t,rng,(117,716))*.47*np.exp(-t/.047)
        peau += bruit(t,rng,(760,3470))*.20*np.exp(-t/.024)
        peau += bruit(t,rng,(210,1520))*.17*np.exp(-((t-.09)/.042)**2)
        for partiel,hauteur,duree in ((1.,.69,.159),(2.02,.25,.109),(4.11,.17,.101),
                                        (5.27,.13,.088),(6.81,.11,.12),(11.23,.14,.083)):
            peau += hauteur*np.sin(TAU*(f*partiel*t-.79*np.exp(-t/.017)))*np.exp(-t/duree)
        placer(bus,peau*gain*rampe(t,0,.006),pan,frame/FPS)
    traces = regler(espace(bus,ir,.52,.79), -36.9)
    bus.fill(0)
    # Grondement feutré. Le roulement est anticipé par la réponse renversée de la pierre.
    t = T[:int(3.56*FS)]
    coup = np.sin(TAU*(D/2*t-2.27*np.exp(-t/.16)))*np.exp(-t/.49)
    coup += .52*np.sin(TAU*(D*t-.76*np.exp(-t/.13)))*np.exp(-t/.48)
    coup += .18*bruit(t,rng,(51,346))*np.exp(-t/.31)
    placer(bus,coup*rampe(t,0,.032),0.,OUVERTURE/FPS)
    grave = regler(espace(bus,ir,.96,.32),-31.2)
    bus.fill(0)
    for i,f in enumerate((D,A,E)):
        t = T[:round(2.67*FS)]
        x = np.zeros_like(t)
        for k,force,tau in ((4,.67,.89),(6,.53,.69),(8.03,.33,.58),(12,.25,.52),(16.1,.13,.31)):
            partiel = np.sin(TAU*k*f*t+rng.uniform(0,TAU))*np.exp(-t/tau)
            x += force*partiel
        at = (OUVERTURE+i*14)/FPS
        placer(bus,x*rampe(t,0,.046),(-.43,.38,-.17)[i],at)
        retour = x[:FS][::-1]*souffle(t[:FS],0,.28,.964,t[FS-1])
        placer(bus,retour*.32,(.43,-.38,.17)[i],at-1.)
    reflet = regler(espace(bus,ir,.25,.83),-35.7)
    return traces+grave+reflet


def composer(cible, pistes):
    cible.mkdir(exist_ok=True,parents=True)
    fichiers = [cible/f'chevaliers-{p}.wav' for p in NOMS]
    premix = cible/'chevaliers.wav'
    if premix.exists() or (pistes and any(p.exists() for p in fichiers)):
        raise FileExistsError('Choisir un dossier de sortie neuf.')
    rng = np.random.default_rng(7130204)
    ir = ogives(rng)
    bus = [air(rng,ir),archets(rng,ir),choeur(rng,ir),pierre(rng,ir)]
    fondu = souffle(T,0.,.17,11.26,T[-1])
    for x in bus:
        x[:] = filtrer(x,26,'highpass')*fondu[:,None]
    gain = min(1.,10**(-2.7/20)/np.max(np.abs(sum(bus))))
    mix = np.zeros((N,2),dtype='i4')
    for x,fichier in zip(bus,fichiers):
        q = np.rint(x*gain*(2**23-1)).astype('i4')
        if pistes:
            exporter(fichier,q)
        mix += q
    exporter(premix,mix)
    y = mix.astype(float)/2**23
    print('Crête dBFS',round(20*np.log10(np.abs(y).max()),2))
    print('Corrélation stéréo',round(np.corrcoef(y.T)[0,1],3))
    print('Perte mono en dB',round(20*np.log10(niveau(y)/niveau(y.mean(axis=1))),2))


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('dossier',type=Path)
    cli.add_argument('--pistes',action='store_true')
    args = cli.parse_args()
    composer(args.dossier,args.pistes)
