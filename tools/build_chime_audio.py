"""Original one-shot fairground calls for the three clock seats. Run with NumPy."""
from pathlib import Path
import wave
import numpy as np

RATE=44100
ROOT=Path(__file__).resolve().parents[1]/'godot/assets/audio'


def bell(t,f,rng):
    # The low hum, prime, tierce, quint and rim do not decay together.
    modes=[(.5,.125,1.01), (1.,.68,.77), (1.195,.16,.49), (1.499,.075,.42),
           (2.005,.27,.31),(2.588,.065,.19),(3.011,.075,.16),(4.16,.026,.12)]
    result=0.
    for ratio,level,decay in modes:
        a=2*np.pi*ratio*f*t
        result+=level*(np.sin(a)+.32*np.sin(a*1.0016))*np.exp(-t/decay)
    # Rounded wooden striker.
    hit=np.convolve(rng.normal(size=t.size),np.hanning(15)/7,'same')
    return (1-np.exp(-t/.003))*(result+.34*hit*np.exp(-t/.012))


def brass(t,f,rng,d):
    # Independent lip and breath envelopes. Delay the upper harmonics a little.
    attack=1-np.exp(-t/.026)
    release=np.exp(-np.maximum(t-d,0)/.047)
    air=attack*release
    cents=-27*np.exp(-t/.019)+3*np.sin(33*t)*np.minimum(t/.24,1)+.84*np.sin(69*t)
    phase=np.cumsum(2*np.pi*f*2**(cents/1200)/RATE)
    x=np.zeros_like(t)
    for k in range(1,21):
        hz=k*f
        formant=.47+1.05*np.exp(-((hz-1150)/829)**2)+.54*np.exp(-((hz-2240)/730)**2)
        x+=formant*k**(-.84)*np.sin(k*phase+.29*k)*air**(1+k*.14)*np.exp(-hz/4800)
    breath=np.convolve(rng.normal(size=t.size),np.hanning(11)/5,'same')
    return (x*(1+.035*np.sin(31*t))+.09*breath*(.2+np.exp(-t/.054))*air)


def render(key,notes,length,peak):
    rng=np.random.default_rng(1715)
    buf=np.zeros(round(RATE*length))
    for start,f,level,d in notes:
        segment=buf[round(start*RATE):]
        t=np.arange(segment.size)/RATE
        segment+=level*(brass(t,f,rng,d) if d else bell(t,f,rng))
    # Short first reflections, leaving placement and distance to Godot.
    dry=buf.copy()
    for delay,gain in [( .038,.088),(.061,.068),(.106,.052),(.148,.031),(.212,.019)]:
        j=round(delay*RATE)
        buf[j:]+=dry[:-j]*gain
    buf[-11025:]*=.5+.5*np.cos(np.linspace(0,np.pi,11025))
    buf*=peak/np.max(np.abs(buf))
    samples=np.round(buf*32767).astype('<i2')
    with wave.open(str(ROOT/(key+'.wav')),'wb') as handle:
        handle.setparams((1,2,RATE,len(samples),'NONE','not compressed'))
        handle.writeframes(samples.tobytes())
    print(key,round(len(samples)/RATE,2),'seconds, rms',round(10*np.log10(np.mean(buf**2)),2),'dB')


if __name__=='__main__':
    render('chime_west',[(0,659.255,1,0),(.34,830.61,.87,0)],2.55,.69)
    render('chime_east',[(0,783.99,.94,0),(.21,659.255,.84,0),(.52,987.77,.93,0)],2.77,.68)
    render('chime_island',[(0,392,.91,.121),(.196,523.25,.96,.145),(.46,659.26,.89,.327)],1.35,.62)
