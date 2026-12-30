"""Cut two clean 1920x1080@30fps silent H.264 hero clips from the lossless Cycles woven-pouch renders
using Blender 5.3 VSE with Standard view transform so raea <Video> plays them frame-accurately."""
import os
from pathlib import Path
import bpy

ROOT = Path("/Volumes/workspace/ai/物理学")
WOVEN = ROOT / ".qa" / "woven_film" / "wide"
MEDIA = ROOT / "src_print_functional" / "vibe_making_film" / "media"
MEDIA.mkdir(parents=True, exist_ok=True)

def encode_range(start_idx: int, end_idx: int, out_mp4: Path):
    sc = bpy.data.scenes.new(f"Cut_{start_idx}_{end_idx}")
    sc.render.resolution_x = 1920
    sc.render.resolution_y = 1080
    sc.render.resolution_percentage = 100
    sc.render.fps = 30
    sc.render.fps_base = 1.0
    sc.frame_start = 1
    sc.frame_end = end_idx - start_idx + 1
    sc.render.use_sequencer = True
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.0
    sc.view_settings.gamma = 1.0

    # Blender 5.0+ requires media_type = "VIDEO" before file_format = "FFMPEG"
    sc.render.image_settings.media_type = "VIDEO"
    sc.render.image_settings.file_format = "FFMPEG"
    sc.render.ffmpeg.format = "MPEG4"
    sc.render.ffmpeg.codec = "H264"
    sc.render.ffmpeg.constant_rate_factor = "HIGH"
    sc.render.ffmpeg.ffmpeg_preset = "GOOD"
    sc.render.ffmpeg.audio_codec = "NONE"
    sc.render.filepath = str(out_mp4)

    sc.sequence_editor_create()
    seq = sc.sequence_editor
    first_file = WOVEN / f"frame_{start_idx:04d}.png"
    assert first_file.exists(), f"Missing {first_file}"
    strip = seq.strips.new_image(
        name="WovenFrames",
        filepath=str(first_file),
        channel=1,
        frame_start=1,
    )
    for idx in range(start_idx + 1, end_idx + 1):
        fname = f"frame_{idx:04d}.png"
        assert (WOVEN / fname).exists(), f"Missing {WOVEN / fname}"
        strip.elements.append(fname)
    strip.colorspace_settings.name = "sRGB"

    bpy.context.window.scene = sc
    bpy.ops.render.render(animation=True, scene=sc.name)
    print(f"ENCODED {out_mp4} ({out_mp4.stat().st_size} bytes, {sc.frame_end} frames)", flush=True)
    bpy.data.scenes.remove(sc)

encode_range(1, 75, MEDIA / "hero_clip1.mp4")     # 75 frames = 2.50s (opening sweep + ball pop contact f=22)
encode_range(228, 437, MEDIA / "hero_clip2.mp4")  # 210 frames = 7.00s (unbroken single-take pop -> orbit -> draw -> release)
