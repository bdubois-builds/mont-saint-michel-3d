"""Montage des ambiances et mixage stéréo des films du Mont-Saint-Michel.

Utilisation : python3 son_films.py /chemin/vers/Audio
Produit le ressac, les sons du village, la cloche et les passages d’air de la version ouverte.
Tous les bruitages sont synthétisés ici à partir de modèles et d'une graine fixe.
"""
from pathlib import Path
import json
import math
import subprocess
import sys
import numpy as np

RATE = 48_000
RNG = np.random.default_rng(47621)
TAU = np.pi * 2


def duration_axis(seconds):
    return np.arange(round(seconds * RATE)) / RATE


def edge(x):
    x = np.clip(x, 0, 1)
    return x*x*(3-2*x)


def passage(t, start, stop, in_time=.5, out_time=.75):
    return edge((t-start)/in_time) * edge((stop-t)/out_time)


def human_curve(t, interval, low, high):
    knots = np.arange(-interval, t[-1] + 2*interval, interval)
    values = RNG.uniform(low,high,len(knots))
    return np.interp(t, knots, values)


def filtered(wave, curve):
    freq = np.fft.rfftfreq(len(wave), 1/RATE)
    filt = np.interp(np.log2(np.maximum(freq,1.)),np.log2(np.maximum(np.asarray(curve)[:,0],1.)),np.asarray(curve)[:,1])
    result = np.fft.irfft(np.fft.rfft(wave) * filt, n=len(wave))
    return (result / max(np.std(result),1e-8)).astype(np.float32)


def air(seconds, curve):
    return filtered(RNG.standard_normal(round(seconds*RATE)), curve)


WIND = [(1,0),(34,0),(75,.2),(180,.6),(330,.65),(720,.34),(1700,.13),(5500,.018),(10500,0)]
STONE = [(1,0),(90,.15),(185,.73),(470,1),(750,.58),(1550,.49),(3700,.25),(7200,.1),(11500,0)]
GRAIN = [(1,0),(630,0),(1210,.25),(2200,.67),(4000,1),(6900,.57),(11000,.18),(16300,0)]
WASH = [(1,0),(55,0),(200,.65),(480,.80),(1000,.78),(2200,.66),(4600,.40),(8800,.13),(14000,.015),(19000,0)]
DARK = [(1,0),(26,0),(60,.35),(115,1),(240,.58),(510,.23),(1350,.095),(4000,0)]
CLOTH = [(1,0),(145,0),(400,.15),(890,.85),(1700,.96),(3200,.62),(6100,.13),(12000,0)]


class Timeline:
    def __init__(self, dur):
        self.data=np.zeros((round(dur*RATE),2),np.float32)

    def add(self, moment, signal, level=1,pan=0):
        first=round(moment*RATE)
        if first<0:
            signal=signal[-first:]
            first=0
        count=min(len(signal),len(self.data)-first)
        if count<=0:
            return
        signal=signal[:count]
        angle=(np.clip(pan,-1,1)+1)*np.pi/4
        self.data[first:first+count,0]+=signal*(level*np.cos(angle))
        self.data[first:first+count,1]+=signal*(level*np.sin(angle))


def tone(f, t, phase=0):
    return np.sin(TAU*f*t+phase)


def wave_lap(dur, size):
    t=duration_axis(dur)
    # The splash opens first, filters toward low frequencies, then runs off the sand.
    advance=edge(t/(dur*.27))*np.exp(-2.2*np.maximum(t-dur*.31,0)/(dur*.67))
    runoff=edge((t-dur*.33)/(dur*.22))*edge((dur-t)/(dur*.28))
    foamy=air(dur,WASH)*advance*human_curve(t,.09,.62,1.15)
    deep=air(dur,DARK)*runoff*human_curve(t,.2,.42,.98)
    hiss=air(dur,GRAIN)*advance*edge((t-.12)/.19)*np.exp(-1.45*t/dur)
    return ((.55*foamy+.35*deep+.16*hiss)*size*passage(t,0,dur,.12,.56)).astype(np.float32)


def bell(midi, seconds, intensity, distance=.8):
    t=duration_axis(seconds)
    f=440*2**((midi-69)/12)
    signal=np.zeros_like(t)
    # A bronze bell combines distinct partial pitches, beating and different decays.
    for ratio,amplitude,decay in [(0.502,.62,5.6),(1,1.,5.05),(1.193,.38,3.4),(1.505,.54,2.9),(2.006,.64,2.8),(2.744,.17,1.45),(3.012,.18,1.85),(4.12,.085,.68),(5.34,.042,.49)]:
        f1=f*ratio
        signal+=amplitude*np.exp(-t/decay)*(.64*tone(f1,t)+.36*tone(f1*1.0008,t,.4))
    return (signal*passage(t,0,seconds,.027+.025*distance,1.4)*intensity).astype(np.float32)


def gull(length, root, kind):
    t=duration_axis(length); u=t/length
    if kind==1:
        pitch=np.interp(u,[0,.17,.27,.65,1],[.71,1.07,1,.9,.53])
    else:
        pitch=np.interp(u,[0,.22,.53,.84,1],[.83,.97,1.015,.63,.52])
    inst=root*pitch*(1+.006*tone(36,t)+.0015*tone(61,t))
    phase=np.cumsum(inst)*TAU/RATE
    return (passage(t,0,length,.070,.13)*np.exp(-.48*u)*(.58*np.sin(phase)+.32*np.sin(phase*2+.23)+.085*np.sin(phase*3))*.68).astype(np.float32)


def foot(surface, weight):
    dur=.57*RNG.uniform(.9,1.11)
    t=duration_axis(dur)
    # The heel and sole produce separate transients. Surface grit follows the toe.
    pressure=RNG.uniform(.97,1.08)
    heel=.40*np.exp(-t/(.038*pressure))*np.sin(TAU*(67*t+5.5*(1-np.exp(-t/.038))))
    heel+=.25*air(dur,STONE)*np.exp(-t/.026)
    toe_time=RNG.uniform(.087,.15)
    tt=np.maximum(0,t-toe_time)
    sole=edge((t-toe_time)/.010)*np.exp(-tt/.062)*(.32*air(dur,STONE)+.17*np.sin(TAU*(103*tt+1.8*(1-np.exp(-tt/.065)))))
    if surface=='cobbles':
        grit=.13
        damp=.075*air(dur,WASH)*np.exp(-tt/.066)*edge((t-toe_time)/.012)
    else:
        grit=.065
        damp=0.
    sliding=air(dur,GRAIN)*grit*np.exp(-tt/.098)*edge((t-toe_time)/.023)*human_curve(t,.014,.03,1.35)
    signal=(heel+sole+sliding+damp)*passage(t,0,dur,.0028,.035)
    return (signal*weight).astype(np.float32)


def cloth(dur):
    t=duration_axis(dur)
    return (air(dur,CLOTH)*passage(t,0,dur,.06,.13)*human_curve(t,.015,.13,.8)).astype(np.float32)


def add_direct_and_room(timeline, taps, when, wave, gain, pan, send):
    timeline.add(when,wave,gain,pan)
    taps.add(when,wave,send*gain,pan*.55)


def room_response(rt,side,mode):
    # Scattering from floor, side walls and ceiling followed by a diffuse tail.
    dur=rt*1.35
    t=duration_axis(dur)
    if mode=='nave':
        delays=[.043,.062,.084,.103,.140,.168,.224,.291]
        bands=[(DARK,1.07,.66),(STONE,.94,1.0),(GRAIN,.58,.40)]
    elif mode=='crypt':
        delays=[.016,.025,.036,.051,.069,.089,.121,.156]
        bands=[(DARK,1.13,.85),(STONE,.74,.86),(GRAIN,.38,.16)]
    else:
        delays=[.019,.035,.049,.077,.10,.119]
        bands=[(DARK,1.,.55),(STONE,.87,.84),(GRAIN,.56,.33)]
    late=np.zeros(len(t),np.float32)
    for band,factor,amp in bands:
        late+=air(dur,band)*amp*np.exp(-6.9078*t/(rt*factor))
    late*=edge((t-delays[0]*1.2)/(.07 if mode=='nave' else .035))
    late*=.84/(np.sqrt(np.sum(late*late))+1e-12)
    for n,delay in enumerate(delays):
        frame=round((delay*(1+side*.095)+RNG.uniform(-.001,.001))*RATE)
        attenuation=.59*np.exp(-.19*n)*(-1 if n%3==1 else 1)
        # Scattering broadens individual reflections and softens high frequencies.
        width=round((.00035+n*.00004)*RATE)
        weights=np.exp(-np.arange(width)/max(width/5,1))
        late[frame:frame+width]+=attenuation*weights/weights.sum()
    return late


def convolve_room(timeline,send,interval,rt,mode):
    start,stop=interval
    first=round(start*RATE);last=min(len(timeline.data),round(stop*RATE))
    ss=send.data[first:last]
    if len(ss)==0:return
    mono=ss.mean(axis=1)
    block=2**17
    for ch in range(2):
        ir=room_response(rt,ch,mode)
        n_fft=1 << (block+len(ir)-2).bit_length()
        spectrum=np.fft.rfft(ir,n_fft)
        for offset in range(0,len(mono),block):
            src=.86*mono[offset:offset+block]+.14*ss[offset:offset+block,ch]
            if not np.any(src):continue
            wet=np.fft.irfft(np.fft.rfft(src,n_fft)*spectrum,n_fft)
            idx=first+offset
            count=min(len(src)+len(ir)-1,len(timeline.data)-idx)
            timeline.data[idx:idx+count,ch]+=wet[:count].astype(np.float32)


def ambi(tl,start,length,curve,amp,pan,fade_in,fade_out,mod):
    t=duration_axis(length)
    shape=human_curve(t,mod,.53,1.06)
    data=air(length,curve)*passage(t,0,length,fade_in,fade_out)*shape
    tl.add(start,data,amp,pan)


def documentary():
    f=Timeline(84)
    # Tidal flats, a modest surf with air at visitor height.
    ambi(f,0,13.2,WIND,.060,-.48,.6,3,2.7)
    ambi(f,.1,12.9,WIND,.053,.57,.9,2.8,2.1)
    for when,length,amt,pan in [(0.0,3.3,.066,-.39),(1.8,3.65,.055,.22),(4.77,3.70,.078,-.21),(7.48,3.42,.067,.36),(9.3,2.95,.036,-.30)]:
        f.add(when,wave_lap(length,amt),1,pan)
    for when,pitch,dur,pos in [(2.3,935,.48,-.67),(2.96,974,.43,-.64),(5.79,709,.54,.54),(6.56,748,.39,.61),(16.24,886,.41,-.61)]:
        f.add(when,gull(dur,pitch,1),.019 if when<7 else .005,pos)
    f.add(3.35,bell(57,8.2,.009),1,-.20)
    f.add(10.4,bell(50,6.8,.005),1,.16)
    # The street is sheltered. A little wind, distant surf and surface runoff remain.
    ambi(f,8.8,17,WIND,.021,-.72,2,3.2,2.2)
    ambi(f,9.1,16.3,STONE,.007,.7,1.7,2.5,1.9)
    ambi(f,10.9,12,WASH,.011,.67,1.8,1.8,1.1)
    alcove=Timeline(84)
    for section in [
        (9.43,10,.94,'cobbles',.155,.32),
        (22.5,13,.92,'stair',.185,.70),
    ]:
        when,count,pace,surface,level,send=section
        for n in range(count):
            pan=(-1 if n%2 else 1)*RNG.uniform(.05,.26)
            foot_amp=level*RNG.uniform(.76,1.08)
            if when<11:foot_amp*=.76
            add_direct_and_room(f,alcove,when,foot(surface,1),foot_amp,pan,send)
            if n%2:
                f.add(when-.20,cloth(.27),.006,pan*.5)
            when+=pace*RNG.uniform(.83,1.13)
    convolve_room(f,alcove,(9.,37),1.12,'street')
    # The listener enters the nave: a fading exterior, longer stone reflections.
    ambi(f,21.5,17.4,DARK,.017,-.47,2.,2.8,1.5)
    ambi(f,22.8,16,WIND,.011,.58,1.9,2.7,1.65)
    ambi(f,34.2,32.9,DARK,.025,-.48,2.3,1.7,3.8)
    ambi(f,34.5,32.3,DARK,.022,.56,2.1,2.4,3.1)
    ambi(f,35.8,15,WIND,.007,-.61,1.4,6.4,2)
    nave=Timeline(84)
    when=36.85
    for n in range(10):
        pan=(-1 if n%2==0 else 1)*RNG.uniform(.07,.22)
        g=.168*RNG.uniform(.81,1.15)*(1 if n<7 else .80)
        add_direct_and_room(f,nave,when,foot('nave',1),g,pan,1.7)
        when+=RNG.uniform(.95,1.31)
    f.add(51.4,cloth(.48),.013,.06)
    # Faint wooden settling creak off axis, heard in the silence of the chancel.
    t=duration_axis(.21)
    creak=passage(t,0,.21,.048,.115)*(.6*air(.21,STONE)+.45*tone(345,t)*tone(17,t))
    add_direct_and_room(f,nave,57.3,creak,.017,-.65,1.8)
    convolve_room(f,nave,(35,62),4.0,'nave')
    # The crypt has damped low ambient sound and shorter reflections.
    ambi(f,64.56,19.44,DARK,.031,-.56,.48,2.2,3.1)
    ambi(f,64.63,19.37,DARK,.028,.62,.54,2.4,2.5)
    ambi(f,65.6,15.5,WIND,.0055,-.24,2.25,2.75,1.5)
    crypt=Timeline(84)
    for when,pan,amt in [(66.04,-.13,.137),(67.15,.23,.110),(69.63,-.21,.095),(73.04,.11,.060)]:
        add_direct_and_room(f,crypt,when,foot('crypt',1),amt,pan,.83)
    for when,pan in [(71.31,.54),(76.5,-.39)]:
        t=duration_axis(.16)
        drop=passage(t,0,.16,.002,.06)*np.exp(-t/.025)*np.sin(TAU*(1030*t+4.0*(1-np.exp(-t/.008))))
        add_direct_and_room(f,crypt,when,drop,.014,pan,.92)
    convolve_room(f,crypt,(65,79),1.51,'crypt')
    fade=duration_axis(84)
    f.data*=passage(fade,0,84,.24,1.25)[:,None]
    return f.data


def pass_air(f, center, length, level, pan):
    t=duration_axis(length)
    u=t/length
    swell=np.exp(-((u-.54)/.19)**2)
    high=air(length,WASH)*swell
    bottom=air(length,DARK)*np.exp(-((u-.63)/.22)**2)
    # Two spatially offset passes preserve mono compatibility.
    f.add(center-.54*length,(.52*high+.59*bottom)*passage(t,0,length,.15,.28),level,pan)
    f.add(center-.47*length,(.60*high+.43*bottom)*passage(t,0,length,.2,.28),.60*level,-pan)


def stage_music(signal,t):
    """Seat the organ pedal centrally and shape the score across the two doorways."""
    mid=.5*(signal[:,0]+signal[:,1])
    side=.5*(signal[:,0]-signal[:,1])
    freq=np.fft.rfftfreq(len(side),1/RATE)
    lowpass=1/(1+(freq/135)**4)
    bass_side=np.fft.irfft(np.fft.rfft(side)*lowpass,n=len(side)).astype(np.float32)
    side=.84*side-.50*bass_side
    signal[:,0]=mid+side
    signal[:,1]=mid-side
    knots=[0,2,8,14,19,27.9,30.2,35.8,37.8,42.2,44.8,48,53,55.3,57,59.9]
    level_db=[-.8,-.6,-.1,.3,.55,.5,-2.05,-1.70,-.85,-.70,1.48,1.12,1.10,1.88,1.15,-.50]
    map_idx=np.clip(np.searchsorted(knots,t,side="right")-1,0,len(knots)-2)
    a=np.array(knots)[map_idx];b=np.array(knots)[map_idx+1]
    weights=edge((t-a)/(b-a))
    exposure=np.asarray(level_db)[map_idx]*(1-weights)+np.asarray(level_db)[map_idx+1]*weights
    signal*=np.power(10.,exposure/20)[:,None]
    return signal


def epic_wind():
    f=Timeline(60)
    ambi(f,0,14.9,WIND,.024,-.67,.5,1.8,2.8)
    ambi(f,.31,14.85,WIND,.022,.64,.65,1.6,2.3)
    for when,length,level,pan in [(14.4,2.6,.092,-.65),(19.89,1.7,.078,.64),(22.7,1.18,.063,-.59),(25.1,.93,.070,.52),(27.3,1.12,.069,-.67),(29.12,1.03,.083,.47),(36.9,1.20,.076,-.53),(39.9,.81,.060,.73),(43.6,1.50,.086,-.58),(53.3,2.7,.041,.20)]:
        pass_air(f,when,length,level,pan)
    for s,length,pan in [(29,8,-.29),(37,7,.37)]:
        ambi(f,s,length,DARK,.011,pan,.46,.70,1.18)
    f.add(44.02,bell(38,9.8,.020),1,-.28)
    return f.data


def ffmpeg(args, input_data=None):
    return subprocess.run(['ffmpeg','-hide_banner','-nostdin','-y',*args],input=input_data,
                          capture_output=True,check=True)


def save_float(path,signal):
    ffmpeg(['-f','f32le','-ar',str(RATE),'-ac','2','-i','pipe:0','-c:a','pcm_f32le',str(path)],signal.astype('<f4',copy=False).tobytes())


def measure(path):
    r=ffmpeg(['-i',str(path),'-af','loudnorm=I=-16:TP=-1.2:LRA=15:print_format=json','-f','null','-'])
    msg=r.stderr.decode()
    return json.loads(msg[msg.rfind('{'):msg.rfind('}')+1])


def master(stem,out,target,report):
    src=measure(stem)
    gain=min(target-float(src['input_i']),-1.6-float(src['input_tp']))
    ffmpeg(['-i',str(stem),'-af',f'volume={gain:.5f}dB,aresample=48000:dither_method=triangular_hp','-c:a','pcm_s24le',str(out)])
    final=measure(out)
    assert abs(target-float(final['input_i']))<1.1,(out,target,final)
    assert float(final['input_tp']) < -1.0
    report[out.name]={'integrated_LUFS':float(final['input_i']),'true_peak_dBTP':float(final['input_tp']),
                      'loudness_range_LU':float(final['input_lra']),'gain_dB':round(gain,3)}


def main():
    base=Path(sys.argv[1]);stems=base/'Pistes';stems.mkdir(exist_ok=True)
    report={}
    ambient=stems/'Ambiance-Sous-le-choeur.wav'
    save_float(ambient,documentary())
    master(ambient,base/'Sous-le-choeur.wav',-22,report)
    wind=stems/'Passages-du-vol.wav'
    save_float(wind,epic_wind())
    ffmpeg(['-i',str(wind),'-af','volume=8.9dB','-c:a','pcm_s24le',str(base/'Vol-sacre-ambiances.wav')])
    for name,info in report.items():
        raw=subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(base/name)])
        stream=json.loads(raw)['streams'][0]
        info.update(codec=stream['codec_name'],sample_rate_Hz=int(stream['sample_rate']),channels=stream['channels'],
                    duration_seconds=float(stream['duration']),frames=int(stream['duration_ts']))
        assert info['duration_seconds'] in (60,84) and info['channels']==2 and info['codec']=='pcm_s24le'
    (base/'Mesures.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps(report,indent=2,ensure_ascii=False))

if __name__=='__main__':
    main()
