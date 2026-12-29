"""Synthesize frame-accurate mechanical & shooting foley audio (44.1 kHz stereo WAV)
matching every action in `build_animation.py` (720 frames @ 30 fps = 24.0 s).
"""
from __future__ import annotations

import math
import wave
from pathlib import Path

import numpy as np

SR = 44100
FPS = 30.0
TOTAL_FRAMES = 720
N_SAMPLES = int((TOTAL_FRAMES / FPS) * SR)

QA_DIR = Path("/Volumes/workspace/ai/物理学/.qa/print_functional")
QA_DIR.mkdir(parents=True, exist_ok=True)
OUT_WAV = QA_DIR / "foley_track.wav"

rng = np.random.default_rng(42)
L = np.zeros(N_SAMPLES, dtype=np.float64)
R = np.zeros(N_SAMPLES, dtype=np.float64)


def add_sig(frame: float, sig: np.ndarray, gain: float = 1.0, pan: float = 0.0):
    """Mix mono signal `sig` at exact frame time with stereo pan (-1..+1)."""
    i0 = int(round((frame / FPS) * SR))
    if i0 >= N_SAMPLES:
        return
    i1 = min(N_SAMPLES, i0 + len(sig))
    if i1 <= 0:
        return
    s0 = max(0, -i0)
    d0 = max(0, i0)
    chunk = sig[s0 : s0 + (i1 - d0)] * gain
    gl = math.sqrt(0.5 * (1.0 - pan))
    gr = math.sqrt(0.5 * (1.0 + pan))
    L[d0:i1] += chunk * gl
    R[d0:i1] += chunk * gr


def synth_click(dur=0.055, f_hi=2400.0, f_lo=520.0, decay=75.0, metallic=0.35):
    t = np.arange(int(dur * SR)) / SR
    env = np.exp(-decay * t)
    noise = rng.standard_normal(len(t)) * np.exp(-160.0 * t)
    body = np.sin(2 * np.pi * f_lo * t) * np.exp(-45.0 * t)
    ring = (np.sin(2 * np.pi * f_hi * t) + 0.5 * np.sin(2 * np.pi * f_hi * 1.47 * t)) * metallic
    return (0.45 * noise + 0.55 * body + ring) * env


def synth_screw_spin(dur=0.45, f0=360.0, f1=620.0):
    t = np.arange(int(dur * SR)) / SR
    freq = np.linspace(f0, f1, len(t))
    phase = 2 * np.pi * np.cumsum(freq) / SR
    # Soft micro-ratchet pulse envelope
    pulses = 0.55 + 0.45 * np.sin(2 * np.pi * 24.0 * t)
    env = np.sin(np.pi * t / dur) ** 0.7
    sig = (0.35 * np.sin(phase) + 0.20 * np.sin(2.3 * phase) + 0.12 * rng.standard_normal(len(t))) * pulses * env
    # Final crisp tight stop click at end!
    clk = synth_click(0.04, 2800.0, 680.0, 90.0, 0.5)
    sig[-len(clk):] += clk * 0.65
    return sig


def synth_clay_drop(pitch_mul=1.0):
    t = np.arange(int(0.07 * SR)) / SR
    # Warm resonant hollow-tube clay clack
    f1 = 760.0 * pitch_mul
    f2 = 1480.0 * pitch_mul
    sig = (0.65 * np.sin(2 * np.pi * f1 * t) * np.exp(-55.0 * t)
           + 0.35 * np.sin(2 * np.pi * f2 * t) * np.exp(-95.0 * t)
           + 0.25 * rng.standard_normal(len(t)) * np.exp(-210.0 * t))
    return sig


def synth_band_stretch(dur=1.0):
    t = np.arange(int(dur * SR)) / SR
    # Subtle rising latex tension creak/hum
    f = np.linspace(95.0, 210.0, len(t))
    phase = 2 * np.pi * np.cumsum(f) / SR
    env = (t / dur) ** 1.3 * np.exp(-0.5 * (t / dur))
    tex = np.sin(phase) * 0.35 + np.sin(2.05 * phase) * 0.20 + 0.10 * rng.standard_normal(len(t))
    # Smooth lowpass via moving average
    k = np.ones(18) / 18.0
    tex = np.convolve(tex, k, mode="same")
    return tex * env


def synth_band_twang(dur=0.38):
    t = np.arange(int(dur * SR)) / SR
    # Explosive elastic whip-snap + pitch-dropping rubber twang!
    f_twang = 115.0 + 185.0 * np.exp(-16.0 * t)
    ph = 2 * np.pi * np.cumsum(f_twang) / SR
    snap_noise = rng.standard_normal(len(t)) * np.exp(-42.0 * t)
    whoosh = np.convolve(rng.standard_normal(len(t)), np.ones(10) / 10.0, mode="same") * np.exp(-14.0 * t) * (1 - np.exp(-80.0 * t))
    twang = (np.sin(ph) + 0.45 * np.sin(2.0 * ph)) * np.exp(-9.5 * t)
    return 0.75 * snap_noise + 0.45 * whoosh + 0.65 * twang


def synth_target_hit(dur=0.75):
    t = np.arange(int(dur * SR)) / SR
    # Punchy impact thud + shattered clay crackle + ringing hinged metal target plate!
    thud = np.sin(2 * np.pi * (140.0 * np.exp(-18.0 * t) + 55.0) * t) * np.exp(-24.0 * t)
    crackle = rng.standard_normal(len(t)) * np.exp(-55.0 * t)
    # Metallic plate ping (inharmonic partials)
    clang = (0.50 * np.sin(2 * np.pi * 645.0 * t) * np.exp(-5.2 * t)
             + 0.32 * np.sin(2 * np.pi * 1190.0 * t) * np.exp(-7.5 * t)
             + 0.18 * np.sin(2 * np.pi * 1840.0 * t) * np.exp(-10.0 * t))
    return 0.85 * thud + 0.55 * crackle + 0.42 * clang


# --- Act 1: Grip & Fork Assembly ---
for i in range(6):
    add_sig(18 + i * 3, synth_click(0.045, 3600.0 + i * 120, 900.0, 90.0, 0.7), 0.25, -0.15)
add_sig(41, synth_click(0.06, 1800.0, 420.0, 65.0, 0.2), 0.45, -0.25)   # MagCatch seat
add_sig(48, synth_click(0.055, 2200.0, 500.0, 70.0, 0.22), 0.45, 0.20)  # 09 FeedTrigger seat
add_sig(56, synth_click(0.05, 2750.0, 620.0, 82.0, 0.30), 0.46, 0.22)   # 09 FeedTrigger test click!
add_sig(84, synth_click(0.08, 1200.0, 260.0, 45.0, 0.18), 0.60, 0.0)    # Grip_Front snap shut
add_sig(84, synth_screw_spin(0.65, 340.0, 580.0), 0.30, -0.1)           # 6x M3 bolts spin
add_sig(127, synth_click(0.09, 1100.0, 220.0, 40.0, 0.25), 0.65, 0.0)   # Fork seat thud
add_sig(128, synth_screw_spin(0.60, 280.0, 490.0), 0.34, 0.0)           # 2x M4 joint bolts

# --- Act 2: Feed Collar & Flat Band Clamps ---
add_sig(176, synth_click(0.06, 2200.0, 520.0, 70.0, 0.15), 0.50, 0.0)   # Mint FeedCollar pop-in
add_sig(222, synth_click(0.06, 1500.0, 380.0, 65.0, 0.20), 0.40, -0.15) # BandClamp L
add_sig(228, synth_click(0.06, 1500.0, 380.0, 65.0, 0.20), 0.40,  0.15) # BandClamp R
add_sig(224, synth_screw_spin(0.55, 320.0, 540.0), 0.32, 0.0)           # 2x M4x12 clamp bolts

# --- Act 3: Hollow Magazine, Loading & Insertion ---
add_sig(301, synth_click(0.06, 1700.0, 440.0, 70.0, 0.20), 0.35, 0.0)   # Follower in
add_sig(325, synth_click(0.06, 1900.0, 480.0, 65.0, 0.22), 0.48, 0.0)   # Baseplate slide home
add_sig(332, synth_click(0.055, 3100.0, 760.0, 85.0, 0.45), 0.58, 0.0)  # Glock lock pin CLICK!
add_sig(337, synth_band_stretch(0.32), 0.22, 0.0)                        # Pull follower down
# 6 Clay Balls dropping in with rising pitch!
for i in range(6):
    add_sig(353 + i * 7, synth_clay_drop(0.92 + i * 0.065), 0.52, -0.05)
add_sig(394, synth_click(0.05, 1600.0, 420.0, 70.0, 0.20), 0.38, 0.0)   # Spring seats stack
# Magazine inserts + CATCH LOCK CLICK + 09 FeedTrigger PULL #1 + Ball #0 POP!
add_sig(421, synth_click(0.075, 3200.0, 620.0, 72.0, 0.55), 0.78, -0.15)
add_sig(438, synth_click(0.055, 2900.0, 660.0, 82.0, 0.42), 0.72,  0.22) # 09 Trigger squeeze CLICK!
add_sig(445, synth_clay_drop(1.40), 0.62, 0.0)                           # Ball #0 pops into Collar!
add_sig(453, synth_click(0.045, 2400.0, 540.0, 85.0, 0.28), 0.44,  0.22) # 09 Trigger return snap!

# --- Act 4: Two Trigger-Fed Rapid-Fire Shots! ---
# Shot 1
add_sig(484, synth_click(0.05, 2000.0, 540.0, 75.0, 0.15), 0.45, -0.25)  # Pluck ball #0
add_sig(496, synth_band_stretch(1.00), 0.32, -0.35)                      # Full draw tension
add_sig(530, synth_band_twang(0.42), 0.85, -0.30)                        # RELEASE TWANG!
add_sig(539, synth_target_hit(0.85), 0.92,  0.48)                        # BULLSEYE IMPACT 1!

# Shot 2 (Pull 09 Trigger -> Ball #1 Pops -> Draw & Fire!)
add_sig(570, synth_click(0.055, 2950.0, 670.0, 82.0, 0.45), 0.75,  0.15) # 09 Trigger PULL #2 CLICK!
add_sig(577, synth_clay_drop(1.45), 0.62, -0.10)                         # Ball #1 pops into Collar!
add_sig(583, synth_click(0.045, 2400.0, 540.0, 85.0, 0.25), 0.40,  0.15) # 09 Trigger return!
add_sig(590, synth_click(0.05, 2050.0, 560.0, 75.0, 0.15), 0.45, -0.25)  # Pluck ball #1
add_sig(598, synth_band_stretch(0.82), 0.34, -0.35)                      # Fast draw tension
add_sig(626, synth_band_twang(0.42), 0.88, -0.30)                        # RELEASE TWANG 2!
add_sig(634, synth_target_hit(0.90), 0.95,  0.48)                        # BULLSEYE IMPACT 2!

# Outro: Side-button click & magazine eject!
add_sig(685, synth_click(0.06, 2900.0, 620.0, 80.0, 0.45), 0.65, -0.20)
add_sig(694, synth_click(0.07, 1300.0, 320.0, 55.0, 0.25), 0.42, 0.0)

# Soft limiter & normalize cleanly to -1.5 dBFS
peak = max(np.max(np.abs(L)), np.max(np.abs(R)), 1e-6)
scale = 0.84 / peak
L_i16 = np.clip(np.tanh(L * scale * 1.15) * 32767.0, -32767, 32767).astype(np.int16)
R_i16 = np.clip(np.tanh(R * scale * 1.15) * 32767.0, -32767, 32767).astype(np.int16)
stereo = np.empty(N_SAMPLES * 2, dtype=np.int16)
stereo[0::2] = L_i16
stereo[1::2] = R_i16

with wave.open(str(OUT_WAV), "wb") as wf:
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(SR)
    wf.writeframes(stereo.tobytes())

print(f"FOLEY AUDIO SAVED: {OUT_WAV} ({OUT_WAV.stat().st_size:,} bytes, {TOTAL_FRAMES/FPS:.1f}s stereo 44.1kHz)")
