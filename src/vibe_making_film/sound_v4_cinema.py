"""Frame-locked 38.0s (1140 frames @ 30fps) high-impact ballistic foley + serene hardware score
for the v4 Cinema Film:
  - 0:00–0:04.3 (f   1..130): Accelerated 3-Shot Rapid Fire (first shot slams bullseye at 1.27s!)
  - 0:04.3–0:07.5 (f 131..225): Macro Muzzle Launch Close-Up (ball pop -> taut band -> punchy kinetic snap!)
  - 0:07.5–0:11.0 (f 226..330): Unobstructed Telephoto Bullseye Close-Up (massive double clay shatter + steel gong!)
  - 0:11.0–0:29.0 (f 331..870): ONE 18-Second Unbroken Single-Take Slow Disassembly & Seamless Reassembly
  - 0:29.0–0:38.0 (f 871..1140): 3D Printing Engineering Cutaway Blueprint, Zero-Support Build Plate & End Card
Normalized cleanly with guaranteed AAC true-peak headroom (< -2.0 dBTP).
"""
import math, wave
from pathlib import Path
import numpy as np

SR = 48000
FPS = 30.0
DURATION_S = 38.0
N_SAMPLES = int(SR * DURATION_S)

HERE = Path(__file__).resolve().parent
MEDIA = HERE / "media"
MEDIA.mkdir(parents=True, exist_ok=True)

rng = np.random.default_rng(2026123004)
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


# --- High-Impact Ballistic & Mechanical Foley ---
def trigger_pop_catch(fast=True):
    dur = 0.19 if fast else 0.30
    n = int(dur * SR); t = np.arange(n) / SR
    c1 = np.sin(2 * math.pi * 2150 * t) * np.exp(-t * 155) * 0.58
    t_pop = 0.042 if fast else 0.070
    t2 = np.maximum(0.0, t - t_pop); m2 = (t >= t_pop).astype(np.float64)
    pop = m2 * np.sin(2 * math.pi * np.cumsum(490 + 620 * (1 - np.exp(-t2 * 48))) / SR) * np.exp(-t2 * 45) * 0.68
    t_sn = 0.105 if fast else 0.175
    t3 = np.maximum(0.0, t - t_sn); m3 = (t >= t_sn).astype(np.float64)
    snap = m3 * (np.sin(2 * math.pi * 1480 * t3) * np.exp(-t3 * 95) * 0.75 +
                 np.sin(2 * math.pi * 245 * t3) * np.exp(-t3 * 62) * 0.58)
    return c1 + pop + snap


def elastic_draw(dur=0.55):
    n = int(dur * SR); t = np.arange(n) / SR; u = t / dur
    rol = np.sin(2 * math.pi * np.cumsum(215 + 370 * (u ** 1.15)) / SR) * 0.18
    nz = one_pole_lp(rng.standard_normal(n), 950.0) * 0.28
    env = (np.sin(math.pi * u) ** 0.7) * (0.35 + 0.65 * u)
    return (rol + nz) * env


def muzzle_snap_launch(macro=False):
    """High-energy elastic whip-crack + low-end air punch + projectile air zip!"""
    dur = 0.55 if macro else 0.34
    n = int(dur * SR); t = np.arange(n) / SR
    # Kinetic sub-thump from band impulse on frame
    sub = np.sin(2 * math.pi * np.cumsum(54 + 175 * np.exp(-t * 48)) / SR) * np.exp(-t * (14 if macro else 22)) * (1.25 if macro else 0.85)
    # Crisp whip-crack transient at release
    crack = one_pole_lp(rng.standard_normal(n), 4400.0) * np.exp(-t * (60 if macro else 88)) * (1.15 if macro else 0.95)
    # Rubber band twang
    f_tw = (78.0 if macro else 102.0) + 290.0 * np.exp(-t * 24.0)
    tw = np.sin(2 * math.pi * np.cumsum(f_tw) / SR) * np.exp(-t * (10.5 if macro else 14.5)) * 0.95
    # Fast projectile air-slice whoosh
    zip_f = np.linspace(1900 if macro else 1600, 380, n)
    zip_s = np.sin(2 * math.pi * np.cumsum(zip_f) / SR) * np.exp(-t * (15.0 if macro else 28.0)) * (0.55 if macro else 0.36)
    return np.tanh((sub + crack + tw + zip_s) * 1.15)


def air_incoming_zip(dur=0.22):
    n = int(dur * SR); t = np.arange(n) / SR; u = t / dur
    f = 420.0 + 1450.0 * (u ** 1.8)
    s = np.sin(2 * math.pi * np.cumsum(f) / SR) * 0.25 + one_pole_lp(rng.standard_normal(n), 2800.0) * 0.45
    return s * (u ** 1.4) * np.minimum(1.0, (1.0 - u) / 0.12)


def bullseye_shatter(closeup=False):
    """Visceral sub-bass steel plate slam + crisp clay explosion + wide stereo shard scatter!"""
    n = int(1.05 * SR); t = np.arange(n) / SR
    sub = np.sin(2 * math.pi * np.cumsum(52 + 240 * np.exp(-t * 58)) / SR) * np.exp(-t * 19) * (1.55 if closeup else 1.25)
    crack = one_pole_lp(rng.standard_normal(n), 5200.0) * np.exp(-t * 115) * (1.25 if closeup else 1.05)
    # Metallic steel target plate resonant gong + hinge rattle!
    ring = (0.56 * np.sin(2 * math.pi * 615 * t) * np.exp(-t * 3.8) +
            0.34 * np.sin(2 * math.pi * 1270 * t) * np.exp(-t * 6.0) +
            0.22 * np.sin(2 * math.pi * 2140 * t) * np.exp(-t * 9.2))
    # Stereo wide clay shard rain & crumble!
    n_l = one_pole_lp(rng.standard_normal(n), 3600.0)
    n_r = one_pole_lp(rng.standard_normal(n), 3600.0)
    sh_env = np.maximum(0.0, t - 0.012) * np.exp(-t * 8.2) * (6.2 if closeup else 4.0)
    base = sub + crack + ring
    return np.tanh((base + n_l * sh_env) * 1.04), np.tanh((base + n_r * sh_env) * 1.04)


def soft_glide(dur=0.95, f0=170.0, f1=520.0):
    n = int(dur * SR); t = np.arange(n) / SR
    env = np.sin(math.pi * t / dur) ** 1.4
    nz = one_pole_lp(rng.standard_normal(n), 920.0) * 0.60
    sw = np.sin(2 * math.pi * np.cumsum(np.linspace(f0, f1, n)) / SR) * 0.14
    return (nz + sw) * env


def metal_clink(pitch=1.0):
    n = int(0.08 * SR); t = np.arange(n) / SR
    return (0.55 * np.sin(2 * math.pi * 2450 * pitch * t) * np.exp(-t * 68) +
            0.32 * np.sin(2 * math.pi * 4120 * pitch * t) * np.exp(-t * 95) +
            one_pole_lp(rng.standard_normal(n), 3000.0) * np.exp(-t * 220) * 0.35)


def plastic_snap(pitch=1.0):
    n = int(0.070 * SR); t = np.arange(n) / SR
    f = 420 * pitch + 1380 * pitch * np.exp(-t * 110)
    return np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-t * 75) * 0.74 + one_pole_lp(rng.standard_normal(n), 2600.0) * np.exp(-t * 210) * 0.42


def screw_whirr(dur=0.45, pitch=1.0):
    n = int(dur * SR); t = np.arange(n) / SR; u = t / dur
    f_spin = (600 + 340 * u) * pitch
    ratchet = np.sin(2 * math.pi * np.cumsum(f_spin) / SR) * (0.5 + 0.5 * np.sin(2 * math.pi * 40 * t))
    nz = one_pole_lp(rng.standard_normal(n), 1950.0) * 0.30
    env = np.minimum(1.0, u / 0.15) * np.minimum(1.0, (1.0 - u) / 0.20)
    return (ratchet * 0.38 + nz) * env


def kick():
    n = int(0.20 * SR); t = np.arange(n) / SR
    return np.sin(2 * math.pi * np.cumsum(46 + 100 * np.exp(-t * 38)) / SR) * np.exp(-t * 13) * 0.58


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


# --- Understated Modern Minimalist Underscore (38.0s) ---
CHORDS = [
    (73.42, [293.66, 349.23, 440.00, 523.25]),
    (58.27, [233.08, 293.66, 349.23, 440.00]),
    (65.41, [261.63, 329.63, 392.00, 523.25]),
    (55.00, [220.00, 261.63, 329.63, 493.88]),
]
for bar in range(18):  # 0..36.0s, clean resolving chord 35.4..38.0s
    t_b = bar * 2.0
    bass_f, notes = CHORDS[bar % 4]
    if bar < 6:        # Act 1 Shooting (0..12s): polite low bed so ballistic impacts HIT HARD!
        energy = 0.075
    elif bar < 15:     # Act 2 & 3 Unbroken 18s Disassembly & Reassembly: calm steady architectural groove
        energy = 0.115
    else:              # Act 4 3D Printing Blueprints & Build Plate: clean warm resolve
        energy = 0.095
    pl, pr = pad_chord(notes, dur=2.0)
    add_stereo(t_b, pl, pr, gain=energy * 0.72)
    for beat in range(4):
        tb = t_b + beat * 0.5
        if beat in (0, 2):
            add_mono(tb, kick(), gain=energy * 1.15)
        if beat in (0, 2, 3):
            add_mono(tb, pluck(bass_f, 0.45), gain=energy * 0.90)
        nf = notes[(bar + beat) % len(notes)]
        add_mono(tb + 0.25, pluck(nf, 0.32), gain=energy * 0.54, pan=-0.24 if beat % 2 == 0 else 0.24)

pl_e, pr_e = pad_chord([293.66, 440.00, 587.33, 880.00], dur=2.5)
add_stereo(35.40, pl_e, pr_e, gain=0.10)
add_mono(35.38, metal_clink(1.26), gain=0.26, pan=0.0)


# ===========================================================================
# EXACT V4 FRAME-LOCKED FOLEY TIMELINE (Frames 1..1140 @ 30fps)
# ===========================================================================
# SHOT 1 (f 1..130): ACCELERATED 3-SHOT RAPID FIRE!
# Shot #1 (f=4..38 — hits in 1.27s!)
add_mono(ft(4),  trigger_pop_catch(True), gain=0.60, pan=-0.20)
add_mono(ft(12), elastic_draw(0.55), gain=0.52, pan=-0.22)
add_mono(ft(32), muzzle_snap_launch(False), gain=0.92, pan=-0.24)
sl, sr = bullseye_shatter(False)
add_stereo(ft(38), sl, sr, gain=1.02)

# Shot #2 (f=46..75)
add_mono(ft(46), trigger_pop_catch(True), gain=0.58, pan=-0.20)
add_mono(ft(53), elastic_draw(0.48), gain=0.50, pan=-0.22)
add_mono(ft(70), muzzle_snap_launch(False), gain=0.90, pan=-0.24)
sl, sr = bullseye_shatter(False)
add_stereo(ft(75), sl, sr, gain=1.00)

# Shot #3 (f=84..112)
add_mono(ft(84),  trigger_pop_catch(True), gain=0.58, pan=-0.20)
add_mono(ft(91),  elastic_draw(0.45), gain=0.50, pan=-0.22)
add_mono(ft(107), muzzle_snap_launch(False), gain=0.92, pan=-0.24)
sl, sr = bullseye_shatter(False)
add_stereo(ft(112), sl, sr, gain=1.04)

# SHOT 2 (f 131..225): MACRO MUZZLE LAUNCH CLOSE-UP!
add_mono(ft(135), trigger_pop_catch(False), gain=0.72, pan=-0.10)
add_mono(ft(150), elastic_draw(0.74), gain=0.64, pan=-0.12)
add_mono(ft(176), muzzle_snap_launch(True), gain=1.18, pan=0.05)  # MASSIVE macro band snap & muzzle burst!

# SHOT 3 (f 226..330): UNOBSTRUCTED TELEPHOTO BULLSEYE CLOSE-UP (DOUBLE IMPACT SLAM!)
add_mono(ft(235), air_incoming_zip(0.24), gain=0.52, pan=-0.35)
sl, sr = bullseye_shatter(True)
add_stereo(ft(243), sl, sr, gain=1.22)
add_mono(ft(278), air_incoming_zip(0.24), gain=0.52, pan=-0.35)
sl, sr = bullseye_shatter(True)
add_stereo(ft(286), sl, sr, gain=1.24)

# SHOT 4 (f 331..870): ONE UNBROKEN 18-SECOND SINGLE-TAKE SLOW DISASSEMBLY & REASSEMBLY!
# Disassembly (f 331..630)
add_mono(ft(354), soft_glide(1.3, 210, 440), gain=0.30, pan=0.0)   # Layer 1: Mag glides down
add_mono(ft(358), plastic_snap(0.88), gain=0.28, pan=0.0)
add_mono(ft(424), soft_glide(1.4, 240, 580), gain=0.32, pan=0.0)   # Layer 2: Pouch, fork & flush rollers out
add_mono(ft(448), metal_clink(1.16), gain=0.28, pan=-0.28)
add_mono(ft(456), metal_clink(1.24), gain=0.28, pan=0.28)
add_mono(ft(504), screw_whirr(0.65, 0.88), gain=0.24, pan=0.0)     # Layer 3: 6x M3 bolts spin out
add_mono(ft(526), soft_glide(1.3, 190, 490), gain=0.30, pan=0.0)   # Grip clamshells open smoothly

# Seamless Reassembly (f 631..870)
add_mono(ft(640), plastic_snap(0.95), gain=0.34, pan=0.0)          # 04 & 09 glide into back shell
add_mono(ft(664), plastic_snap(1.28), gain=0.32, pan=0.10)         # Trigger bow-spring flex check
add_mono(ft(680), plastic_snap(0.76), gain=0.44, pan=0.0)          # Front shell seats closed
add_mono(ft(682), screw_whirr(0.65, 0.98), gain=0.28, pan=0.0)     # 6x M3 bolts tighten
add_mono(ft(726), plastic_snap(0.74), gain=0.46, pan=0.0)          # Compact fork locks on
add_mono(ft(730), screw_whirr(0.50, 0.88), gain=0.28, pan=-0.12)   # 2x M4 cross-bolts
add_mono(ft(752), metal_clink(1.18), gain=0.36, pan=-0.30)         # Left Ø17.6mm roller + MR84ZZ
add_mono(ft(758), metal_clink(1.24), gain=0.36, pan=0.30)          # Right Ø17.6mm roller + MR84ZZ
add_mono(ft(762), screw_whirr(0.48, 1.06), gain=0.26, pan=0.0)     # M4 roller axles & anchor bolts
add_mono(ft(788), plastic_snap(1.12), gain=0.36, pan=0.0)          # Top pouch & bands snap on
add_mono(ft(816), plastic_snap(1.15), gain=0.36, pan=0.0)          # Mag dovetail baseplate seats
add_mono(ft(828), soft_glide(0.68, 230, 540), gain=0.26, pan=0.0)  # X-Ray magazine glides up
add_mono(ft(852), plastic_snap(0.94), gain=0.58, pan=0.0)          # CRISP FINAL MAGAZINE CLICK-LOCK!

# ACT 4 (f 871..1140): 3D PRINTING BLUEPRINTS & ZERO-SUPPORT BUILD PLATE
add_mono(ft(871), soft_glide(0.45, 300, 880), gain=0.24, pan=0.0)
add_mono(ft(967), soft_glide(0.45, 340, 960), gain=0.24, pan=0.0)
add_mono(ft(973), metal_clink(1.32), gain=0.22, pan=0.0)

# ===========================================================================
# MASTER BUS: ANTI-ISP FILTER + SAFE PEAK LIMITER (GUARANTEED < -2.0 dBTP!)
# ===========================================================================
L_f = one_pole_lp(one_pole_lp(L, 11000.0), 11000.0)
R_f = one_pole_lp(one_pole_lp(R, 11000.0), 11000.0)
stereo = np.stack([L_f, R_f], axis=1)
rms = float(np.sqrt(np.mean(stereo ** 2)))
if rms > 1e-6:
    stereo *= (0.135 / rms)
knee, ceil = 0.42, 0.64
mag = np.abs(stereo)
over = np.maximum(0.0, mag - knee)
stereo = np.where(mag > knee, np.sign(stereo) * (knee + (ceil - knee) * np.tanh(over / (ceil - knee))), stereo)

stereo[:int(0.02 * SR)] *= np.linspace(0.0, 1.0, int(0.02 * SR))[:, None]
stereo[-int(0.48 * SR):] *= np.linspace(1.0, 0.0, int(0.48 * SR))[:, None]

out_wav = MEDIA / "sound_v4_cinema.wav"
pcm = np.clip(stereo * 32767.0, -32767, 32767).astype(np.int16)
with wave.open(str(out_wav), "wb") as wf:
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(SR)
    wf.writeframes(pcm.tobytes())

peak_db = 20.0 * math.log10(max(1e-9, float(np.max(np.abs(stereo)))))
rms_db = 20.0 * math.log10(max(1e-9, float(np.sqrt(np.mean(stereo ** 2)))))
print(f"WROTE {out_wav} ({out_wav.stat().st_size} bytes) | RMS={rms_db:.2f} dBFS | PEAK={peak_db:.2f} dBFS")
