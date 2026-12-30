"""Mux silent 1080p raea HUD-composited video + exact 48kHz stereo foley WAV into final H.264/AAC MP4 masters
using Blender 5.3 VSE with Standard view transform."""
from pathlib import Path
import bpy

ROOT = Path("/Volumes/workspace/ai/物理学")
OUT = ROOT / "VibeMaking宣传片"
WAV = ROOT / "src_print_functional" / "vibe_making_film" / "media" / "sound_showcase.wav"

def mux(lang: str):
    vid_in = ROOT / ".qa" / "v2_showcase_anim" / f"silent_{lang}.mp4"
    mp4_out = OUT / f"3d-assembly-shooting-{lang}.mp4"
    assert vid_in.exists(), f"Missing {vid_in}"
    assert WAV.exists(), f"Missing {WAV}"

    sc = bpy.data.scenes.new(f"Mux_{lang}")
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
    sc.render.ffmpeg.audio_codec = "AAC"
    sc.render.ffmpeg.audio_bitrate = 192
    sc.render.ffmpeg.audio_channels = "STEREO"
    sc.render.ffmpeg.audio_mixrate = 48000
    sc.render.filepath = str(mp4_out)

    sc.sequence_editor_create()
    seq = sc.sequence_editor
    vs = seq.strips.new_movie(name="Video", filepath=str(vid_in), channel=1, frame_start=1)
    vs.colorspace_settings.name = "sRGB"
    seq.strips.new_sound(name="Audio", filepath=str(WAV), channel=2, frame_start=1)

    bpy.context.window.scene = sc
    bpy.ops.render.render(animation=True, scene=sc.name)
    print(f"MUXED {mp4_out} ({mp4_out.stat().st_size} bytes)", flush=True)
    bpy.data.scenes.remove(sc)

mux("zh")
mux("en")
