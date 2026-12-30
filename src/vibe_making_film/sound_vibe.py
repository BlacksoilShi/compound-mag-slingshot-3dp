"""Single-clock 120 BPM stereo soundtrack + synced mechanical foley for the 32s Vibe Making Promo Film.
Run with Blender's bundled Python (which includes numpy):
  "/Applications/Blender 5.3.app/Contents/MacOS/Blender" --background --python-exit-code 1 --python sound_vibe.py
Writes:
  - media/sound_vibe.wav (48 kHz 16-bit stereo, normalized to ~ -15 LUFS / < -1.5 dBTP)
  - kit_times.json (exact frame & second cues shared by picture and sound)
"""
import json, math, os, wave
from pathlib import Path
import numpy as np

SR = 48000
FPS = 30
BPM = 120.0
BEAT_S = 60.0 / BPM  # 0.500 s = 15 frames
DURATION_S = 32.0
N_SAMPLES = int(SR * DURATION_S)

HERE = Path(__file__).resolve().parent
MEDIA = HERE / "media"
MEDIA.mkdir(parents=True, exist_ok=True)

rng = np.random.default_rng(20261230)
L = np.zeros(N_SAMPLES, dtype=np.float64)
R = np.zeros(N_SAMPLES, dtype=np.float64)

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

def key_click(pitch=1.0):
    n = int(0.024 * SR)
    t = np.arange(n) / SR
    body = np.sin(2 * math.pi * (1450 * pitch) * t) * np.exp(-t * 210)
    snap = rng.standard_normal(n) * np.exp(-t * 420) * 0.55
    thock = np.sin(2 * math.pi * (280 * pitch) * t) * np.exp(-t * 140) * 0.45
    return body * 0.45 + snap + thock

def mech_click(f_hi=2200.0, f_lo=520.0, dur=0.055):
    n = int(dur * SR)
    t = np.arange(n) / SR
    freq = f_lo + (f_hi - f_lo) * np.exp(-t * 90)
    phase = 2 * math.pi * np.cumsum(freq) / SR
    s = np.sin(phase) * np.exp(-t * 75)
    burst = rng.standard_normal(n) * np.exp(-t * 260) * 0.35
    return s * 0.7 + burst

def whoosh(dur=0.28, f0=320.0, f1=1600.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    env = np.sin(math.pi * (t / dur)) ** 1.4
    noise = rng.standard_normal(n)
    lp = one_pole_lp(noise, 1400.0)
    tone = np.sin(2 * math.pi * np.cumsum(np.linspace(f0, f1, n)) / SR) * 0.16
    return (lp * 0.9 + tone) * env

def kick_drum():
    n = int(0.24 * SR)
    t = np.arange(n) / SR
    f = 48.0 + 115.0 * np.exp(-t * 36.0)
    ph = 2 * math.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t * 11.5)
    click = np.sin(2 * math.pi * 1200 * t) * np.exp(-t * 240.0) * 0.25
    return np.tanh((body + click) * 1.35) * 0.85

def rim_tick(bright=1.0):
    n = int(0.055 * SR)
    t = np.arange(n) / SR
    s = (np.sin(2 * math.pi * 1780 * bright * t) * 0.55 +
         np.sin(2 * math.pi * 3120 * bright * t) * 0.30) * np.exp(-t * 95.0)
    nz = rng.standard_normal(n) * np.exp(-t * 190.0) * 0.25
    return s + nz

def hihat(open_hat=False):
    dur = 0.11 if open_hat else 0.038
    n = int(dur * SR)
    t = np.arange(n) / SR
    nz = rng.standard_normal(n)
    # Crude highpass via difference
    hp = np.diff(nz, prepend=0.0)
    return hp * np.exp(-t * (28.0 if open_hat else 110.0)) * 0.22

def synth_pluck(freq, dur=0.45, bright=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = (0.58 * np.sin(2 * math.pi * freq * t) +
         0.26 * np.sin(2 * math.pi * freq * 2.0 * t) * np.exp(-t * (5.5 / bright)) +
         0.12 * np.sin(2 * math.pi * freq * 3.0 * t) * np.exp(-t * (11.0 / bright)) +
         0.06 * np.sin(2 * math.pi * freq * 4.0 * t) * np.exp(-t * 16.0))
    att = np.minimum(1.0, t / 0.006)
    dec = np.exp(-t * (4.2 / max(0.35, dur)))
    return s * att * dec

def warm_pad(freqs, dur=2.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    sl = np.zeros(n)
    sr = np.zeros(n)
    for idx, f in enumerate(freqs):
        det = 1.0 + (idx - 1.5) * 0.0022
        sl += np.sin(2 * math.pi * f * det * t) + 0.22 * np.sin(2 * math.pi * f * 2.0 * det * t)
        sr += np.sin(2 * math.pi * f / det * t) + 0.22 * np.sin(2 * math.pi * f * 2.0 / det * t)
    env = np.minimum(1.0, t / 0.14) * np.minimum(1.0, (dur - t) / 0.22)
    return (sl / len(freqs)) * env, (sr / len(freqs)) * env

def ball_pop_and_cloth_catch():
    n = int(0.18 * SR)
    t = np.arange(n) / SR
    # Crisp rising spring pop + soft muted woven fabric thump 45ms later
    f_pop = 460.0 + 520.0 * (1.0 - np.exp(-t * 45.0))
    pop = np.sin(2 * math.pi * np.cumsum(f_pop) / SR) * np.exp(-t * 48.0) * 0.55
    t2 = np.maximum(0.0, t - 0.032)
    mask2 = (t >= 0.032).astype(np.float64)
    thump = mask2 * np.sin(2 * math.pi * 165.0 * t2) * np.exp(-t2 * 38.0) * 0.72
    fabric = mask2 * one_pole_lp(rng.standard_normal(n), 950.0) * np.exp(-t2 * 52.0) * 0.55
    return pop + thump + fabric

def elastic_draw_swell(dur=2.4):
    n = int(dur * SR)
    t = np.arange(n) / SR
    u = t / dur
    # Subtle roller bearing spin hum + stretching elastic tension harmonic
    f_spin = 180.0 + 260.0 * (u ** 1.3)
    spin = np.sin(2 * math.pi * np.cumsum(f_spin) / SR) * 0.08
    nz = one_pole_lp(rng.standard_normal(n), 700.0) * 0.16
    env = np.sin(math.pi * u) ** 0.8 * (0.4 + 0.6 * u)
    return (spin + nz) * env

def release_snap():
    n = int(0.32 * SR)
    t = np.arange(n) / SR
    # Crisp band snap + low twang release
    f_tw = 95.0 + 220.0 * np.exp(-t * 22.0)
    tw = np.sin(2 * math.pi * np.cumsum(f_tw) / SR) * np.exp(-t * 14.0) * 0.82
    whip = rng.standard_normal(n) * np.exp(-t * 85.0) * 0.65
    return np.tanh((tw + whip) * 1.2) * 0.85

# ===========================================================================
# 1) MUSICAL BED (D minor / F major modern hardware-design pulse, 120 BPM)
#    Bars 0..14.25 (0.0s -> 28.50s), then CLEAN SILENCE BEFORE THE NAME!
# ===========================================================================
# Chords (2s per bar): Dm9 -> Bbmaj7 -> C6 -> Am7 (repeats with rising energy!)
CHORDS = [
    (73.42, [293.66, 349.23, 440.00, 523.25, 659.25]),  # Dm9
    (58.27, [233.08, 293.66, 349.23, 440.00, 523.25]),  # Bbmaj7
    (65.41, [261.63, 329.63, 392.00, 440.00, 523.25]),  # C6
    (55.00, [220.00, 261.63, 329.63, 392.00, 493.88]),  # Am7
]
ARP_PAT = [0, 2, 3, 4, 2, 3, 1, 2]  # 8 eighth-notes per bar (0.25s step)

for bar in range(15):
    t_bar = bar * 2.0
    if t_bar >= 28.50:
        break
    bass_f, notes = CHORDS[bar % len(CHORDS)]
    bar_dur = min(2.0, 28.50 - t_bar)

    # Energy contour: quiet typing intro -> building iteration groove -> full hero action -> tight build plate -> sudden stop at 28.5s!
    if bar < 1:
        pad_g, arp_g, drum_g, bass_g = 0.06, 0.05, 0.0, 0.0
    elif bar == 1:
        pad_g, arp_g, drum_g, bass_g = 0.09, 0.09, 0.16, 0.12
    elif bar < 7:  # Act 2 iteration groove (4.0s .. 14.0s)
        pad_g, arp_g, drum_g, bass_g = 0.11, 0.13, 0.24, 0.20
    elif bar < 12:  # Act 3 Cycles hero footage peak (14.0s .. 24.0s)
        pad_g, arp_g, drum_g, bass_g = 0.14, 0.16, 0.30, 0.25
    else:  # Act 4 print & web sprint (24.0s .. 28.5s)
        pad_g, arp_g, drum_g, bass_g = 0.12, 0.14, 0.26, 0.22

    # Warm stereo pad
    pl, pr = warm_pad(notes[:4], dur=bar_dur)
    add_stereo(t_bar, pl, pr, gain=pad_g)

    # Bass pulse on beats 1 and 3 (and syncopated 3.5 in peak bars)
    if bass_g > 0:
        for b_off, dur_b, g_mul in [(0.0, 0.65, 1.0), (1.0, 0.55, 0.85), (1.5, 0.42, 0.72)]:
            tb = t_bar + b_off
            if tb < 28.45:
                add_mono(tb, synth_pluck(bass_f, dur=dur_b, bright=0.65), gain=bass_g * g_mul, pan=0.0)

    # Crisp plucky arpeggio (alternating stereo width)
    if arp_g > 0:
        for step in range(8):
            ts = t_bar + step * 0.25
            if ts >= 28.45:
                break
            nf = notes[ARP_PAT[step] % len(notes)]
            pan = -0.32 if step % 2 == 0 else 0.32
            add_mono(ts, synth_pluck(nf, dur=0.32, bright=1.15), gain=arp_g * (1.0 if step % 2 == 0 else 0.78), pan=pan)

    # Minimal tactile drum kit (tight kick + architectural rim + micro hi-hats)
    if drum_g > 0:
        for beat in range(4):
            tb = t_bar + beat * 0.5
            if tb >= 28.45:
                break
            if beat in (0, 2):
                add_mono(tb, kick_drum(), gain=drum_g * 0.95, pan=0.0)
            if beat in (1, 3):
                add_mono(tb, rim_tick(1.0 + 0.06 * (beat == 3)), gain=drum_g * 0.72, pan=-0.12 if beat == 1 else 0.12)
            # 8th-note micro hi-hats
            add_mono(tb, hihat(False), gain=drum_g * 0.42, pan=0.25)
            if tb + 0.25 < 28.45:
                add_mono(tb + 0.25, hihat(beat == 3), gain=drum_g * 0.34, pan=-0.22)

# Hard clean musical gate fade right into the 28.50s silence-before-name!
gate_start = int(28.44 * SR)
gate_end = int(28.50 * SR)
L[gate_start:gate_end] *= np.linspace(1.0, 0.0, gate_end - gate_start)
R[gate_start:gate_end] *= np.linspace(1.0, 0.0, gate_end - gate_start)

# ===========================================================================
# 2) SYNCED VIBE MAKING FOLEY EVENTS (ON THE EXACT SAME CLOCK AS THE VIDEO!)
# ===========================================================================
# Act 1 (0.2s .. 2.3s): Rapid tactile mechanical keyboard typing of the prompt
typing_times = np.linspace(0.22, 2.22, 26)
for idx, tt in enumerate(typing_times):
    add_mono(tt, key_click(0.92 + 0.18 * ((idx * 7) % 5) / 4.0), gain=0.22, pan=rng.uniform(-0.28, 0.28))
# Enter key press -> CAD build kickoff at 2.45s!
add_mono(2.45, mech_click(1600, 340, 0.08), gain=0.38, pan=0.0)
add_mono(2.88, whoosh(0.26, 260, 1280), gain=0.26, pan=0.0)  # Exploded CAD reveal at 3.0s

# Act 2A (5.0s): Transition to cutaway + audit counter ticks + PASS chime at 6.6s
add_mono(4.92, whoosh(0.24, 300, 1150), gain=0.22, pan=-0.15)
for k in range(8):
    add_mono(5.35 + k * 0.13, rim_tick(1.35 + k * 0.04), gain=0.14, pan=0.25)
add_mono(6.60, synth_pluck(587.33, 0.65, 1.3), gain=0.24, pan=-0.2)
add_mono(6.68, synth_pluck(880.00, 0.75, 1.3), gain=0.24, pan=0.2)

# Act 2B (8.0s): Feedback toast + 3-stage shrink wipes (v1.0 -> v1.5 at 9.2s -> v2.0 at 10.2s)
add_mono(8.00, mech_click(2400, 720, 0.05), gain=0.30, pan=0.0)
add_mono(9.12, whoosh(0.22, 340, 1450), gain=0.26, pan=-0.2)
add_mono(9.20, mech_click(1950, 560, 0.055), gain=0.28, pan=0.0)
add_mono(10.12, whoosh(0.22, 420, 1750), gain=0.28, pan=0.2)
add_mono(10.20, mech_click(2600, 680, 0.06), gain=0.34, pan=0.0)
add_mono(10.25, synth_pluck(783.99, 0.55, 1.25), gain=0.22, pan=0.0)

# Act 2C (11.5s): Woven cloth macro zoom + honest physics note
add_mono(11.42, whoosh(0.26, 260, 980), gain=0.22, pan=0.0)
add_mono(12.20, mech_click(1800, 520, 0.05), gain=0.20, pan=-0.2)

# Act 3 (15.0s .. 24.5s): Full-bleed Cycles woven-pouch hero action foley!
# Clip 1 starts at 15.0s (woven f=1..75): ball pops f=6 (15.20s), contacts cloth f=22 (15.73s)!
add_mono(14.92, whoosh(0.24, 300, 1500), gain=0.26, pan=0.0)
add_mono(15.69, ball_pop_and_cloth_catch(), gain=0.52, pan=0.0)

# Clip 2 starts at 17.5s (woven f=228..437):
#   - Ball pops f=233 (17.67s) & contacts beneath woven pouch f=258 (18.50s)!
#   - Continuous draw f=313..396 (20.33s .. 23.10s)!
#   - Snap release f=415 (23.73s)!
add_mono(17.50, mech_click(2100, 620, 0.05), gain=0.22, pan=0.0)
add_mono(18.47, ball_pop_and_cloth_catch(), gain=0.58, pan=0.0)
add_mono(20.35, elastic_draw_swell(2.65), gain=0.45, pan=0.0)
add_mono(23.72, release_snap(), gain=0.62, pan=0.0)

# Act 4 (24.5s .. 28.5s): Build plate + live web demo
add_mono(24.44, whoosh(0.22, 320, 1300), gain=0.24, pan=0.0)
add_mono(24.52, mech_click(2200, 580, 0.05), gain=0.26, pan=0.0)
add_mono(26.94, whoosh(0.20, 380, 1450), gain=0.22, pan=0.0)
add_mono(27.02, mech_click(2500, 680, 0.05), gain=0.26, pan=0.0)

# Act 4 End Card (28.50s .. 32.0s): SILENCE BEFORE THE NAME -> crisp single lock + resonant harmonic at 28.72s!
add_mono(28.72, mech_click(2800, 620, 0.065), gain=0.36, pan=0.0)
cl, cr = warm_pad([293.66, 440.00, 587.33, 880.00], dur=2.6)
add_stereo(28.74, cl, cr, gain=0.14)
add_mono(28.74, synth_pluck(587.33, 1.8, 1.2), gain=0.22, pan=-0.18)
add_mono(28.82, synth_pluck(880.00, 1.9, 1.2), gain=0.20, pan=0.18)

# ===========================================================================
# 3) NORMALIZE TO ~ -15.0 LUFS WITH TRUE PEAK < -1.8 dBTP (Anti-ISP Bus Filter)
# ===========================================================================
# Gentle 11 kHz 2-pass low-pass removes Nyquist inter-sample peaks from synthetic noise clicks
L_f = one_pole_lp(one_pole_lp(L, 11000.0), 11000.0)
R_f = one_pole_lp(one_pole_lp(R, 11000.0), 11000.0)
stereo = np.stack([L_f, R_f], axis=1)
rms = float(np.sqrt(np.mean(stereo ** 2)))
if rms > 1e-6:
    stereo *= (0.145 / rms)
knee = 0.48
ceil = 0.72
mag = np.abs(stereo)
over = np.maximum(0.0, mag - knee)
limited = np.where(mag > knee, np.sign(stereo) * (knee + (ceil - knee) * np.tanh(over / (ceil - knee))), stereo)
stereo = limited

# Smooth 20ms head/tail fades
fade_n = int(0.02 * SR)
stereo[:fade_n] *= np.linspace(0.0, 1.0, fade_n)[:, None]
stereo[-fade_n:] *= np.linspace(1.0, 0.0, fade_n)[:, None]

peak_db = 20.0 * math.log10(max(1e-9, float(np.max(np.abs(stereo)))))
rms_db = 20.0 * math.log10(max(1e-9, float(np.sqrt(np.mean(stereo ** 2)))))

out_wav = MEDIA / "sound_vibe.wav"
pcm = np.clip(stereo * 32767.0, -32767, 32767).astype(np.int16)
with wave.open(str(out_wav), "wb") as wf:
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(SR)
    wf.writeframes(pcm.tobytes())

cues = {
    "fps": FPS,
    "bpm": BPM,
    "duration_s": DURATION_S,
    "total_frames": int(DURATION_S * FPS),
    "rms_dbfs": round(rms_db, 2),
    "peak_dbfs": round(peak_db, 2),
    "acts": {
        "prompt_start": 0,
        "exploded_reveal": 90,
        "audit_cutaway": 150,
        "audit_pass_chime": 198,
        "shrink_v10": 240,
        "shrink_v15": 276,
        "shrink_v20": 306,
        "woven_macro": 345,
        "hero_clip1_start": 450,
        "hero_clip1_contact": 471,
        "hero_clip2_start": 525,
        "hero_clip2_contact": 555,
        "hero_clip2_draw_start": 610,
        "hero_clip2_release": 712,
        "build_plate": 735,
        "web_demo": 810,
        "silence_end_card": 855,
        "name_lock": 862,
    },
}
(HERE / "kit_times.json").write_text(json.dumps(cues, indent=2), encoding="utf-8")
print(f"WROTE {out_wav} ({out_wav.stat().st_size} bytes) | RMS={rms_db:.2f} dBFS | PEAK={peak_db:.2f} dBFS")
