"""Le cloître du large · 288 images. Synthèse originale en quatre pistes stéréo."""
import argparse
from pathlib import Path
import wave

import numpy as np
from scipy import signal

FS, FPS, IMAGES = 48000, 24, 288
N = IMAGES * (FS // FPS)
T = np.arange(N) / FS
TAU = 2 * np.pi
D, A, E = 72., 108., 162.
NOMS = ('air', 'archets', 'choeur', 'pierre')


def rampe(t, debut, fin):
    u = np.clip((t - debut) / (fin - debut), 0., 1.)
    return u*u*(3.-2.*u)


def souffle(t, a, b, c, d):
    return rampe(t, a, b)*rampe(t, d, c)


def niveau(x):
    return np.sqrt(np.mean(x*x))


def regler(x, db):
    return x*(10**(db/20) / max(niveau(x), 1.e-12))


def filtrer(x, bande, mode='bandpass', ordre=2):
    sos = signal.butter(ordre, bande, btype=mode, fs=FS, output='sos')
    return signal.sosfilt(sos, x, axis=0)


def mode(x, f, largeur):
    return signal.lfilter(*signal.iirpeak(f, f/largeur, fs=FS), x)


def bruit(t, rng, bande):
    return regler(filtrer(rng.standard_normal(len(t)), bande), 0.)


def variation(t, rng, pas):
    abscisses = np.arange(t[0]-pas, t[-1]+2*pas, pas)
    return np.interp(t, abscisses, rng.standard_normal(len(abscisses)))


def placer(bus, x, pan, depart=0.):
    i = round(depart * FS)
    n = min(len(x), len(bus)-i)
    if n > 0:
        bus[i:i+n] += x[:n, None]*np.sqrt([.5-.5*pan, .5+.5*pan])


def galerie(rng):
    """Échos brefs de l'allée couverte puis retour diffus depuis le préau."""
    t = T[:round(3.4*FS)]
    ir = np.zeros((len(t), 2))
    for ms, pan, energie in ((9, -.77, .34), (16, .66, .26), (32, .46, .28),
                             (51, -.23, .16), (105, -.68, .11), (147, .61, .088)):
        for c, signe in enumerate((-1, 1)):
            i = round(FS*(ms/1000-.00034*signe*pan))
            ir[i, c] += energie*np.sqrt(.5+.5*signe*pan)
    for lo, hi, rt, gain in ((48, 260, 3.35, .21), (260, 1170, 2.74, .37),
                              (1170, 4580, 2.31, .51), (4580, 10840, 1.43, .34)):
        commun = bruit(t, rng, [lo, hi])
        for c in range(2):
            proportion = .86 if hi < 300 else .23
            retour = proportion*commun + (1-proportion)*bruit(t, rng, [lo, hi])
            retour *= rampe(t, .013, .061)*np.exp(-6.908*t/rt)
            ir[:, c] += retour*gain/np.linalg.norm(retour)
    return ir


def espace(bus, ir, direct, diffus):
    y = np.zeros_like(bus)
    for c in range(2):
        entree = .7*bus[:, c] + .3*bus[:, 1-c]
        retour = signal.fftconvolve(entree, ir[:, c])[:N]
        y[:, c] = direct*bus[:, c] + diffus*retour
    return y


def air(rng):
    """La rumeur des vagues gagne les côtés à la sortie du couvert."""
    bus = np.zeros((N, 2))
    front = rampe(T, 3.8, 8.3)
    renfort = souffle(T, 5.6, 7.46, 7.65, 9.52)
    rumeur = bruit(T, rng, [49, 135])*np.exp(.19*variation(T, rng, .63))
    placer(bus, rumeur*(.75+.22*front+.27*renfort), .0)
    for c, pan in enumerate((-.93, .93)):
        vent = bruit(T, rng, [127, 533]) + .31*bruit(T, rng, [545, 1380])
        vent *= np.exp(.19*variation(T, rng, .48))
        mer = .62*bruit(T, rng, [238, 1290]) + .31*bruit(T, rng, [1240, 5100])
        mer += .066*bruit(T, rng, [4080, 10400])
        vague = .41 + .54*rampe(T, 3.7, 7.8)
        for t in (.84, 4.11, 7.38, 10.65):
            a = T-t-.19*c
            vague += .42*souffle(a, -.94, .18, .34, 1.77)
        sillage = .22*bruit(T, rng, [980, 3770])*renfort
        placer(bus, vent*(.56+.29*front)+mer*vague+sillage, pan)
    return regler(bus, -34.8)


def intonation(t, rng, ligne, vibrato):
    """Port de voix ou glissement du doigt sur la corde. La pulsation n’est pas quantifiée."""
    hz = np.full_like(t, ligne[0][1])
    for (a, f), (_, depart) in zip(ligne[1:], ligne):
        at = a+rng.normal(0,.024)
        hz += (f-depart)*rampe(t, at-.065, at+.099)
    battement = rng.uniform(4.5, 5.25) + .21*variation(t, rng, .25)
    oscillation = np.sin(TAU*np.cumsum(battement)/FS+rng.uniform(0, TAU))
    cents = (vibrato*oscillation*rampe(t, .12, .84) + rng.normal(0, 3.)
             + 2.52*variation(t, rng, .18) + .61*variation(t, rng, .008))
    freq = hz * 2.**(cents / 1200)
    return TAU*np.cumsum(freq)/FS + rng.uniform(0, TAU)


def archets(rng, ir):
    bus = np.zeros((N, 2))
    # Deux reprises du motif, du bas vers le haut. La voix médiane reprend le mi.
    parties = [
        ([(0, D)], (.12, 1.43, 8.95, 11.63), -.19, 1.),
        ([(0, A)], (1.49, 2.94, 8.83, 11.24), .38, .66),
        ([(0, E), (4.56, 2*D), (5.94, 172.8), (7.46, E), (9., 2*D)],
         (2.89, 4.09, 9.84, 11.43), -.48, .60),
        ([(0, D/2)], (4.99, 7.67, 9.49, 11.42), .0, .63),
        ([(0, D)], (5.93, 7.98, 9.45, 11.26), .21, .53),
        ([(0, 192.), (7.47, 2*A)], (5.42, 7.4, 9.44, 11.04), .56, .41),
    ]
    for ligne, bornes, pan, poids in parties:
        a,b,c,d = bornes
        t = T[round(a*FS):round(d*FS)]
        phi = intonation(t-a, rng, [(u-a,f) for u,f in ligne], 4. if ligne[0][1]<=A else 10.)
        phi += .0035*bruit(t, rng, [51, 347])
        # Excitation de corde frottée, puis résonances de la caisse.
        dent = np.arctan2(.952*np.sin(phi), 1-.952*np.cos(phi))
        corps = .57*filtrer(dent, 2740, 'lowpass')
        for centre, largeur, gain in ((114,65,.38),(212,65,.72),(430,118,.69),
                                      (687,176,.44),(1102,406,.35),(1880,390,.15)):
            corps += gain*mode(dent, centre, largeur)
        fibre = bruit(t, rng, [1500, 6170])
        corps += .016*fibre
        pression = .65+.47*rampe(t, 4.04, 8.74)+.05*variation(t, rng, .31)
        for u in (a, 2.97, 5.72, 7.39, 8.95):
            if a < u < a+.32 or u < a:
                continue
            dt = t-u-rng.normal(0,.068)
            pression *= 1-.37*np.exp(-(dt/.075)**2)
            corps += .06*fibre*np.exp(-(dt/.062)**2)
        x = regler(corps, 0.)*pression*souffle(t,a,b,c,d)
        placer(bus, poids*x, pan, a)
    return regler(espace(bus,ir,.86,.58), -22.7)


def choeur(rng, ir):
    bus = np.zeros((N,2))
    # Une tenue ouverte sur les quintes. Le mi aigu rejoint le ré à la levée du voile.
    for ligne, debut, fin, pan, gain in (
        ([(0, A)], 3.51, 10.69, -.36, .81),
        ([(0, 2*D)], 4.22, 11.34, .23, 1.),
        ([(0, 172.8), (7.53, E), (9., 180.)], 5.06, 10.66, -.16, .81),
        ([(0, 2*A)], 5.46, 11.14, .53, .87),
        ([(0, 2*D), (7.5, 2*E), (9., 2*D)], 6.23, 10.7, -.52, .54),
    ):
        for _ in range(4):
            a = debut + rng.normal(0, .102)
            d = fin + rng.normal(0, .115)
            t = T[round(a*FS):round(d*FS)]
            phi = intonation(t-a, rng, [(u-a,f) for u,f in ligne], rng.uniform(7,14))
            # Pulsation glottale continue. Un peu d’air subsiste entre les voyelles.
            impulsion = np.maximum(0., np.sin(phi))**1.8
            x = filtrer(impulsion, 63, 'highpass') + .033*bruit(t,rng,[407,4220])
            forme = rng.uniform(.932, 1.065)
            ferme = 1.82*mode(x, 318*forme, 118) + .98*mode(x, 843*forme, 164)
            ouvert = 1.78*mode(x, 628*forme, 135) + 1.25*mode(x, 1031*forme, 156)
            couleur = .16 + .73*souffle(t,6.57,8.91,9.13,10.49)
            voix = .29*x + ferme*(1-couleur) + ouvert*couleur
            voix += .78*mode(x, 2390*forme, 321) + .54*mode(x, 2860*forme, 297)
            tenue = souffle(t,a,8.49+rng.uniform(-.4,.41),9.35,d)
            tenue *= .89+.055*variation(t,rng,.15)
            placer(bus, regler(voix,0.)*gain*tenue, pan+rng.uniform(-.37,.37), a)
    return regler(espace(bus,ir,.32,.93), -23.4)


def pierre(rng, ir):
    bus = np.zeros((N,2))
    # Empreintes sourdes sur les dalles, répétant les intervalles du marteau.
    for a, note, pan in ((.5, D, -.32), (1.917, A, .21), (3.333, E, -.24)):
        t = T[:FS]
        pas = .49*bruit(t,rng,[112,574])*np.exp(-t/.051)
        pas += .21*bruit(t,rng,[770,3360])*np.exp(-t/.023)
        pas += .08*bruit(t,rng,[1160,4840])*np.exp(-((t-.095)/.044)**2)
        pas += .46*np.sin(TAU*(note*t-.61*np.exp(-t/.023)))*np.exp(-t/.109)
        pas += .22*np.sin(TAU*4*note*t)*np.exp(-t/.141)
        placer(bus, pas*rampe(t,0,.005), pan, a)
    pas = regler(espace(bus,ir,.47,.72), -39.5)
    bus.fill(0.)
    # La mémoire de la cloche finale. Le bronze apparaît dans le souffle à 9 s.
    t = T[:3*FS]
    for multiple, gain, duree in ((1,.36,1.28),(2,.99,1.45),(4,.82,1.31),
                                  (4.8,.39,1.04),(6,.51,.98),(8,.91,.88),
                                  (12,.19,.62),(16.1,.13,.43),(21.65,.12,.31)):
        phase = rng.random()*TAU
        for signe in (-1.,1.):
            f = D*multiple + signe*(.21+.04*multiple)
            partiel = np.sin(TAU*f*t+phase+signe*.33)*np.exp(-t/duree)
            placer(bus, gain*partiel*rampe(t,0,.017), signe*.31, 9.)
    cloche = regler(espace(bus,ir,.34,.83), -34.)
    # L’attaque grave s’élargit en un froissement de métal puis cède dès l’envol.
    t = T[:round(FS*2.5)]
    seuil = np.sin(TAU*(D*.5*t-2.75*np.exp(-t/.15)))*np.exp(-t/.54)
    seuil += .21*bruit(t,rng,[63,256])*np.exp(-t/.27)
    appui = np.zeros_like(bus)
    placer(appui, seuil*rampe(t,0,.026), .0, 7.5)
    return pas+cloche+regler(appui,-32.8)


def exporter(cible, q):
    if q.shape!=(N,2) or np.max(np.abs(q))>=2**23:
        raise ValueError("Format audio ou crête incorrects.")
    octets = np.ascontiguousarray(q, dtype='<i4').view('u1').reshape(-1,4)[:,:3]
    with wave.open(str(cible),'wb') as f:
        f.setparams((2,3,FS,N,'NONE','not compressed'))
        f.writeframes(octets.tobytes())


def composer(dossier, pistes=False):
    dossier.mkdir(exist_ok=True,parents=True)
    prefixe = dossier/'cloitre.wav'
    if prefixe.exists() or (pistes and any((dossier/f'cloitre-{k}.wav').exists() for k in NOMS)):
        raise FileExistsError("Utiliser un dossier de sortie neuf.")
    rng = np.random.default_rng(139708)
    ir = galerie(rng)
    fondu = souffle(T, 0., .31, 11.19, T[-1])
    bus = [air(rng), archets(rng,ir), choeur(rng,ir), pierre(rng,ir)]
    for x in bus:
        x[:] = filtrer(x, 26, 'highpass') * fondu[:,None]
    gain = min(1., 10**(-2.7/20)/np.abs(sum(bus)).max())
    mix = np.zeros((N,2),dtype='i4')
    for nom, x in zip(NOMS,bus):
        q = np.rint(x*gain*(2**23-1)).astype('i4')
        if pistes:
            exporter(dossier/f'cloitre-{nom}.wav',q)
        mix += q
    exporter(prefixe,mix)
    print('Crête en dBFS',round(20*np.log10(np.abs(mix).max()/2**23),2))
    print('Corrélation stéréo',round(np.corrcoef(mix.T)[0,1],3))


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('dossier', type=Path)
    p.add_argument('--pistes', action='store_true')
    a = p.parse_args()
    composer(a.dossier, a.pistes)
