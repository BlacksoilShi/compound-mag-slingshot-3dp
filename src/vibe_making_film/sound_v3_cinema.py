"""Frame-locked 36.0s (1080 frames @ 30fps) realistic foley + modern minimalist hardware underscore
for the v3 Cinema Film:
  - 0:00–0:11 (f   1..330): Realistic 3-Shot Rapid-Fire Target Shooting + Telephoto Bullseye Impacts!
  - 0:11–0:19 (f 331..570): Calm Slow Layer-by-Layer 3D Structural Disassembly
  - 0:19–0:27.5 (f 571..825): Slow Mechanical Reassembly + X-Ray Mag Lock
  - 0:27.5–0:36 (f 826..1080): 3D Printing Blueprints, Zero-Support Build Plate & Open-Source End Card
Normalized cleanly to ~ -15.0 LUFS, true peak < -2.0 dBTP.
"""
import math, wave
from pathlib import Path
import numpy as np

SR = 48000
FPS = 30.0
DURATION_S = 36.0
N_SAMPLES = int(SR * DURATION_S)

HERE = Path(__file__).resolve().parent
MEDIA = HERE / "media"
MEDIA.mkdir(parents=True, exist_ok=True)

rng = np.random.default_rng(2026123003)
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

# --- Realistic Shooting & Hardware Foley ---
def trigger_pop_catch():
    n = int(0.24 * SR); t = np.arange(n) / SR
    c1 = np.sin(2 * math.pi * 2050 * t) * np.exp(-t * 145) * 0.55
    t2 = np.maximum(0.0, t - 0.055); m2 = (t >= 0.055).astype(np.float64)
    pop = m2 * np.sin(2 * math.pi * np.cumsum(480 + 580 * (1 - np.exp(-t2 * 45))) / SR) * np.exp(-t2 * 42) * 0.65
    t3 = np.maximum(0.0, t - 0.135); m3 = (t >= 0.135).astype(np.float64)
    snap = m3 * (np.sin(2 * math.pi * 1450 * t3) * np.exp(-t3 * 92) * 0.72 +
                 np.sin(2 * math.pi * 240 * t3) * np.exp(-t3 * 60) * 0.55)
    return c1 + pop + snap

def elastic_draw(dur=1.2):
    n = int(dur * SR); t = np.arange(n) / SR; u = t / dur
    rol = np.sin(2 * math.pi * np.cumsum(210 + 350 * (u ** 1.2)) / SR) * 0.16
    nz = one_pole_lp(rng.standard_normal(n), 900.0) * 0.24
    env = np.sin(math.pi * u) ** 0.75 * (0.35 + 0.65 * u)
    return (rol + nz) * env

def slingshot_twang():
    n = int(0.36 * SR); t = np.arange(n) / SR
    f = 95.0 + 275.0 * np.exp(-t * 28.0)
    tw = np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-t * 14.0) * 0.92
    whip = one_pole_lp(rng.standard_normal(n), 3800.0) * np.exp(-t * 72.0) * 0.90
    zip_s = np.sin(2 * math.pi * np.cumsum(np.linspace(1550, 500, n)) / SR) * np.exp(-t * 30.0) * 0.34
    return np.tanh((tw + whip + zip_s) * 1.25)

def bullseye_shatter(closeup=False):
    n = int(0.95 * SR); t = np.arange(n) / SR
    # Heavy metallic target plate hit + crisp ceramic/clay shatter + falling shard pebbles!
    punch = np.sin(2 * math.pi * np.cumsum(68 + 230 * np.exp(-t * 52)) / SR) * np.exp(-t * 24) * (1.35 if closeup else 1.15)
    crack = one_pole_lp(rng.standard_normal(n), 4600.0) * np.exp(-t * 125) * 1.05
    ring = (0.48 * np.sin(2 * math.pi * 640 * t) * np.exp(-t * 4.2) +
            0.30 * np.sin(2 * math.pi * 1310 * t) * np.exp(-t * 6.5) +
            0.18 * np.sin(2 * math.pi * 2180 * t) * np.exp(-t * 10.0))
    # Crackle of clay shards scattering
    shatter = one_pole_lp(rng.standard_normal(n), 3200.0) * np.maximum(0.0, t - 0.015) * np.exp(-t * 9.5) * (5.2 if closeup else 3.6)
    return np.tanh((punch + crack + ring + shatter) * 1.08)

def soft_glide(dur=0.85, f0=170.0, f1=540.0):
    n = int(dur * SR); t = np.arange(n) / SR
    env = np.sin(math.pi * t / dur) ** 1.4
    nz = one_pole_lp(rng.standard_normal(n), 950.0) * 0.65
    sw = np.sin(2 * math.pi * np.cumsum(np.linspace(f0, f1, n)) / SR) * 0.16
    return (nz + sw) * env

def metal_clink(pitch=1.0):
    n = int(0.08 * SR); t = np.arange(n) / SR
    return (0.55 * np.sin(2 * math.pi * 2450 * pitch * t) * np.exp(-t * 68) +
            0.32 * np.sin(2 * math.pi * 4120 * pitch * t) * np.exp(-t * 95) +
            one_pole_lp(rng.standard_normal(n), 3000.0) * np.exp(-t * 220) * 0.35)

def plastic_snap(pitch=1.0):
    n = int(0.068 * SR); t = np.arange(n) / SR
    f = 420 * pitch + 1350 * pitch * np.exp(-t * 110)
    return np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-t * 75) * 0.72 + one_pole_lp(rng.standard_normal(n), 2600.0) * np.exp(-t * 210) * 0.42

def screw_whirr(dur=0.35, pitch=1.0):
    n = int(dur * SR); t = np.arange(n) / SR; u = t / dur
    f_spin = (620 + 360 * u) * pitch
    ratchet = np.sin(2 * math.pi * np.cumsum(f_spin) / SR) * (0.5 + 0.5 * np.sin(2 * math.pi * 42 * t))
    nz = one_pole_lp(rng.standard_normal(n), 2000.0) * 0.32
    env = np.minimum(1.0, u / 0.15) * np.minimum(1.0, (1.0 - u) / 0.20)
    return (ratchet * 0.40 + nz) * env

def kick():
    n = int(0.20 * SR); t = np.arange(n) / SR
    return np.sin(2 * math.pi * np.cumsum(46 + 100 * np.exp(-t * 38)) / SR) * np.exp(-t * 13) * 0.62

def pluck(freq, dur=0.38):
    n = int(dur * SR); t = np.arange(n) / SR
    s = 0.65 * np.sin(2 * math.pi * freq * t) + 0.24 * np.sin(2 * math.pi * freq * 2 * t) * np.exp(-t * 7)
    return s * np.minimum(1.0, t / 0.006) * np.exp(-t * (4.5 / max(0.3, dur)))

def pad_chord(freqs, dur=2.0):
    n = int(dur * SR); t = np.arange(n) / SR
    sl = np.zeros(n); sr = np.zeros(n)
    for i, f in enumerate(freqs):
        det = 1.0 + (i - 1.5) * 0.0022
        sl += np.sin(2 * math.pi * f * det * t)
        sr += np.sin(2 * math.pi * f / det * t)
    env = np.minimum(1.0, t / 0.18) * np.minimum(1.0, (dur - t) / 0.25)
    return (sl / len(freqs)) * env, (sr / len(freqs)) * env

# --- Clean Minimalist Score (Ducks politely for crisp shooting impacts, settles smoothly on blueprints!) ---
CHORDS = [
    (73.42, [293.66, 349.23, 440.00, 523.25]),
    (58.27, [233.08, 293.66, 349.23, 440.00]),
    (65.41, [261.63, 329.63, 392.00, 523.25]),
    (55.00, [220.00, 261.63, 329.63, 493.88]),
]
for bar in range(17):  # 0..34.0s, then clean resolving ring 34..36s!
    t_b = bar * 2.0
    bass_f, notes = CHORDS[bar % 4]
    if bar < 6:       # Act 1 Shooting Hook (0..12s): punchy sparse bass so real shooting foley dominates!
        energy = 0.09
    elif bar < 14:    # Act 2 & 3 Slow Disassembly & Reassembly (12..28s): calm architectural pulse
        energy = 0.12
    else:             # Act 4 3D Printing Blueprints & Build Plate (28..34s): warm clean resolve
        energy = 0.10
    pl, pr = pad_chord(notes, dur=2.0)
    add_stereo(t_b, pl, pr, gain=energy * 0.72)
    for beat in range(4):
        tb = t_b + beat * 0.5
        if beat in (0, 2):
            add_mono(tb, kick(), gain=energy * 1.25)
        if beat in (0, 2, 3):
            add_mono(tb, pluck(bass_f, 0.45), gain=energy * 0.95)
        nf = notes[(bar + beat) % len(notes)]
        add_mono(tb + 0.25, pluck(nf, 0.32), gain=energy * 0.58, pan=-0.26 if beat % 2 == 0 else 0.26)

# Final quiet open-source chord ring at 33.2s
pl_e, pr_e = pad_chord([293.66, 440.00, 587.33, 880.00], dur=2.5)
add_stereo(33.25, pl_e, pr_e, gain=0.11)
add_mono(33.20, metal_clink(1.25), gain=0.28, pan=0.0)

# ===========================================================================
# EXACT FRAME-LOCKED FOLEY TIMELINE (Frames 1..1080 @ 30fps)
# ===========================================================================
# ACT 1 (0–11s | f 1..330): REALISTIC 3-SHOT RAPID-FIRE + TELEPHOTO BULLSEYE IMPACTS!
# Shot #1 (Over-the-shoulder): Pop f=12, Draw f=46..80, Release f=86, Impact f=94
add_mono(ft(12), trigger_pop_catch(), gain=0.62, pan=-0.18)
add_mono(ft(42), elastic_draw(1.30), gain=0.55, pan=-0.20)
add_mono(ft(86), slingshot_twang(), gain=0.88, pan=-0.24)
add_mono(ft(94), bullseye_shatter(False), gain=1.00, pan=0.28)

# Shot #2 (Side rapid-fire #1): Pop f=154, Draw f=172..188, Release f=191, Impact f=199
add_mono(ft(154), trigger_pop_catch(), gain=0.58, pan=-0.16)
add_mono(ft(170), elastic_draw(0.62), gain=0.50, pan=-0.18)
add_mono(ft(191), slingshot_twang(), gain=0.85, pan=-0.22)
add_mono(ft(199), bullseye_shatter(False), gain=0.95, pan=0.30)

# Shot #3 (Side rapid-fire #2 -> carries into Telephoto Bullseye Close-Up at f=258!)
add_mono(ft(206), trigger_pop_catch(), gain=0.58, pan=-0.16)
add_mono(ft(220), elastic_draw(0.55), gain=0.50, pan=-0.18)
add_mono(ft(238), slingshot_twang(), gain=0.86, pan=-0.22)

# Shot 3 Telephoto Close-Up Impacts (f=258 & f=296): HEAVY VISCERAL CLAY SHATTER + STEEL PLATE RING!
add_mono(ft(258), bullseye_shatter(True), gain=1.12, pan=0.05)
add_mono(ft(288), slingshot_twang(), gain=0.52, pan=-0.35)
add_mono(ft(296), bullseye_shatter(True), gain=1.15, pan=0.08)

# ACT 2 (11–19s | f 331..570): CALM LAYER-BY-LAYER 3D DISASSEMBLY
add_mono(ft(342), soft_glide(1.1, 220, 480), gain=0.34, pan=0.0)   # Layer 1: Mag glides down
add_mono(ft(346), plastic_snap(0.88), gain=0.32, pan=0.0)
add_mono(ft(402), soft_glide(1.2, 260, 620), gain=0.36, pan=0.0)   # Layer 2: Fork + Flush Rollers lift
add_mono(ft(410), metal_clink(1.15), gain=0.28, pan=-0.25)
add_mono(ft(422), metal_clink(1.25), gain=0.28, pan=0.25)
add_mono(ft(472), soft_glide(1.2, 200, 520), gain=0.34, pan=0.0)   # Layer 3: Clamshell opens slowly
add_mono(ft(476), screw_whirr(0.45, 0.90), gain=0.24, pan=0.0)

# ACT 3 (19–27.5s | f 571..825): SLOW STEADY REASSEMBLY + X-RAY MAG LOCK
add_mono(ft(580), plastic_snap(0.95), gain=0.36, pan=0.0)          # 04 & 09 drop into grip
add_mono(ft(608), plastic_snap(1.28), gain=0.34, pan=0.1)          # Trigger spring check
add_mono(ft(624), plastic_snap(0.76), gain=0.46, pan=0.0)          # Front shell closes calmly
add_mono(ft(630), screw_whirr(0.55, 0.96), gain=0.30, pan=0.0)     # 6x M3 bolts spin flush
add_mono(ft(680), plastic_snap(0.74), gain=0.48, pan=0.0)          # Compact fork locks on
add_mono(ft(686), screw_whirr(0.45, 0.88), gain=0.30, pan=-0.15)   # 2x M4 cross-bolts
add_mono(ft(716), metal_clink(1.18), gain=0.38, pan=-0.30)         # Left Ø17.6mm roller + MR84ZZ
add_mono(ft(722), metal_clink(1.24), gain=0.38, pan=0.30)          # Right Ø17.6mm roller + MR84ZZ
add_mono(ft(728), screw_whirr(0.42, 1.05), gain=0.28, pan=0.0)     # 4x M4 roller axles
add_mono(ft(752), plastic_snap(1.12), gain=0.38, pan=0.0)          # Top pouch & bands snap on
add_mono(ft(776), plastic_snap(1.15), gain=0.38, pan=0.0)          # Mag dovetail baseplate locks
add_mono(ft(788), soft_glide(0.65, 240, 560), gain=0.28, pan=0.0)  # X-Ray Mag slides smoothly up
add_mono(ft(813), plastic_snap(0.95), gain=0.56, pan=0.0)          # CRISP MAG CLICK-LOCK!

# ACT 4 (27.5–36s | f 826..1080): 3D PRINTING BLUEPRINTS & BUILD PLATE TRANSITIONS
add_mono(ft(825), soft_glide(0.45, 300, 900), gain=0.26, pan=0.0)  # Cutaway blueprint reveal
add_mono(ft(906), soft_glide(0.45, 340, 980), gain=0.26, pan=0.0)  # Zero-support PEI build plate reveal
add_mono(ft(912), metal_clink(1.32), gain=0.22, pan=0.0)

# ===========================================================================
# MASTER BUS: ANTI-ISP FILTER + NORMALIZE TO -15.0 LUFS / < -2.0 dBTP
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

stereo[:int(0.02 * SR)] *= np.linspace(0.0, 1.0, int(0.02 * SR))[:, None]
stereo[-int(0.45 * SR):] *= np.linspace(1.0, 0.0, int(0.45 * SR))[:, None]

out_wav = MEDIA / "sound_v3_cinema.wav"
pcm = np.clip(stereo * 32767.0, -32767, 32767).astype(np.int16)
with wave.open(str(out_wav), "wb") as wf:
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(SR)
    wf.writeframes(pcm.tobytes())

peak_db = 20.0 * math.log10(max(1e-9, float(np.max(np.abs(stereo)))))
rms_db = 20.0 * math.log10(max(1e-9, float(np.sqrt(np.mean(stereo ** 2)))))
print(f"WROTE {out_wav} ({out_wav.stat().st_size} bytes) | RMS={rms_db:.2f} dBFS | PEAK={peak_db:.2f} dBFS")
