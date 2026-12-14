"""Original synthetic location sound for the 864-frame Reber preview.

Run python3 src/ambience.py [destination.wav]. No recordings or samples required.
"""
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000
N = SR * 36
rng = np.random.default_rng(1921)
u = rng.uniform
T = np.arange(N)/SR
bed = np.zeros((2, N))
dry = np.zeros_like(bed)


def noise(n, lo, hi):
    filt = butter(2, (lo, hi), 'bandpass', fs=SR, output='sos')
    s = sosfilt(filt, rng.normal(size=n))
    return s / np.std(s)


def ramp(t, a, b):
    return .5 - .5*np.cos(np.pi*np.clip((t-a)/(b-a), 0, 1))


def place(track, at, x, pan):
    i = round(at*SR)
    end = min(N, i+len(x))
    track[:, i:end] += np.sqrt([[1-pan],[1+pan]]) * x[:end-i]


def burst(at, amp, lo, hi, length, pan, attack=.002, track=dry):
    t = np.arange(int(SR*length*6))/SR
    env = np.exp(-t/length) * (1-np.exp(-t/attack))
    place(track, at, noise(len(t),lo,hi)*amp*env, pan)


def drift(t, interval):
    return np.interp(t, np.arange(0, 38, interval), u(.48,1.15,len(np.arange(0,38,interval))))


# Entrance transition. A common low layer and independent stereo details.
inside = ramp(T, 7.02, 8.30)
commons = ramp(T,12.71,13.33)-ramp(T,18.85,19.43)
corridor = inside - commons - ramp(T,23.43,25.45)
bed += noise(N,68,210)*(.016*(1-inside)+.011*inside)*drift(T,1.55)
for side in bed:
    side += ((1-inside)*(.013*noise(N,270,920)*drift(T,.74)
             + .011*noise(N,1550,6900)*drift(T,.21)*drift(T,1.6)))
    side += inside*(.011*noise(N,105,460)+.004*noise(N,430,1810))*drift(T,2.8)
    side += commons * (.006*noise(N,260,715)+.003*noise(N,1520,4010))
for a in (.20,1.40,3.42,5.04,6.6):
    burst(a,.012,1750,7800,u(.25,.47),u(-.86,.86),.12,bed)

# Distant birds, generated from curved instantaneous frequency contours.
for start, pan, freq in ((.73,-.57,2540),(2.22,.73,3280),(5.17,-.36,2320)):
    for j in range(3):
        t = np.arange(int(u(.092,.157)*SR))/SR
        p = t/t[-1]
        f = freq*(1+.092*np.sin(p*4-j*.79)+.067*p+.006*np.sin(139*t))
        chirp = np.sin(np.cumsum(f)*(2*np.pi/SR))*np.sin(np.pi*p)**1.7
        place(bed,start+j*.198,chirp*u(.011,.023),pan)

# Heel, weight transfer, soft toe and intermittent scuffs on successive surfaces.
for start, stop, stride, gain in [(3.44,8.56,.415,.98),(8.69,12.7,.538,.79),
                                  (19.28,22.26,.461,.93),(22.43,25.13,.534,.75),
                                  (25.57,26.85,.57,.49)]:
    for j,a in enumerate(np.arange(start,stop,stride)):
        a += u(-.03,.03)
        gain_i = gain*u(.8,1.09)
        hard = a < 23.95
        p = (-1)**j*u(.085,.195)
        burst(a,.146*gain_i,68,u(129,186),.042,p,.004)
        burst(a+.006,.069*gain_i,245,u(460,725),.029,p)
        burst(a+.002,(.049 if hard else .018)*gain_i,980,4410,.016,p,.0008)
        burst(a+u(.063,.104),.059*gain_i,95,344,.038,p,.006)
        if rng.random() < .68:
            burst(a-.059,.033*gain_i,660,4340,.058,p,.027)

# Loose clusters of low-profile keyboard switches and their return springs.
for start, length, pan in [(13.21,1.07,.44),(14.51,.56,-.38),(15.79,.64,-.56),
                           (16.73,.37,.31),(17.56,1.16,.59)]:
    a = start
    while a < start+length:
        volume = u(.024,.054)
        burst(a,volume,434,u(800,1510),.014,pan,.001)
        burst(a,.64*volume,2150,5690,.009,pan,.0006)
        burst(a+u(.033,.07),volume*.29,1840,4130,.012,pan)
        a += u(.076,.197)

# Seat settling, clothes against the seat back, a page lifted and laid down.
burst(27.23,.064,225,1150,.29,-.21,.11)
burst(27.94,.102,75,156,.095,-.1,.013)
burst(28.01,.051,338,579,.057,-.14)
for a in (28.32,28.91):
    burst(a,.043,1385,7850,.17,.26,.065)
    for j in range(11):
        burst(a+u(.031,.271),u(.008,.024),1100,8380,.011,u(.08,.44))
    burst(a+.255,.035,236,826,.043,.32)

# Short pencil strokes from the neighbouring tablet, then a page settling.
for at,pan in ((30.23,-.32),(31.39,.28),(33.07,-.32)):
    for j in range(5):
        burst(at+.077*j+u(-.015,.012),u(.004,.012),1450,5990,u(.023,.041),pan,.006)
burst(34.36,.019,1060,6100,.123,.25,.037)

# Simulated room reflections, with a longer decay in the tiled hall.
out = bed + dry
for channel in range(2):
    for send, rt, gain in ((corridor,.82,.36),(inside-corridor,.46,.21)):
        t = np.arange(round(SR*rt))/SR
        impulse = noise(len(t),83,3750)*np.exp(-6.907*t/rt)*ramp(t,.016,.03)
        impulse /= np.linalg.norm(impulse)
        for delay, amount in ((.013,.42),(.025,.35),(.043,.26)):
            impulse[int((delay+u(0,.003))*SR)] += amount
        out[channel] += fftconvolve(dry[channel]*send,impulse,mode='full')[:N]*gain
out *= ramp(T,0,.6)*(1-ramp(T,34.68,35.98))
out = .68*np.tanh(out/.68)
out *= 10**(-7/20) / np.max(np.abs(out))
path = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'renders'/'ambience.wav'
path.parent.mkdir(parents=True,exist_ok=True)
wavfile.write(path, SR, np.round(out.T*32767).astype('<i2'))
rate, check = wavfile.read(path)
assert rate == SR and check.shape == (N,2)
print('seconds',N/SR,'peak dBFS',20*np.log10(np.max(np.abs(check))/32768))
print('RMS dBFS per second',np.round(10*np.log10(np.mean((check.reshape(36,-1)/32768)**2,axis=1))))
