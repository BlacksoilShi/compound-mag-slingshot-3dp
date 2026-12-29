"""Assemble the 720 rendered PNG frames + 7 crisp transparent Chinese HUD PNG overlays
+ stereo 44.1 kHz synthesized foley WAV into a broadcast-grade H.264/AAC MP4 using Blender 5.3 VSE.

Run:
  "/Applications/Blender 5.3.app/Contents/MacOS/Blender" -b --factory-startup \
      --python-exit-code 1 -P src_print_functional/encode_mp4.py
"""
from __future__ import annotations

import json
from pathlib import Path

import bpy

ROOT = Path("/Volumes/workspace/ai/物理学")
OUT_DIR = ROOT / "3D打印版-供弹可发射改装版"
QA_DIR = ROOT / ".qa" / "print_functional"
FRAMES_DIR = QA_DIR / "anim_frames"
HUD_DIR = QA_DIR / "anim_hud"
FOLEY_WAV = QA_DIR / "foley_track.wav"
OUT_MP4 = OUT_DIR / "8mm供弹改装版-组装与射击模拟动画.mp4"

FPS = 30
TOTAL_FRAMES = 720

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.name = "VSE_Encode"
sc.render.resolution_x = 1280
sc.render.resolution_y = 720
sc.render.resolution_percentage = 100
sc.render.fps = FPS
sc.frame_start = 1
sc.frame_end = TOTAL_FRAMES

# CRITICAL: Standard view transform so AgX-rendered PNGs & HUD graphics are NOT double tone-mapped!
sc.view_settings.view_transform = "Standard"
try:
    sc.view_settings.look = "None"
except TypeError:
    pass
sc.view_settings.exposure = 0.0

sc.render.use_sequencer = True
sc.sequence_editor_create()
seq = sc.sequence_editor
strips = seq.strips

# 1. Channel 1: 720-frame 3D animation PNG sequence
frame_files = sorted(FRAMES_DIR.glob("f_*.png"))
assert len(frame_files) == TOTAL_FRAMES, f"Expected {TOTAL_FRAMES} frames, found {len(frame_files)}"
img_strip = strips.new_image(
    name="Anim3D",
    filepath=str(frame_files[0]),
    channel=1,
    frame_start=1,
)
for p in frame_files[1:]:
    img_strip.elements.append(p.name)
img_strip.frame_final_duration = TOTAL_FRAMES

# 2. Channel 2: 7 transparent Chinese HUD lower-third cards (ALPHA_OVER)
hud_cards = json.loads((HUD_DIR / "hud_manifest.json").read_text(encoding="utf-8"))
for c in hud_cards:
    h_strip = strips.new_image(
        name=c["id"],
        filepath=str(HUD_DIR / f"{c['id']}.png"),
        channel=2,
        frame_start=int(c["start"]),
    )
    h_strip.frame_final_end = int(c["end"]) + 1
    h_strip.blend_type = "ALPHA_OVER"
    # Gentle 6-frame fade-in / fade-out opacity for broadcast polish!
    s_f, e_f = int(c["start"]), int(c["end"])
    h_strip.blend_alpha = 0.0
    h_strip.keyframe_insert("blend_alpha", frame=s_f)
    h_strip.blend_alpha = 1.0
    h_strip.keyframe_insert("blend_alpha", frame=min(e_f, s_f + 5))
    h_strip.keyframe_insert("blend_alpha", frame=max(s_f, e_f - 4))
    if e_f < TOTAL_FRAMES:
        h_strip.blend_alpha = 0.0
        h_strip.keyframe_insert("blend_alpha", frame=e_f + 1)

# 3. Channel 3: Frame-accurate synthesized mechanical & firing stereo foley WAV!
snd_strip = strips.new_sound(
    name="FoleyAudio",
    filepath=str(FOLEY_WAV),
    channel=3,
    frame_start=1,
)
snd_strip.volume = 1.0

# 4. Output: H.264 MP4 + AAC 192k stereo (Blender 5.0+ requires media_type = 'VIDEO' BEFORE file_format!)
img_s = sc.render.image_settings
if hasattr(img_s, "media_type"):
    img_s.media_type = "VIDEO"
img_s.file_format = "FFMPEG"
ff = sc.render.ffmpeg
ff.format = "MPEG4"
ff.codec = "H264"
ff.constant_rate_factor = "HIGH"
ff.ffmpeg_preset = "GOOD"
ff.gopsize = 15
ff.audio_codec = "AAC"
ff.audio_bitrate = 192
ff.audio_channels = "STEREO"
ff.audio_mixrate = 44100

sc.render.filepath = str(OUT_MP4)
print(f"\n=== ENCODING FINAL MP4 -> {OUT_MP4} ===", flush=True)
bpy.ops.render.render(animation=True)
assert OUT_MP4.exists() and OUT_MP4.stat().st_size > 100_000, "MP4 output missing or empty!"
print(f"MP4 ENCODED SUCCESSFULLY: {OUT_MP4.name} ({OUT_MP4.stat().st_size:,} bytes)", flush=True)
