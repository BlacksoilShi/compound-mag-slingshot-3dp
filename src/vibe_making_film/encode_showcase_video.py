"""Encode the 840 1920x1080 dark-studio 3D frames into a lossless-grade H.264 master clip
using Blender 5.3 VSE with Standard view transform."""
from pathlib import Path
import bpy

ROOT = Path("/Volumes/workspace/ai/物理学")
FRAMES = ROOT / ".qa" / "v2_showcase_anim" / "frames"
OUT_MP4 = ROOT / "src_print_functional" / "vibe_making_film" / "media" / "showcase_3d_master.mp4"
OUT_MP4.parent.mkdir(parents=True, exist_ok=True)

sc = bpy.data.scenes.new("ShowcaseVSE")
sc.render.resolution_x = 1920
sc.render.resolution_y = 1080
sc.render.resolution_percentage = 100
sc.render.fps = 30
sc.render.fps_base = 1.0
sc.frame_start = 1
sc.frame_end = 840
sc.render.use_sequencer = True
sc.view_settings.view_transform = "Standard"
sc.view_settings.look = "None"
sc.view_settings.exposure = 0.0
sc.view_settings.gamma = 1.0

sc.render.image_settings.media_type = "VIDEO"
sc.render.image_settings.file_format = "FFMPEG"
sc.render.ffmpeg.format = "MPEG4"
sc.render.ffmpeg.codec = "H264"
sc.render.ffmpeg.constant_rate_factor = "HIGH"
sc.render.ffmpeg.ffmpeg_preset = "GOOD"
sc.render.ffmpeg.audio_codec = "NONE"
sc.render.filepath = str(OUT_MP4)

sc.sequence_editor_create()
seq = sc.sequence_editor
first_f = FRAMES / "f_0001.png"
assert first_f.exists(), f"Missing {first_f}"
strip = seq.strips.new_image(name="Showcase3D", filepath=str(first_f), channel=1, frame_start=1)
for idx in range(2, 841):
    fn = f"f_{idx:04d}.png"
    assert (FRAMES / fn).exists(), f"Missing {FRAMES / fn}"
    strip.elements.append(fn)
strip.colorspace_settings.name = "sRGB"

bpy.context.window.scene = sc
bpy.ops.render.render(animation=True, scene=sc.name)
print(f"ENCODED {OUT_MP4} ({OUT_MP4.stat().st_size} bytes, 840 frames)", flush=True)
