"""Stereo music bed and Foley created for the two edits. Requires NumPy.
All cues use the edit's frame numbers, with 1 the first image.
"""
import math, wave, sys
from pathlib import Path
import numpy as np
R=48000
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'.qa'/'woven_film'/'export'
OUT.mkdir(exist_ok=True,parents=True)
tau=math.tau
rng=np.random.default_rng(6174)
def tvec(s):return np.arange(round(s*R))/R
def s(x):return np.sin(tau*x)
def envelope(t,a,d):return (1-np.exp(-t/a))*np.exp(-t/d)
def filtered(t,center,spread):
    # Gaussian-filtered room or fabric noise. Independent draws across channels.
    n=len(t)
    x=rng.normal(0,1,n)
    spec=np.fft.rfft(x)
    mask=np.exp(-.5*((np.fft.rfftfreq(n,1/R)-center)/spread)**2)
    out=np.fft.irfft(spec*mask,n)
    return out/max(1.e-9,out.std())
def note(midi):return 440*(2**((midi-69)/12))
def frame(f):return (f-1)/30
def make(name,start,end):
    N=(end-start+1)*(R//30)
    mix=np.zeros((N,2),dtype='float64')
    bed=mix.copy()
    def put(time,x,amp=.2,pan=0,music=False):
        b=int(round(time*R));d=min(N,b+len(x));a=max(0,b)
        if d<=a:return
        y=bed if music else mix
        w=math.pi*(max(-1,min(1,pan))+1)/4
        y[a:d]+=amp*x[a-b:d-b,None]*[math.cos(w),math.sin(w)]
    def tick(f,low,high,amp,p=0,metal=1):
        t=tvec(.22)
        rusty=filtered(t,3450,1850)
        x=.40*rusty*envelope(t,.00017,.0053)+.72*s((low*t+.67*(1-np.exp(-140*t))))*envelope(t,.0003,.016)
        x+=metal*(.55*s(high*t)+.26*s(1.408*high*t)+.1*s(2.39*high*t))*envelope(t,.00009,.029)
        put(f,x,amp,p)
    def impact(f,p,weight=1):
        # A short springy sound under the visual contact, with a softer fabric tick after it.
        t=tvec(.42)
        x=(s(148*t+3.7*(1-np.exp(-94*t)))+.47*s(362*t)) * envelope(t,.00034,.037)
        x+=.32*filtered(t,924,500)*envelope(t,.0004,.022)
        put(f,x,.47*weight,p)
        # Dull the click and add a short, irregular two-layer cloth rustle.
        tick(f,410,1640,.23*weight,p,.17)
        grain=filtered(t,1470,905)*.76+filtered(t,4030,1350)*.26
        rub=grain*(.54+.21*s(t*30)+.14*s(t*48))*envelope(t,.0017,.046)
        put(f+.001,rub,.34*weight,p-.05)
        tick(f+.028,310,835,.09*weight,p+.03,.20)
        t=tvec(.75)
        put(f+.005,(s(580*t)+.19*s(1131*t))*envelope(t,.001,.07),.026*weight,-p)
    def drift(center,duration,level=.07,pan=-.3):
        t=tvec(duration);u=t/duration
        env=(np.sin(np.pi*u)**2.2)
        put(center-duration*.56,filtered(t,220,139)*env,level,pan)
        put(center-duration*.45,filtered(t,1100,628)*env,level*.19,-pan)
        put(center-duration*.50,s(67*t+15*t*t)*env,level*.44,pan)
    def sweep(a,b,pan):
        t=tvec(b-a)
        u=t/(b-a)
        grain=filtered(t,826,427)
        friction=(.4+np.abs(s(2.24*t))*.38+.17*s(t*5.64))*(np.sin(np.pi*u)**1.2)
        x=grain*.048*friction+filtered(t,2184,1370)*friction*.019
        accel=95*t+(54/len(t))*R*t*t
        x+=.045*(s(accel)+.23*s(3.014*accel))*np.sin(np.pi*u)**.9
        put(a,x,1,pan*.4)
        for q in (.07,.14,.29,.41,.47,.60,.70,.83):
            tick(a+q*(b-a),int(260+207*q),int(1084+390*q),.024,rng.uniform(-.56,.56),.18)
    def release(a,b,pan):
        t=tvec(.71)
        phase=76*t+11.4*(1-np.exp(-21*t))
        x=(s(phase)+.29*s(2.042*phase)+.13*s(4*phase))*envelope(t,.0014,.091)
        put(a,x,.31,pan*.84)
        drift(lerp(a,b,.72),.23,.12,-pan)
        impact(b,-.11*pan,.64)
        t=tvec(.73)
        w=(s(135*t+6*(1-np.exp(-32*t)))+.35*s(274*t+.14))*.15*envelope(t,.0006,.124)
        put(b,w,.75,pan*.2)
        tick(b+.071,177,998,.12,.09,.51)
        tick(b+.147,141,825,.051,-.09,.20)
    def lerp(a,b,k):return a+(b-a)*k
    # A restrained, original score. Time the small motifs to the editorial cuts.
    dur=N/R
    def tone(when,m,level=.09,pan=0,decay=.45):
        t=tvec(decay*6)
        hz=note(m)
        x=((s(hz*t)+.42*s(hz*2.007*t)*np.exp(-6*t)+.22*s(hz*3.020*t)*np.exp(-12*t))
            *envelope(t,.004,decay))
        x+=.045*filtered(t,2100,1400)*np.exp(-100*t)
        put(when,x,level,pan,True)
    long=(start==1)
    chords=([[38,45,52,57,64],[34,41,50,57,60],[41,48,55,60,64],[36,43,50,55,64],
             [38,45,53,57,64],[34,41,48,57,62],[41,48,55,57,64],[36,43,50,55,60],
             [38,45,52,57,62],[38,45,52,57,64]] if long else
            [[38,45,52,57,64],[34,41,50,57,60],[41,48,55,60,64],[38,45,52,57,64]])
    unit=2.5 if long else 2.25
    for j,ch in enumerate(chords):
        t=tvec(unit+1.20);base=j*unit
        for i,m in enumerate(ch):
            hz=note(m)
            inout=np.minimum(1,t/.45)*np.minimum(1,(t[-1]-t)/1.20)
            x=(s(hz*t+.012*s(.39*t))+.37*s(hz*1.003*t+.25))*inout
            lev=[.060,.038,.020,.019,.009][i]
            put(base-.10,x,lev,(-1)**i*.54*(i/5),True)
        if base<dur-1.8:
            for k in (0,2):
                t=tvec(.6)
                kick=s(52*t+1.73*(1-np.exp(-64*t)))*envelope(t,.003,.088)
                put(base+k*unit/4,kick,.145 if k==0 else .072,0,True)
            for k,offset in enumerate((.5,1.75,2.5,3.5)):
                t=tvec(.08)
                hat=filtered(t,6700,1700)*envelope(t,.004,.015)
                put(base+offset*unit/4,hat,.019,-.4 if k%2 else .4,True)
        if j%2==0:
            for off,midi,gain,p in [(0.03,ch[-1]+12,.072,-.26),(.75,ch[3]+12,.058,.26),(1.5,ch[2]+12,.047,-.26)]:
                tone(base+unit/4*off,midi,gain,p,.41)
        else:tone(base+unit/4*.56,ch[2]+12,.068,.24,.72)
    # Natural stereo tails without a sustained wash over the click.
    for offs,level in ((.11,.13),(.237,.063),(.37,.07)):
        n=int(offs*R)
        bed[n:]+=level*bed[:-n,::-1]
    timing=(0 if long else frame(223))
    for i,contact in enumerate((22,258,501,647)):
        f=frame(contact)-timing
        if f<0 or f>=dur:continue
        pan=[-.032,.022,.14,-.039][i]
        tick(f-.33,361,1966,.21,pan-.08,.87)
        tick(f-.287,183,913,.15,pan+.065,.67)
        drift(f-.089,.213,.077,pan)
        impact(f,pan,.99 if i!=3 else .8)
    for i,(pull,full,out,rest) in enumerate(((313,396,415,423),(515,565,577,582))):
        u,v,z,w=[frame(k)-timing for k in (pull,full,out,rest)]
        if u>=dur:continue
        pan=.48 if i==0 else -.45
        sweep(u,v,pan);release(z,w,pan)
    if long:
        for at in (2.5,5,7.4,15.967,20.833):
            drift(at,.61,.065,.42)
        tick(5.042,428,2427,.15,.22,.7)
        tick(5.092,245,1324,.09,.19,.64)
    for ofs,level in ((.023,.061),(.047,.054),(.080,.067),(.14,.044),(.207,.027)):
        n=int(ofs*R);mix[n:]+=level*mix[:-n,::-1]
    t=np.arange(N)/R
    tail=np.minimum(1,(t[-1]-t)/(1.37 if long else .7))
    bed*=np.minimum(1,t/.11)[:,None]*tail[:,None]
    mix=(mix+bed*.51)
    mix*=np.minimum(1,t/.018)[:,None]*np.minimum(1,(t[-1]-t)/.6)[:,None]
    mix=np.tanh(mix*1.90)
    mix*=.83/np.max(np.abs(mix))
    with wave.open(str(OUT/(name+'.wav')),'wb') as o:
        o.setparams((2,2,R,N,'NONE','uncompressed'))
        o.writeframes((mix*32767).astype('<i2').tobytes())
    print(name,'samples',N,'seconds',dur,'RMS',20*np.log10(np.sqrt((mix*mix).mean())))
if __name__=='__main__':
    make('wide',1,720)
    make('mobile',223,492)
