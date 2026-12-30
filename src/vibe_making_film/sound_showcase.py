"""Frame-locked 28.0s stereo mechanical foley + modern minimalist pulse for the Pure 3D Disassembly,
Assembly & 2-Shot Simulated Target Shooting film (840 frames @ 30 fps).
Run with Blender's bundled Python (which includes numpy):
  "/Applications/Blender 5.3.app/Contents/MacOS/Blender" --background --python-exit-code 1 --python sound_showcase.py
Writes: media/sound_showcase.wav (48 kHz stereo, ~ -15 LUFS, true peak < -2.0 dBTP).
"""
import math, wave
from pathlib import Path
import numpy as np

SR = 48000
FPS = 30.0
DURATION_S = 28.0
N_SAMPLES = int(SR * DURATION_S)

HERE = Path(__file__).resolve().parent
MEDIA = HERE / "media"
MEDIA.mkdir(parents=True, exist_ok=True)

rng = np.random.default_rng(2026123002)
L = np.zeros(N_SAMPLES, dtype=np.float64)
R = np.zeros(N_SAMPLES, dtype=np.float64)

def ft(frame: float) -> float:
    return max(0.0, (frame - 1.0) / FPS)

def add_mono(t_s, sig, gain=1.0, pan=0.0):
    i0 = int(round(t_s * SR))
    if i0 >= N_SAMPLES:
        return
    n = min(len(sig), N_SAMPLES - i0)
    if n <= 0:
        return
    s = sig[:n] * gain
    gl = math.cos((pan + 1.0) * math.pi * 0.25)
    gr = math.sin((pan + 1.0) * math.pi * 0.25)
    L[i0:i0 + n] += s * gl
    R[i0:i0 + n] += s * gr

def add_stereo(t_s, sig_l, sig_r, gain=1.0):
    i0 = int(round(t_s * SR))
    if i0 >= N_SAMPLES:
        return
    n = min(len(sig_l), len(sig_r), N_SAMPLES - i0)
    if n <= 0:
        return
    L[i0:i0 + n] += sig_l[:n] * gain
    R[i0:i0 + n] += sig_r[:n] * gain

def one_pole_lp(x, cutoff_hz):
    rc = 1.0 / (2.0 * math.pi * cutoff_hz)
    dt = 1.0 / SR
    a = dt / (rc + dt)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc += a * (x[i] - acc)
        y[i] = acc
    return y

# --- Tactile Hardware Foley Generators ---
def air_whoosh(dur=0.65, f0=180.0, f1=920.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = np.sin(math.pi * t / dur) ** 1.3
    nz = one_pole_lp(rng.standard_normal(n), 1200.0)
    sweep = np.sin(2 * math.pi * np.cumsum(np.linspace(f0, f1, n)) / SR) * 0.22
    return (nz * 0.9 + sweep) * env

def metal_clink(pitch=1.0, dur=0.075):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = (0.55 * np.sin(2 * math.pi * 2450 * pitch * t) * np.exp(-t * 68) +
         0.35 * np.sin(2 * math.pi * 4120 * pitch * t) * np.exp(-t * 95) +
         0.25 * np.sin(2 * math.pi * 980 * pitch * t) * np.exp(-t * 52))
    tap = one_pole_lp(rng.standard_normal(n), 3200.0) * np.exp(-t * 240) * 0.45
    return s + tap

def plastic_snap(pitch=1.0):
    n = int(0.065 * SR)
    t = np.arange(n) / SR
    f = 420 * pitch + 1350 * pitch * np.exp(-t * 110)
    s = np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-t * 75)
    nz = one_pole_lp(rng.standard_normal(n), 2800.0) * np.exp(-t * 220) * 0.45
    return s * 0.72 + nz

def screw_whirr(dur=0.22, pitch=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    u = t / dur
    f_spin = (650 + 380 * u) * pitch
    ratchet = np.sin(2 * math.pi * np.cumsum(f_spin) / SR) * (0.5 + 0.5 * np.sin(2 * math.pi * 48 * t))
    nz = one_pole_lp(rng.standard_normal(n), 2200.0) * 0.35
    env = np.minimum(1.0, u / 0.15) * np.minimum(1.0, (1.0 - u) / 0.20)
    tail = np.zeros(n)
    k0 = int(0.84 * n)
    if n - k0 > 10:
        tk = np.arange(n - k0) / SR
        tail[k0:] = np.sin(2 * math.pi * 1680 * pitch * tk) * np.exp(-tk * 110) * 0.9
    return (ratchet * 0.42 + nz) * env + tail

def spring_slide(dur=0.28):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = 520 + 780 * (t / dur)
    s = np.sin(2 * math.pi * np.cumsum(f) / SR) * np.sin(math.pi * t / dur) * 0.35
    nz = one_pole_lp(rng.standard_normal(n), 2400.0) * np.sin(math.pi * t / dur) * 0.28
    return s + nz

def clay_drop(idx=0):
    n = int(0.065 * SR)
    t = np.arange(n) / SR
    f = 620.0 + idx * 65.0
    s = np.sin(2 * math.pi * f * t) * np.exp(-t * 82) * 0.65
    th = np.sin(2 * math.pi * (f * 0.45) * t) * np.exp(-t * 95) * 0.45
    return s + th

def trigger_pop_catch():
    n = int(0.24 * SR)
    t = np.arange(n) / SR
    # t=0: crisp trigger gate click
    c1 = np.sin(2 * math.pi * 1950 * t) * np.exp(-t * 140) * 0.55
    # t=0.06s: rising spring pop
    t2 = np.maximum(0.0, t - 0.055)
    m2 = (t >= 0.055).astype(np.float64)
    pop = m2 * np.sin(2 * math.pi * np.cumsum(480 + 560 * (1 - np.exp(-t2 * 45))) / SR) * np.exp(-t2 * 42) * 0.65
    # t=0.14s: crisp C-petal / top-pad catch click
    t3 = np.maximum(0.0, t - 0.135)
    m3 = (t >= 0.135).astype(np.float64)
    snap = m3 * (np.sin(2 * math.pi * 1420 * t3) * np.exp(-t3 * 90) * 0.72 +
                 np.sin(2 * math.pi * 240 * t3) * np.exp(-t3 * 60) * 0.55)
    return c1 + pop + snap

def elastic_draw(dur=1.15):
    n = int(dur * SR)
    t = np.arange(n) / SR
    u = t / dur
    # Roller spinning hum + rising elastic tension creak
    f_rol = 220.0 + 340.0 * (u ** 1.2)
    rol = np.sin(2 * math.pi * np.cumsum(f_rol) / SR) * 0.16
    nz = one_pole_lp(rng.standard_normal(n), 850.0) * 0.25
    env = np.sin(math.pi * u) ** 0.75 * (0.35 + 0.65 * u)
    return (rol + nz) * env

def slingshot_twang():
    n = int(0.38 * SR)
    t = np.arange(n) / SR
    f = 92.0 + 260.0 * np.exp(-t * 26.0)
    twang = np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-t * 13.0) * 0.90
    whip = one_pole_lp(rng.standard_normal(n), 3600.0) * np.exp(-t * 70.0) * 0.85
    zip_s = np.sin(2 * math.pi * np.cumsum(np.linspace(1400, 520, n)) / SR) * np.exp(-t * 28.0) * 0.35
    return np.tanh((twang + whip + zip_s) * 1.25)

def bullseye_impact():
    n = int(0.85 * SR)
    t = np.arange(n) / SR
    # Sharp punchy hit + steel target plate metallic ring + clay dust crumble!
    punch = np.sin(2 * math.pi * np.cumsum(72 + 210 * np.exp(-t * 48)) / SR) * np.exp(-t * 24) * 1.15
    crack = one_pole_lp(rng.standard_normal(n), 4200.0) * np.exp(-t * 110) * 0.95
    ring = (0.42 * np.sin(2 * math.pi * 685 * t) * np.exp(-t * 4.5) +
            0.28 * np.sin(2 * math.pi * 1390 * t) * np.exp(-t * 6.8) +
            0.18 * np.sin(2 * math.pi * 2240 * t) * np.exp(-t * 10.5))
    dust = one_pole_lp(rng.standard_normal(n), 2400.0) * np.maximum(0.0, t - 0.03) * np.exp(-t * 9.0) * 3.8
    return np.tanh((punch + crack + ring + dust) * 1.1)

# --- Subtle Modern Industrial Underscore (Keeps focus 100% on the crisp 3D mechanical foley!) ---
def kick():
    n = int(0.20 * SR); t = np.arange(n) / SR
    return np.sin(2 * math.pi * np.cumsum(46 + 100 * np.exp(-t * 38)) / SR) * np.exp(-t * 13) * 0.65

def pluck(freq, dur=0.38):
    n = int(dur * SR); t = np.arange(n) / SR
    s = 0.65 * np.sin(2 * math.pi * freq * t) + 0.25 * np.sin(2 * math.pi * freq * 2 * t) * np.exp(-t * 7)
    return s * np.minimum(1.0, t / 0.006) * np.exp(-t * (4.5 / max(0.3, dur)))

def pad_chord(freqs, dur=2.0):
    n = int(dur * SR); t = np.arange(n) / SR
    sl = np.zeros(n); sr = np.zeros(n)
    for i, f in enumerate(freqs):
        det = 1.0 + (i - 1.5) * 0.002
        sl += np.sin(2 * math.pi * f * det * t)
        sr += np.sin(2 * math.pi * f / det * t)
    env = np.minimum(1.0, t / 0.16) * np.minimum(1.0, (dur - t) / 0.22)
    return (sl / len(freqs)) * env, (sr / len(freqs)) * env

CHORDS = [
    (73.42, [293.66, 349.23, 440.00, 523.25]),
    (58.27, [233.08, 293.66, 349.23, 440.00]),
    (65.41, [261.63, 329.63, 392.00, 523.25]),
    (55.00, [220.00, 261.63, 329.63, 493.88]),
]
for bar in range(14):
    t_b = bar * 2.0
    bass_f, notes = CHORDS[bar % 4]
    # Duck music slightly during peak shooting foley so twang & bullseye impact hit like thunder!
    energy = 0.08 if bar == 0 else (0.12 if bar < 9 else (0.15 if bar < 13 else 0.09))
    pl, pr = pad_chord(notes, dur=2.0)
    add_stereo(t_b, pl, pr, gain=energy * 0.65)
    for beat in range(4):
        tb = t_b + beat * 0.5
        if bar >= 1 and beat in (0, 2):
            add_mono(tb, kick(), gain=energy * 1.45)
        if bar >= 1 and beat in (0, 2, 3):
            add_mono(tb, pluck(bass_f, 0.45), gain=energy * 1.05)
        if bar < 13:
            nf = notes[(bar + beat) % len(notes)]
            add_mono(tb + 0.25, pluck(nf, 0.30), gain=energy * 0.65, pan=-0.28 if beat % 2 == 0 else 0.28)

# ===========================================================================
# EXACT FRAME-LOCKED 3D MECHANICAL FOLEY EVENTS (f = 1..840 @ 30fps)
# ===========================================================================
# ACT 1 (f 1..120): Dramatic 3D Exploded Disassembly
add_mono(ft(22), air_whoosh(1.2, 160, 880), gain=0.42, pan=0.0)
add_mono(ft(34), metal_clink(0.95), gain=0.22, pan=-0.25)
add_mono(ft(46), metal_clink(1.12), gain=0.22, pan=0.25)
add_mono(ft(62), plastic_snap(0.90), gain=0.25, pan=0.0)

# ACT 2A (f 121..215 -> f_orig 1..95): Grip Clamshell + Trigger + 6x M3 Bolts
for i in range(6):
    add_mono(ft(120 + 18 + i * 3), metal_clink(1.0 + i * 0.05), gain=0.22, pan=-0.2 + 0.08 * i)
add_mono(ft(120 + 40), plastic_snap(0.92), gain=0.35, pan=-0.2)   # 04 MagCatch seats
add_mono(ft(120 + 46), plastic_snap(1.05), gain=0.35, pan=0.2)    # 09 Trigger seats
add_mono(ft(120 + 56), plastic_snap(1.28), gain=0.30, pan=0.1)    # Trigger test flex
add_mono(ft(120 + 83), plastic_snap(0.75), gain=0.48, pan=0.0)    # 01A Front shell snaps closed
for i in range(6):
    add_mono(ft(120 + 82 + i * 3), screw_whirr(0.24, 0.92 + i * 0.04), gain=0.24, pan=-0.15 + 0.06 * i)

# ACT 2B (f 216..375 -> f_orig 96..255): Compact Fork + Ø17.6mm Flush Rollers + MR84ZZ + M4 Bolts + Top Pouch
add_mono(ft(120 + 126), plastic_snap(0.72), gain=0.50, pan=0.0)   # Fork locks on grip tenons
add_mono(ft(120 + 132), screw_whirr(0.32, 0.85), gain=0.32, pan=-0.2)
add_mono(ft(120 + 138), screw_whirr(0.32, 0.90), gain=0.32, pan=0.2)
add_mono(ft(120 + 165), plastic_snap(1.25), gain=0.36, pan=0.0)   # 08 Centering nozzle snaps in
add_mono(ft(120 + 183), metal_clink(1.15, 0.11), gain=0.40, pan=-0.35)  # Left flush roller + MR84ZZ
add_mono(ft(120 + 191), metal_clink(1.22, 0.11), gain=0.40, pan=0.35)   # Right flush roller + MR84ZZ
add_mono(ft(120 + 192), screw_whirr(0.28, 1.02), gain=0.28, pan=-0.35)
add_mono(ft(120 + 201), screw_whirr(0.28, 1.06), gain=0.28, pan=0.35)
add_mono(ft(120 + 236), plastic_snap(1.10), gain=0.38, pan=0.0)   # Top pouch & C-clip drop in
add_mono(ft(120 + 249), metal_clink(1.45, 0.09), gain=0.26, pan=0.0)

# ACT 2C (f 391..545 -> f_orig 271..425): 7-Rd Magazine Assembly + 6 Ball Drops + X-Ray Mag Lock
add_mono(ft(120 + 284), plastic_snap(0.85), gain=0.36, pan=0.0)   # 05 Mag body
add_mono(ft(120 + 298), spring_slide(0.30), gain=0.34, pan=0.0)   # Spring slides in
add_mono(ft(120 + 325), plastic_snap(1.18), gain=0.42, pan=0.0)   # Dovetail baseplate clicks locked
for k in range(6):
    add_mono(ft(120 + 351 + k * 7), clay_drop(k), gain=0.36, pan=0.0)  # 6x 8mm balls drop into mag!
add_mono(ft(120 + 402), spring_slide(0.45), gain=0.30, pan=0.0)   # Magazine slides up into grip
add_mono(ft(120 + 424), plastic_snap(1.00), gain=0.52, pan=0.0)   # Magazine LOCKS into grip!

# ACT 3 (f 554..815 -> f_orig 434..695): Trigger Pop -> SHOT #1 -> Trigger Pop -> SHOT #2 -> Mag Eject!
# 1st Trigger Pop & Top-Pad Catch
add_mono(ft(120 + 436), trigger_pop_catch(), gain=0.58, pan=0.0)
# SHOT #1 Draw -> Release (f_orig 530) -> Bullseye Impact (f_orig 539)!
add_mono(ft(120 + 490), elastic_draw(1.22), gain=0.52, pan=-0.15)
add_mono(ft(120 + 530), slingshot_twang(), gain=0.78, pan=-0.22)
add_mono(ft(120 + 539), bullseye_impact(), gain=0.92, pan=0.32)

# 2nd Trigger Pop & Top-Pad Catch
add_mono(ft(120 + 568), trigger_pop_catch(), gain=0.56, pan=-0.10)
# SHOT #2 Draw -> Release (f_orig 626) -> Bullseye Impact (f_orig 634)!
add_mono(ft(120 + 598), elastic_draw(0.88), gain=0.52, pan=-0.15)
add_mono(ft(120 + 626), slingshot_twang(), gain=0.80, pan=-0.22)
add_mono(ft(120 + 634), bullseye_impact(), gain=0.95, pan=0.32)

# Tactical Magazine Eject & Clean Resolve (f_orig 682..720)
add_mono(ft(120 + 683), plastic_snap(1.22), gain=0.44, pan=0.0)   # 04 Side button press
add_mono(ft(120 + 690), spring_slide(0.32), gain=0.34, pan=0.0)   # Mag drops out cleanly
pl_end, pr_end = pad_chord([293.66, 440.00, 587.33], dur=1.4)
add_stereo(ft(798), pl_end, pr_end, gain=0.14)

# ===========================================================================
# MASTER BUS: ANTI-ISP FILTER + TRANSPARENT NORMALIZATION (~ -15 LUFS, < -2 dBTP)
# ===========================================================================
L_f = one_pole_lp(one_pole_lp(L, 11000.0), 11000.0)
R_f = one_pole_lp(one_pole_lp(R, 11000.0), 11000.0)
stereo = np.stack([L_f, R_f], axis=1)
rms = float(np.sqrt(np.mean(stereo ** 2)))
if rms > 1e-6:
    stereo *= (0.148 / rms)
knee, ceil = 0.48, 0.72
mag = np.abs(stereo)
over = np.maximum(0.0, mag - knee)
stereo = np.where(mag > knee, np.sign(stereo) * (knee + (ceil - knee) * np.tanh(over / (ceil - knee))), stereo)

fade_n = int(0.025 * SR)
stereo[:fade_n] *= np.linspace(0.0, 1.0, fade_n)[:, None]
stereo[-int(0.35 * SR):] *= np.linspace(1.0, 0.0, int(0.35 * SR))[:, None]

out_wav = MEDIA / "sound_showcase.wav"
pcm = np.clip(stereo * 32767.0, -32767, 32767).astype(np.int16)
with wave.open(str(out_wav), "wb") as wf:
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(SR)
    wf.writeframes(pcm.tobytes())

peak_db = 20.0 * math.log10(max(1e-9, float(np.max(np.abs(stereo)))))
rms_db = 20.0 * math.log10(max(1e-9, float(np.sqrt(np.mean(stereo ** 2)))))
print(f"WROTE {out_wav} ({out_wav.stat().st_size} bytes) | RMS={rms_db:.2f} dBFS | PEAK={peak_db:.2f} dBFS")
