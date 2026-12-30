"""Cinematic v4.0 Pure 3D Hardware Film (High-Impact Shooting + Unbroken 18s Single-Take Disassembly/Reassembly):
  ACT 1 (  1..330 |  0.0s–11.0s): FAST, CRISP, HIGH-IMPACT SHOOTING (3 Rock-Steady Shots Only!)
      * Shot 1 (  1..130 | 0.0s–4.3s): Steady Hero Range View — Fast, snappy 3-shot rapid fire!
                                        Shot #1 accelerates immediately (pop f=4..10, draw f=11..28, SNAP f=32, SLAM f=38!),
                                        followed cleanly by Shots #2 (release f=70, slam f=75) & #3 (release f=107, slam f=112).
      * Shot 2 (131..225 | 4.3s–7.5s): Macro Muzzle Launch Close-Up — Crystal-clear macro of fork, flush Ø17.6mm rollers,
                                        woven pouch & vivid clay ball! Ball pops up (f=135..147), elastic bands draw taut,
                                        rollers wind 270 deg, then SNAP LAUNCH (f=176) with band wave whip, muzzle air-puff ring,
                                        kinetic motion smear, upward fork recoil kick & subtle camera punch!
      * Shot 3 (226..330 | 7.5s–11.0s): Unobstructed Telephoto Bullseye Close-Up (ZERO blocking poles!) —
                                        Incoming clay ball streaks into bullseye at f=243 & f=286 -> radial contact dust
                                        shock-ring, 56 high-velocity clay shards + fine grit, billowing Fresnel dust clouds,
                                        jagged splatter craters, violent -44 deg steel target kick & crisp camera shock!

  ACT 2 & 3 (331..870 | 11.0s–29.0s): ONE TRUE 18-SECOND UNBROKEN SINGLE TAKE (一镜到底慢慢拆 + 无缝慢速装回!)
      * ZERO cuts, ZERO camera hops — ONE C2-continuous breathing dolly orbit!
      * Slow Layer-by-Layer Disassembly (331..630 | 10.0s):
          - Calm assembled hold (331..352)
          - Layer 1 (352..422): 7-rd magazine, follower, spring, pin & dovetail baseplate glide smoothly down
          - Layer 2 (422..502): Top pouch, 08 nozzle, compact fork, flush Ø17.6mm rollers, MR84ZZ bearings & M4 axles glide up/out
          - Layer 3 (502..582): 6x M3 bolts spin out first, clamshell grip opens calmly exposing 09 bow-spring trigger & 04 catch
          - Full exploded inspection hold (582..630)
      * Seamless Unbroken Slow Reassembly (631..870 | 8.0s):
          - Grip core + 04 catch + 09 trigger + shells close + 6x M3 bolts thread tight (631..705)
          - Compact fork + 2x M4 cross-bolts + 08 nozzle + flush rollers + bearings + M4 axles + top pouch/bands lock on (705..792)
          - Front grip fades to X-ray translucent as loaded 7-rd magazine slides up & CLICKS locked, then returns solid (792..870)

Followed by Act 4 (29.0s–38.0s) in raea: bilingual 3D printing cutaway engineering blueprint, zero-support A1 Mini build plate & open-source end card.

Usage:
  blender -b --factory-startup --python-exit-code 1 -P src_print_functional/build_v4_cinema_anim.py -- --preview
  blender -b --factory-startup --python-exit-code 1 -P src_print_functional/build_v4_cinema_anim.py -- --render-all
"""
from __future__ import annotations

import math
import random
import sys
from math import cos, exp, pi, radians as rad, sin
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

ROOT = Path(__file__).resolve().parent.parent
MODEL = ROOT / "3D打印版-供弹可发射改装版" / "弹弓与弹夹-8mm供弹改装工程.blend"
QA_DIR = ROOT / ".qa" / "v4_cinema_anim"
PREV_DIR = QA_DIR / "preview"
FRAMES_DIR = QA_DIR / "frames"
for d in (PREV_DIR, FRAMES_DIR):
    d.mkdir(parents=True, exist_ok=True)

argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
MODE = "render" if "--render-all" in argv else ("range" if "--ranges" in argv else "preview")
FRAME_RANGES = []
if MODE == "range":
    idx_r = argv.index("--ranges")
    for tok in argv[idx_r + 1 :]:
        a, b = tok.split("-")
        FRAME_RANGES.append((int(a), int(b)))

FPS = 30
TOTAL_3D_FRAMES = 870  # 29.0 seconds of pure 3D footage @ 30 fps!

# Unified v2.0 Exact CAD Geometry Constants (in mm)
ROLLER_X = -3.60
ROLLER_Y = 35.20
ROLLER_Z = 131.20
ROLLER_R_WRAP = 9.42
POWER_R_WRAP  = 8.15
ANCHOR_X = -4.20
ANCHOR_Z = 115.00
ANCHOR_R_WRAP = 2.45
POUCH_Z      = 137.10
CATCH_BALL_Z = 130.00
FIRE_LINE_Z  = 137.10
FORK_M4_Y = 14.0
FORK_M4_Z = 107.8
CATCH_PIVOT_X = -14.0
CATCH_PIVOT_Z = 45.0
GRIP_M3_SCREWS = [
    (-14.0,  5.5), ( 14.0,  5.5),
    (-14.0, 45.0), ( 14.0, 45.0),
    (-15.2, 84.5), ( 15.2, 84.5),
]
TRIG_STROKE = 5.40
FLOOR_Z = -126.0
TARGET_X = 335.0
TARGET_Z = 142.0
TARGET_HINGE_Z = 212.0
ROOT_PIVOT = Vector((0.0, 0.0, 65.0))


def clamp01(t: float) -> float:
    return 0.0 if t <= 0.0 else (1.0 if t >= 1.0 else t)


def lin(f: float, f0: float, f1: float) -> float:
    return clamp01((f - f0) / max(1e-6, f1 - f0))


def smooth(f: float, f0: float, f1: float) -> float:
    t = lin(f, f0, f1)
    return t * t * (3.0 - 2.0 * t)


def smoother(f: float, f0: float, f1: float) -> float:
    t = lin(f, f0, f1)
    return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)


def ease_out(f: float, f0: float, f1: float) -> float:
    t = 1.0 - lin(f, f0, f1)
    return 1.0 - t * t * t


def ease_in(f: float, f0: float, f1: float) -> float:
    t = lin(f, f0, f1)
    return t * t * t


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def lerp_v(a, b, t: float) -> Vector:
    return Vector(a).lerp(Vector(b), t)


def damped_osc(dt: float, freq_hz: float, decay: float) -> float:
    if dt <= 0.0:
        return 0.0
    return exp(-decay * dt) * sin(2.0 * pi * freq_hz * dt)


# ---------------------------------------------------------------------------
# Load Unified v2.0 CAD & Configure Crisp Raytraced EEVEE Studio + DoF
# ---------------------------------------------------------------------------
bpy.ops.wm.open_mainfile(filepath=str(MODEL), load_ui=False, use_scripts=False)
sc = bpy.context.scene
for lc in sc.view_layers[0].layer_collection.children:
    lc.exclude = lc.name not in ("01_Assembled_组装预览", "00_Demo_参考五金与泥丸")
bpy.context.view_layer.update()

sc.render.engine = "BLENDER_EEVEE"
sc.eevee.taa_render_samples = 32
if hasattr(sc.eevee, "use_shadows"):
    sc.eevee.use_shadows = True
if hasattr(sc.eevee, "use_gtao"):
    sc.eevee.use_gtao = True
if hasattr(sc.eevee, "use_raytracing"):
    sc.eevee.use_raytracing = True
if hasattr(sc.eevee, "ray_tracing_options"):
    try:
        sc.eevee.ray_tracing_options.resolution_scale = "2"
    except Exception:
        pass
sc.render.use_motion_blur = False
sc.render.resolution_x = 1920
sc.render.resolution_y = 1080
sc.render.resolution_percentage = 100
sc.render.fps = FPS
sc.frame_start = 1
sc.frame_end = TOTAL_3D_FRAMES
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGB"
sc.view_settings.view_transform = "AgX"
try:
    sc.view_settings.look = "AgX - Punchy"
except TypeError:
    pass
sc.view_settings.exposure = 0.54

# Deep Tactile Workshop / Slate-Teal Industrial Studio Backdrop
world = bpy.data.worlds.new("CinemaV4StudioWorld")
sc.world = world
wnt = world.node_tree
wnt.nodes.clear()
w_tc = wnt.nodes.new("ShaderNodeTexCoord")
w_dist = wnt.nodes.new("ShaderNodeVectorMath")
w_dist.operation = "DISTANCE"
w_dist.inputs[1].default_value = (0.50, 0.52, 0.0)
w_ramp = wnt.nodes.new("ShaderNodeValToRGB")
cr = w_ramp.color_ramp
cr.interpolation = "EASE"
cr.elements[0].position = 0.00; cr.elements[0].color = (0.062, 0.128, 0.162, 1.0)
cr.elements[1].position = 0.74; cr.elements[1].color = (0.007, 0.013, 0.020, 1.0)
w_bg_cam = wnt.nodes.new("ShaderNodeBackground")
w_bg_cam.inputs["Strength"].default_value = 1.0
w_bg_env = wnt.nodes.new("ShaderNodeBackground")
w_bg_env.inputs["Color"].default_value = (0.22, 0.29, 0.36, 1.0)
w_bg_env.inputs["Strength"].default_value = 0.84
w_lp = wnt.nodes.new("ShaderNodeLightPath")
w_mix = wnt.nodes.new("ShaderNodeMixShader")
w_out = wnt.nodes.new("ShaderNodeOutputWorld")
wnt.links.new(w_tc.outputs["Window"], w_dist.inputs[0])
wnt.links.new(w_dist.outputs["Value"], w_ramp.inputs["Fac"])
wnt.links.new(w_ramp.outputs["Color"], w_bg_cam.inputs["Color"])
wnt.links.new(w_lp.outputs["Is Camera Ray"], w_mix.inputs["Fac"])
wnt.links.new(w_bg_env.outputs["Background"], w_mix.inputs["1"] if "1" in w_mix.inputs else w_mix.inputs[1])
wnt.links.new(w_bg_cam.outputs["Background"], w_mix.inputs["2"] if "2" in w_mix.inputs else w_mix.inputs[2])
wnt.links.new(w_mix.outputs["Shader"], w_out.inputs["Surface"])

col_anim = bpy.data.collections.new("99_CinemaV4_Anim")
col_stage = bpy.data.collections.new("98_CinemaV4_Stage")
sc.collection.children.link(col_anim)
sc.collection.children.link(col_stage)


def make_mat(name, color, roughness=0.35, metallic=0.0, alpha=1.0, coat=0.0, sheen=0.0, noise_bump=0.0, emission=0.0):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
        if hasattr(m, "surface_render_method"):
            m.surface_render_method = "BLENDED"
    if coat > 0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if sheen > 0 and "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = sheen
    if emission > 0 and "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*color, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission
    if noise_bump > 0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 0.08
        nz.inputs["Detail"].default_value = 6.0
        nz.inputs["Roughness"].default_value = 0.65
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = noise_bump
        bp.inputs["Distance"].default_value = 0.4
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def make_fresnel_fx_mat(name, color, base_alpha=0.35, emission=0.0, blend_val=0.45):
    """Soft-edge wispy noise-broken Fresnel smoke shader (zero smooth round bubble edges!)."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.98
    if emission > 0 and "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*color, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = blend_val
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (base_alpha, base_alpha, base_alpha, 1.0)
    ramp.color_ramp.elements[1].position = 0.65; ramp.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
    # 3D procedural noise breakup so dust puffs look like wispy pulverized clay smoke, not smooth spheres!
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.6
    nz.inputs["Detail"].default_value = 3.0
    nz.inputs["Roughness"].default_value = 0.70
    nramp = nt.nodes.new("ShaderNodeValToRGB")
    nramp.color_ramp.elements[0].position = 0.28; nramp.color_ramp.elements[0].color = (0.15, 0.15, 0.15, 1.0)
    nramp.color_ramp.elements[1].position = 0.76; nramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    val_scale = nt.nodes.new("ShaderNodeValue")
    val_scale.outputs[0].default_value = 1.0
    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = "MULTIPLY"
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = "MULTIPLY"
    nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], nramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], m1.inputs[0])
    nt.links.new(nramp.outputs["Color"], m1.inputs[1])
    nt.links.new(m1.outputs["Value"], m2.inputs[0])
    nt.links.new(val_scale.outputs[0], m2.inputs[1])
    nt.links.new(m2.outputs["Value"], bsdf.inputs["Alpha"])
    if hasattr(m, "surface_render_method"):
        m.surface_render_method = "BLENDED"
    return m, val_scale


# Realistic Physical Materials
mat_grip_back = make_mat("C4_GripBack",   (0.30, 0.36, 0.43), roughness=0.29, metallic=0.52, coat=0.18, noise_bump=0.04)
mat_fork      = make_mat("C4_Fork",       (0.51, 0.58, 0.65), roughness=0.24, metallic=0.68, coat=0.24, noise_bump=0.03)
mat_roller    = make_mat("C4_FlushCam",   (0.80, 0.84, 0.88), roughness=0.16, metallic=0.92, coat=0.28)
mat_mag       = make_mat("C4_MagBody",    (0.43, 0.49, 0.56), roughness=0.28, metallic=0.60, noise_bump=0.04)
mat_orange    = make_mat("C4_Orange",     (0.88, 0.27, 0.04), roughness=0.31, metallic=0.10, coat=0.15)
mat_mint      = make_mat("C4_Mint",       (0.03, 0.68, 0.46), roughness=0.28, metallic=0.10, coat=0.15)
mat_charcoal  = make_mat("C4_Charcoal",   (0.09, 0.11, 0.14), roughness=0.34, metallic=0.22)
mat_steel     = make_mat("C4_Steel",      (0.77, 0.82, 0.87), roughness=0.18, metallic=0.96)
mat_bearing   = make_mat("C4_Bearing",    (0.86, 0.89, 0.92), roughness=0.12, metallic=0.98)
mat_band      = make_mat("C4_JadeBand",   (0.04, 0.82, 0.54), roughness=0.30, metallic=0.04)
mat_cord      = make_mat("C4_Dyneema",    (0.09, 0.86, 0.58), roughness=0.36, metallic=0.02)
mat_pouch     = make_mat("C4_WovenCloth", (0.12, 0.14, 0.16), roughness=0.84, metallic=0.02, sheen=0.45, noise_bump=0.12)
# High-readability vivid terracotta clay ball (stands out cleanly against dark pouch & dark backdrop!)
mat_clay      = make_mat("C4_ClayBall",   (0.82, 0.37, 0.13), roughness=0.56, metallic=0.00, noise_bump=0.14)
mat_clay_dark = make_mat("C4_ClayCrater", (0.42, 0.19, 0.07), roughness=0.84, metallic=0.00, noise_bump=0.18)
mat_clay_chip = make_mat("C4_ClayChip",   (0.74, 0.34, 0.13), roughness=0.72, metallic=0.00, noise_bump=0.16)

# Kinetic Impact & Launch FX Shaders (ALL soft volumetric dust — ZERO fake plastic hoops or needles!)
mat_dust_puff, dust_alpha_val = make_fresnel_fx_mat("C4_DustPuff", (0.85, 0.58, 0.36), base_alpha=0.20, emission=0.04, blend_val=0.52)
mat_muzzle_dust, mdust_alpha_val = make_fresnel_fx_mat("C4_MuzzleDust", (0.88, 0.78, 0.68), base_alpha=0.16, emission=0.03, blend_val=0.52)
# Subtle Multi-Exposure Optical Motion Ghost Shaders (tightly overlapping real-clay motion smear)
mat_ghost1 = make_mat("C4_BallGhost1", (0.82, 0.37, 0.13), roughness=0.62, alpha=0.28)
mat_ghost2 = make_mat("C4_BallGhost2", (0.82, 0.37, 0.13), roughness=0.68, alpha=0.11)

mat_bench     = make_mat("C4_Workbench",  (0.06, 0.085, 0.108), roughness=0.45, metallic=0.16, noise_bump=0.08)
mat_tgt_dark  = make_mat("C4_TgtFrame",   (0.16, 0.20, 0.25), roughness=0.32, metallic=0.74)
mat_tgt_white = make_mat("C4_TgtWhite",   (0.93, 0.94, 0.95), roughness=0.50, metallic=0.00, noise_bump=0.05)
mat_tgt_red   = make_mat("C4_TgtRed",     (0.82, 0.11, 0.09), roughness=0.42, metallic=0.02, noise_bump=0.04)

# X-Ray Front Grip Shell Material
mat_grip_front = make_mat("C4_GripFront_XRay", (0.35, 0.41, 0.47), roughness=0.28, metallic=0.52, alpha=1.0, coat=0.18)
if hasattr(mat_grip_front, "surface_render_method"):
    mat_grip_front.surface_render_method = "BLENDED"
front_bsdf = next(n for n in mat_grip_front.node_tree.nodes if n.type == "BSDF_PRINCIPLED")

# Hide static CAD PracticeBall #11
for o in list(bpy.data.collections["01_Assembled_组装预览"].objects):
    if o.name.startswith("11_"):
        o.hide_render = True
        o.hide_viewport = True

def get_part(prefix: str):
    for o in bpy.data.collections["01_Assembled_组装预览"].objects:
        if o.name.startswith(prefix):
            return o
    raise RuntimeError(f"Missing part {prefix}")

grip_front     = get_part("01A_")
grip_back      = get_part("01B_")
fork           = get_part("02_")
clamp_l        = get_part("03_复合偏心滚轮_L")
clamp_r        = get_part("03_复合偏心滚轮_R")
mag_catch      = get_part("04_")
mag_body       = get_part("05_")
mag_base       = get_part("06A_")
lock_pin       = get_part("06B_")
follower       = get_part("07_")
feed_collar    = get_part("08_")
feed_trigger   = get_part("09_")
mag_pouch_clip = get_part("10_")

for ob, m in [
    (grip_front, mat_grip_front), (grip_back, mat_grip_back), (fork, mat_fork),
    (clamp_l, mat_roller), (clamp_r, mat_roller), (mag_catch, mat_orange),
    (mag_body, mat_mag), (mag_base, mat_charcoal), (lock_pin, mat_orange),
    (follower, mat_orange), (feed_collar, mat_mint), (feed_trigger, mat_orange),
    (mag_pouch_clip, mat_charcoal),
]:
    ob.data.materials.clear()
    ob.data.materials.append(m)

BASE_VERTS = {ob.name: [v.co.copy() for v in ob.data.vertices] for ob in (feed_trigger, mag_catch, mag_body)}
MAG_FLEX_VIDS = {
    i for i, co in enumerate(BASE_VERTS[mag_body.name])
    if co.z > 67.20 and abs(co.x) > 1.8 and abs(co.y) < 3.70
}

def set_origin_world(ob, world_pivot):
    p = Vector(world_pivot)
    ob.data.transform(Matrix.Translation(-p))
    ob.data.update()
    ob.location = p

set_origin_world(clamp_l, (ROLLER_X, -ROLLER_Y, ROLLER_Z))
set_origin_world(clamp_r, (ROLLER_X,  ROLLER_Y, ROLLER_Z))
set_origin_world(mag_pouch_clip, (0.0, 0.0, POUCH_Z))

slingshot_root = bpy.data.objects.new("SlingshotRoot", None)
slingshot_root.location = ROOT_PIVOT.copy()
col_anim.objects.link(slingshot_root)
bpy.context.view_layer.update()

def attach_to_root(ob):
    world_loc = ob.location.copy()
    ob.parent = slingshot_root
    ob.matrix_parent_inverse = Matrix.Identity(4)
    ob.location = world_loc - ROOT_PIVOT

for ob in (grip_front, grip_back, fork, clamp_l, clamp_r, mag_catch,
           mag_body, mag_base, lock_pin, follower, feed_collar, feed_trigger, mag_pouch_clip):
    attach_to_root(ob)

col_demo_old = bpy.data.collections["00_Demo_参考五金与泥丸"]
demo_map = {o.name: o for o in list(col_demo_old.objects)}

def adopt_demo_hw(name: str, axis_pivot, mat_override=None):
    ob = demo_map.pop(name)
    col_demo_old.objects.unlink(ob)
    col_anim.objects.link(ob)
    ob.data.materials.clear()
    ob.data.materials.append(mat_override or mat_steel)
    set_origin_world(ob, axis_pivot)
    attach_to_root(ob)
    return ob

m3_bolts, m3_nuts = [], []
for idx, (sx, sz) in enumerate(GRIP_M3_SCREWS):
    m3_bolts.append(adopt_demo_hw(f"Demo_M3_{idx}_Bolt", (sx, 0.0, sz)))
    m3_nuts.append(adopt_demo_hw(f"Demo_M3_{idx}_Nut", (sx, 0.0, sz)))

m4_joint_bolts, m4_joint_nuts = [], []
for s in (-1, 1):
    m4_joint_bolts.append(adopt_demo_hw(f"Demo_M4Joint_{s}_Bolt", (0.0, s * FORK_M4_Y, FORK_M4_Z)))
    m4_joint_nuts.append(adopt_demo_hw(f"Demo_M4Joint_{s}_Nut", (0.0, s * FORK_M4_Y, FORK_M4_Z)))

m4_clamp_bolts, m4_clamp_nuts = [], []
m4_anchor_bolts, m4_anchor_nuts = [], []
cam_bearings = []
for s in (-1, 1):
    m4_clamp_bolts.append(adopt_demo_hw(f"Demo_M4RollerAxle_{s}_Bolt", (ROLLER_X, s * ROLLER_Y, ROLLER_Z)))
    m4_clamp_nuts.append(adopt_demo_hw(f"Demo_M4RollerAxle_{s}_Nut", (ROLLER_X, s * 27.15, ROLLER_Z)))
    m4_anchor_bolts.append(adopt_demo_hw(f"Demo_M4PowerAnchor_{s}_Bolt", (ANCHOR_X, s * ROLLER_Y, ANCHOR_Z)))
    m4_anchor_nuts.append(adopt_demo_hw(f"Demo_M4PowerAnchor_{s}_Nut", (ANCHOR_X, s * 27.15, ANCHOR_Z)))
    cam_bearings.append(adopt_demo_hw(f"Demo_684ZZ_Bearing_{s}", (ROLLER_X, s * 31.65, ROLLER_Z), mat_override=mat_bearing))

n52_magnet = adopt_demo_hw("Demo_N52_Magnet_8x4", (0.0, 0.0, POUCH_Z), mat_override=mat_bearing)
CLIP_BASE_LOCAL = [v.co.copy() for v in mag_pouch_clip.data.vertices]
_last_clip_open = -1.0

def update_deformed_clip_petals(u_open: float):
    global _last_clip_open
    if abs(u_open - _last_clip_open) < 1e-4:
        return
    _last_clip_open = u_open
    verts = mag_pouch_clip.data.vertices
    for i, bco in enumerate(CLIP_BASE_LOCAL):
        if u_open > 0.0 and bco.z < -5.80 and abs(bco.y) > 2.20:
            uf = clamp01((-5.80 - bco.z) / 3.20)
            sy = 1.0 if bco.y >= 0 else -1.0
            verts[i].co = Vector((bco.x, bco.y + sy * 0.56 * u_open * uf, bco.z))
        else:
            verts[i].co = bco.copy()
    mag_pouch_clip.data.update()

def clip_flex_for_ball_z(z_mm: float) -> float:
    if 122.4 < z_mm < 129.96:
        if z_mm < 124.2:
            return smooth(z_mm, 122.4, 124.2)
        if z_mm <= 129.70:
            return 1.0
        return 1.0 - smooth(z_mm, 129.70, 129.96)
    return 0.0

for o in list(col_demo_old.objects):
    bpy.data.objects.remove(o, do_unlink=True)
bpy.data.collections.remove(col_demo_old)

ALL_ROOT_PARTS = (
    [grip_front, grip_back, fork, clamp_l, clamp_r, mag_catch,
     mag_body, mag_base, lock_pin, follower, feed_collar, feed_trigger, mag_pouch_clip, n52_magnet]
    + m3_bolts + m3_nuts + m4_joint_bolts + m4_joint_nuts
    + m4_clamp_bolts + m4_clamp_nuts + m4_anchor_bolts + m4_anchor_nuts + cam_bearings
)
REST_LOCAL = {ob.name: ob.location.copy() for ob in ALL_ROOT_PARTS}

def build_obj(name, bm, col, mat, world_loc=(0, 0, 0), to_root=False):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free(); me.update()
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    ob.data.materials.append(mat)
    ob.location = Vector(world_loc)
    if to_root:
        attach_to_root(ob)
    return ob

_last_state = {"trig": -1.0, "catch": -1.0, "lips": -1.0}

def update_deformed_trigger(u_pull: float):
    if abs(u_pull - _last_state["trig"]) < 1e-5:
        return
    _last_state["trig"] = u_pull
    base = BASE_VERTS[feed_trigger.name]
    verts = feed_trigger.data.vertices
    dx_rigid = -TRIG_STROKE * u_pull
    x_root, x_tip, x_stop = 19.6, 12.5, 11.78
    for i, bco in enumerate(base):
        ox, oy, oz = bco.x, bco.y, bco.z
        ay = abs(oy)
        if ay <= 1.85 or ox < 11.2 or ox > 20.4:
            verts[i].co = Vector((ox + dx_rigid, oy, oz))
        else:
            s_arm = max(0.0, min(1.0, (x_root - ox) / (x_root - x_tip)))
            tip_target = max(x_stop + 0.65, x_tip + dx_rigid)
            root_now = x_root + dx_rigid
            base_x = root_now + (tip_target - root_now) * s_arm + (ox - (x_root + (x_tip - x_root) * s_arm)) * 0.72
            if base_x < x_stop:
                base_x = x_stop
            sgn_y = 1.0 if oy >= 0 else -1.0
            ny = oy + sgn_y * (0.32 * u_pull * sin(pi * min(1.0, s_arm * 0.92)))
            verts[i].co = Vector((base_x, ny, oz))
    feed_trigger.data.update()

def update_deformed_catch(theta: float):
    if abs(theta - _last_state["catch"]) < 1e-5:
        return
    _last_state["catch"] = theta
    base = BASE_VERTS[mag_catch.name]
    verts = mag_catch.data.vertices
    px, pz = CATCH_PIVOT_X, CATCH_PIVOT_Z
    z_root, z_top = pz + 15.6, pz + 34.6
    x_wall_min = px - 2.05
    x_btn_max = px + 3.70
    for i, bco in enumerate(base):
        ox = bco.x - px
        oz = bco.z - pz
        if oz < 0.0:
            tb = theta * 0.52
            c, s = cos(tb), sin(tb)
            nx = min(x_btn_max - px, ox * c - oz * s)
            nz = ox * s + oz * c
        elif oz <= 15.6:
            c, s = cos(theta), sin(theta)
            nx = max(x_wall_min - px, ox * c - oz * s)
            nz = oz * c + min(0.0, ox) * s
        else:
            u_s = max(0.0, min(1.0, (oz - 15.6) / (z_top - z_root)))
            bt = theta * ((1.0 - u_s) ** 1.7)
            c, s = cos(bt), sin(bt)
            nx = max(x_wall_min - px, ox * c - oz * s)
            nz = oz * c + min(0.0, ox) * s
        verts[i].co = Vector((px + nx, bco.y, pz + nz))
    mag_catch.data.update()

def update_deformed_mag_lips(t_cam: float):
    if abs(t_cam - _last_state["lips"]) < 1e-5:
        return
    _last_state["lips"] = t_cam
    base = BASE_VERTS[mag_body.name]
    verts = mag_body.data.vertices
    z_root, z_span = 67.20, 20.95
    relax = (1.0 - t_cam) * 0.98
    for i, bco in enumerate(base):
        if i in MAG_FLEX_VIDS:
            ox, oy, oz = bco.x, bco.y, bco.z
            sx = 1.0 if ox >= 0 else -1.0
            u_b = max(0.0, min(1.0, (oz - z_root) / z_span))
            verts[i].co = Vector((ox - sx * relax * (u_b ** 1.55), oy, oz))
        else:
            verts[i].co = bco.copy()
    mag_body.data.update()

# Compression Spring
bm_sp = bmesh.new()
n_turns, n_steps, r_coil, r_wire = 8.5, 170, 3.12, 0.20
pts_sp = [Vector((r_coil * cos(i / n_steps * n_turns * 2 * pi),
                  r_coil * sin(i / n_steps * n_turns * 2 * pi),
                  0.22 + (i / n_steps) * 9.56)) for i in range(n_steps + 1)]
rings_sp = []
for i, p in enumerate(pts_sp):
    tan = (pts_sp[min(n_steps, i + 1)] - pts_sp[max(0, i - 1)]).normalized()
    n1 = tan.cross(Vector((0, 0, 1)))
    if n1.length < 1e-4:
        n1 = Vector((1, 0, 0))
    n1.normalize(); n2 = tan.cross(n1).normalized()
    rings_sp.append([bm_sp.verts.new(p + r_wire * (n1 * cos(2 * pi * k / 8) + n2 * sin(2 * pi * k / 8))) for k in range(8)])
for i in range(n_steps):
    for k in range(8):
        nk = (k + 1) % 8
        bm_sp.faces.new([rings_sp[i][k], rings_sp[i + 1][k], rings_sp[i + 1][nk], rings_sp[i][nk]])
bm_sp.faces.new(list(reversed(rings_sp[0]))); bm_sp.faces.new(rings_sp[-1])
spring_ob = build_obj("Anim_Spring304", bm_sp, col_anim, mat_steel, world_loc=(0.0, 0.0, -0.8), to_root=True)

# 7 x 8mm Tactile Clay Balls
clay_balls = []
for i in range(7):
    bm_b = bmesh.new()
    bmesh.ops.create_uvsphere(bm_b, u_segments=32, v_segments=18, radius=3.95)
    ob_b = build_obj(f"Anim_ClayBall_{i}", bm_b, col_anim, mat_clay, world_loc=(0, 0, -500))
    for p in ob_b.data.polygons:
        p.use_smooth = True
    clay_balls.append(ob_b)

# 2 Real Optical Exposure Trail Ghosts (trailing behind fast-moving clay ball — ZERO pancake rotation, ZERO solid needle!)
ball_ghosts = []
for g_idx, g_mat in enumerate((mat_ghost1, mat_ghost2)):
    bm_g = bmesh.new()
    bmesh.ops.create_uvsphere(bm_g, u_segments=24, v_segments=14, radius=3.90)
    ob_g = build_obj(f"FX_BallGhost_{g_idx}", bm_g, col_anim, g_mat, world_loc=(0, 0, -600))
    for p in ob_g.data.polygons:
        p.use_smooth = True
    ball_ghosts.append(ob_g)

# 16 Fine Real Chalk/Clay Micro-Specks shedding off the pouch/fork mouth on launch (ZERO round floating bubbles!)
rng_m = random.Random(2026991)
muzzle_motes = []
muzzle_mote_specs = []
for i in range(16):
    bm_m = bmesh.new()
    is_puff = False
    bmesh.ops.create_icosphere(bm_m, subdivisions=1, radius=rng_m.uniform(0.38, 0.88))
    ob_m = build_obj(f"FX_MuzzleMote_{i}", bm_m, col_anim, mat_clay_chip if i % 2 == 0 else mat_clay, world_loc=(0, 0, -600))
    muzzle_motes.append((ob_m, is_puff))
    a = (i / 16.0) * 2.0 * pi + rng_m.uniform(-0.25, 0.25)
    vx = rng_m.uniform(110.0, 340.0)
    vy = cos(a) * rng_m.uniform(16.0, 72.0)
    vz = sin(a) * rng_m.uniform(14.0, 62.0)
    muzzle_mote_specs.append(Vector((vx, vy, vz)))

# Real Physical Warm Kinetic Bounce Point Light at Impact Point (2-frame impact illumination punch!)
imp_ld = bpy.data.lights.new("FX_ImpactFlashLight", "POINT")
imp_ld.energy = 0.0
imp_ld.color = (1.0, 0.72, 0.42)
imp_ld.shadow_soft_size = 12.0
impact_flash_light = bpy.data.objects.new("FX_ImpactFlashLight", imp_ld)
col_stage.objects.link(impact_flash_light)
impact_flash_light.location = Vector((TARGET_X - 18.0, 0.0, TARGET_Z))

# Soft Woven Cloth Pouch Ribbon
P_NY = 28
P_RING2 = [(-3.80, -0.44), (3.80, -0.44), (3.80, 0.44), (-3.80, 0.44)]
bm_p = bmesh.new()
p_rings = [[bm_p.verts.new((x, -18.2 + 36.4 * iy / P_NY, z)) for x, z in P_RING2] for iy in range(P_NY + 1)]
for iy in range(P_NY):
    r0, r1 = p_rings[iy], p_rings[iy + 1]
    for k in range(4):
        nk = (k + 1) % 4
        bm_p.faces.new([r0[k], r1[k], r1[nk], r0[nk]])
bm_p.faces.new(list(reversed(p_rings[0]))); bm_p.faces.new(p_rings[-1])
pouch_ob = build_obj("Anim_WovenPouch", bm_p, col_anim, mat_pouch, world_loc=(0.0, 0.0, POUCH_Z), to_root=True)
_last_pouch_fold = -1.0

def update_deformable_pouch(fold: float):
    global _last_pouch_fold
    if abs(fold - _last_pouch_fold) < 1e-4:
        return
    _last_pouch_fold = fold
    verts = pouch_ob.data.vertices
    for iy in range(P_NY + 1):
        fy = -1.0 + 2.0 * iy / P_NY
        af = abs(fy)
        wing = max(0.0, (af - 0.36) / 0.64)
        y_cur = fy * 18.2 * (1.0 - 0.16 * fold * (wing ** 1.35))
        z_curl = lerp(0.6 * (wing ** 1.5), -4.8 * (wing ** 1.45), fold)
        waist = smooth(af, 0.36, 0.56)
        w_sc = lerp(0.47, 1.0, waist) * (1.0 - 0.32 * (wing ** 2))
        base_i = iy * 4
        for k, (rx, rz) in enumerate(P_RING2):
            verts[base_i + k].co = Vector((rx * w_sc, y_cur, z_curl + rz))
    pouch_ob.data.update()

# Two-Track Elastic & Draw Cord Tubes (Flush Ø17.6mm Rollers · Dynamic Band Whip Wave!)
TUBE_SEGS = 44
TUBE_K = 8

def make_tube_strand(name: str, mat_use):
    bm = bmesh.new()
    rings = [[bm.verts.new((0.0, 0.0, 0.0)) for _ in range(TUBE_K)] for _ in range(TUBE_SEGS + 1)]
    for i in range(TUBE_SEGS):
        r0, r1 = rings[i], rings[i + 1]
        for k in range(TUBE_K):
            nk = (k + 1) % TUBE_K
            bm.faces.new([r0[k], r1[k], r1[nk], r0[nk]])
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    ob = build_obj(name, bm, col_anim, mat_use, world_loc=ROOT_PIVOT, to_root=True)
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob

draw_cord_l = make_tube_strand("Anim_DrawCord_L", mat_cord)
draw_cord_r = make_tube_strand("Anim_DrawCord_R", mat_cord)
power_band_l = make_tube_strand("Anim_PowerBand_L", mat_band)
power_band_r = make_tube_strand("Anim_PowerBand_R", mat_band)

_d_ax = math.hypot(ROLLER_X - ANCHOR_X, ROLLER_Z - ANCHOR_Z)
_base_ang = math.atan2(ROLLER_Z - ANCHOR_Z, ROLLER_X - ANCHOR_X)
_alpha_diff = math.asin(max(-0.95, min(0.95, (POWER_R_WRAP - ANCHOR_R_WRAP) / _d_ax)))
ANG_FRONT_TAN = _base_ang - pi * 0.5 - _alpha_diff

def _write_tube_verts(ob, pts_world, r_tube: float, taper_end: bool = False):
    verts = ob.data.vertices
    prev_n = Vector((0.0, 1.0, 0.0))
    for i, pw in enumerate(pts_world):
        p = pw - ROOT_PIVOT
        p_prev = pts_world[max(0, i - 1)] - ROOT_PIVOT
        p_next = pts_world[min(TUBE_SEGS, i + 1)] - ROOT_PIVOT
        tan = (p_next - p_prev)
        tan = tan.normalized() if tan.length > 1e-6 else Vector((1.0, 0.0, 0.0))
        n1 = prev_n - tan * prev_n.dot(tan)
        if n1.length < 1e-4:
            n1 = Vector((0.0, 0.0, 1.0)) - tan * tan.z
        n1.normalize(); prev_n = n1
        n2 = tan.cross(n1).normalized()
        rr = r_tube * (lerp(1.0, 0.65, (i - (TUBE_SEGS - 2)) / 2.0) if (taper_end and i >= TUBE_SEGS - 2) else 1.0)
        base_i = i * TUBE_K
        for k in range(TUBE_K):
            a = 2.0 * pi * k / TUBE_K
            verts[base_i + k].co = p + (n1 * cos(a) + n2 * sin(a)) * rr
    ob.data.update()

def update_two_track_rigging(pouch_pos_w: Vector, pouch_fold: float, roller_rad_abs: float,
                             sag: float = 0.0, whip_x: float = 0.0, wave_amp: float = 0.0, wave_phase: float = 0.0):
    pouch_rot = Euler((0.0, -rad(90.0 * pouch_fold), 0.0), "XYZ").to_matrix()
    y_wing = 18.2 * (1.0 - 0.16 * pouch_fold) + 1.35
    z_wing = lerp(0.6, -4.8, pouch_fold)

    for side, cord_ob, band_ob in ((-1, draw_cord_l, power_band_l), (+1, draw_cord_r, power_band_r)):
        y_t1 = side * 32.75
        p_end = pouch_pos_w + pouch_rot @ Vector((0.0, side * y_wing, z_wing))
        dx_p = p_end.x - ROLLER_X
        dz_p = p_end.z - ROLLER_Z
        dist_xz = max(ROLLER_R_WRAP + 0.5, math.hypot(dx_p, dz_p))
        ang_to_p = math.atan2(dz_p, dx_p)
        phi_tan = math.acos(max(-0.99, min(0.99, ROLLER_R_WRAP / dist_xz)))
        draw_frac = smooth(-p_end.x, 18.0, 48.0)
        theta_draw = max(rad(86.0), min(rad(174.0), ang_to_p - phi_tan))
        theta_exit = lerp(rad(88.0), theta_draw, draw_frac)

        n_rol = 28
        a_start = rad(-35.0)
        pts1 = [
            Vector((ROLLER_X + ROLLER_R_WRAP * cos(lerp(a_start, theta_exit, i / n_rol)),
                    y_t1,
                    ROLLER_Z + ROLLER_R_WRAP * sin(lerp(a_start, theta_exit, i / n_rol))))
            for i in range(n_rol + 1)
        ]
        p_exit = pts1[-1]
        t_exit = Vector((-sin(theta_exit), 0.0, cos(theta_exit)))
        c1 = p_exit + t_exit * lerp(5.0, 18.5, draw_frac)
        c1.y = lerp(p_exit.y, p_end.y, lerp(0.30, 0.0, draw_frac))
        c2 = c1.lerp(p_end, 0.56) + Vector((whip_x * 0.55, 0.0, -sag * 0.30))
        if draw_frac > 0.35 and c2.x > -17.4:
            c2.y = lerp(c2.y, p_exit.y, draw_frac)
        for cp in (c1, c2):
            if cp.x > -17.2 and 24.5 < abs(cp.y) < 31.3 and cp.z < 141.80:
                cp.z = 141.80
        min_r = ROLLER_R_WRAP + 0.18
        for cp in (c1, c2):
            dxc, dzc = cp.x - ROLLER_X, cp.z - ROLLER_Z
            dc = math.hypot(dxc, dzc)
            if 1e-6 < dc < min_r:
                cp.x = ROLLER_X + (dxc / dc) * min_r
                cp.z = ROLLER_Z + (dzc / dc) * min_r
        n_free = TUBE_SEGS - n_rol
        for i in range(1, n_free + 1):
            t = i / n_free
            u = 1.0 - t
            pt = (u ** 3) * p_exit + 3.0 * (u ** 2) * t * c1 + 3.0 * u * (t ** 2) * c2 + (t ** 3) * p_end
            # Transverse elastic twang standing wave right after release!
            if abs(wave_amp) > 1e-3:
                w_env = sin(pi * t)
                pt.z += wave_amp * w_env * sin(2.0 * pi * t + wave_phase)
                pt.y += side * wave_amp * 0.35 * w_env * cos(2.0 * pi * t + wave_phase)
            if pt.x > -17.0 and 25.0 < abs(pt.y) < 31.2 and pt.z < 141.80:
                pt.z = 141.80
            pts1.append(pt)
        _write_tube_verts(cord_ob, pts1, r_tube=0.52, taper_end=True)

        y_t2 = side * 36.85
        n_anc = 10
        anc_start = rad(-115.0)
        pts2 = [
            Vector((ANCHOR_X + ANCHOR_R_WRAP * cos(lerp(anc_start, ANG_FRONT_TAN, i / n_anc)),
                    y_t2,
                    ANCHOR_Z + ANCHOR_R_WRAP * sin(lerp(anc_start, ANG_FRONT_TAN, i / n_anc))))
            for i in range(n_anc + 1)
        ]
        p_anc_exit = pts2[-1]
        p_rol_entry = Vector((ROLLER_X + POWER_R_WRAP * cos(ANG_FRONT_TAN),
                              y_t2,
                              ROLLER_Z + POWER_R_WRAP * sin(ANG_FRONT_TAN)))
        n_span = 12
        for i in range(1, n_span):
            pts2.append(p_anc_exit.lerp(p_rol_entry, i / n_span))
        n_wrap = TUBE_SEGS - len(pts2)
        wrap_end = ANG_FRONT_TAN + rad(lerp(115.0, 235.0, clamp01(roller_rad_abs / 4.72)))
        for i in range(n_wrap + 1):
            a = lerp(ANG_FRONT_TAN, wrap_end, i / n_wrap)
            pts2.append(Vector((ROLLER_X + POWER_R_WRAP * cos(a), y_t2, ROLLER_Z + POWER_R_WRAP * sin(a))))
        stretch = 1.0 + 0.85 * clamp01(roller_rad_abs / 4.72)
        _write_tube_verts(band_ob, pts2, r_tube=0.56 / (stretch ** 0.24), taper_end=False)


# ===========================================================================
# RANGE WORKBENCH + UNOBSTRUCTED REAR-SUPPORTED HINGED STEEL BULLSEYE TARGET
# (Uprights shifted wide ±112mm & rearward +26mm so ZERO poles block close-up!)
# ===========================================================================
bm_fl = bmesh.new()
bmesh.ops.create_grid(bm_fl, x_segments=24, y_segments=24, size=2400.0)
for v in bm_fl.verts:
    v.co.x += 160.0
    v.co.z = FLOOR_Z
floor_ob = build_obj("Range_Workbench", bm_fl, col_stage, mat_bench)

bm_gl = bmesh.new()
for gx in (0.0, 110.0, 220.0, 335.0):
    bmesh.ops.create_cube(bm_gl, size=1.0, matrix=Matrix.Translation((gx, 0.0, FLOOR_Z + 0.4)) @ Matrix.Diagonal((1.8, 360.0, 0.8, 1.0)))
range_lines = build_obj("Range_BenchLines", bm_gl, col_stage, mat_tgt_dark)

bm_ts = bmesh.new()
stand_h = TARGET_HINGE_Z - FLOOR_Z
UP_X = TARGET_X + 26.0
UP_Y = 112.0
bmesh.ops.create_cube(bm_ts, size=1.0, matrix=Matrix.Translation((UP_X, 0.0, FLOOR_Z + 6.5)) @ Matrix.Diagonal((92.0, 250.0, 13.0, 1.0)))
for sy in (-UP_Y, UP_Y):
    # Rear upright post (well outside & behind the bullseye!)
    bmesh.ops.create_cone(bm_ts, cap_ends=True, segments=20, radius1=5.2, radius2=5.2, depth=stand_h,
                          matrix=Matrix.Translation((UP_X, sy, FLOOR_Z + stand_h * 0.5)))
    # Top forward cantilever arm holding the hinge bar at TARGET_X
    bmesh.ops.create_cube(bm_ts, size=1.0, matrix=Matrix.Translation((TARGET_X + 13.0, sy, TARGET_HINGE_Z)) @ Matrix.Diagonal((34.0, 10.0, 10.0, 1.0)))
# Top hinge shaft spanning cleanly above target plate
bmesh.ops.create_cone(bm_ts, cap_ends=True, segments=20, radius1=4.8, radius2=4.8, depth=236.0,
                      matrix=Matrix.Translation((TARGET_X, 0.0, TARGET_HINGE_Z)) @ Euler((pi * 0.5, 0, 0)).to_matrix().to_4x4())
target_stand = build_obj("Target_Stand", bm_ts, col_stage, mat_tgt_dark)

target_pivot = bpy.data.objects.new("Target_Hinge", None)
target_pivot.location = Vector((TARGET_X, 0.0, TARGET_HINGE_Z))
col_stage.objects.link(target_pivot)
bpy.context.view_layer.update()
dz_c = TARGET_Z - TARGET_HINGE_Z

def attach_to_target(ob):
    ob.parent = target_pivot
    ob.matrix_parent_inverse = Matrix.Identity(4)
    ob.location = Vector((0.0, 0.0, 0.0))

bm_tp = bmesh.new()
bmesh.ops.create_cone(bm_tp, cap_ends=True, segments=64, radius1=56.0, radius2=56.0, depth=5.5,
                      matrix=Matrix.Translation((0.0, 0.0, dz_c)) @ Euler((0, pi * 0.5, 0)).to_matrix().to_4x4())
for sy in (-24.0, 24.0):
    bmesh.ops.create_cube(bm_tp, size=1.0, matrix=Matrix.Translation((0.0, sy, dz_c * 0.5)) @ Matrix.Diagonal((4.8, 9.0, abs(dz_c), 1.0)))
    bmesh.ops.create_cone(bm_tp, cap_ends=True, segments=20, radius1=8.2, radius2=8.2, depth=10.5,
                          matrix=Matrix.Translation((0.0, sy, 0.0)) @ Euler((pi * 0.5, 0, 0)).to_matrix().to_4x4())
attach_to_target(build_obj("Target_PlateBack", bm_tp, col_stage, mat_tgt_dark))

for r_ring, x_off, mat_r, r_name in [
    (52.0, -3.0, mat_tgt_white, "Target_Ring_W1"),
    (39.0, -3.4, mat_tgt_red,   "Target_Ring_R1"),
    (26.0, -3.8, mat_tgt_white, "Target_Ring_W2"),
    (13.0, -4.2, mat_tgt_red,   "Target_Ring_Bullseye"),
]:
    bm_r = bmesh.new()
    bmesh.ops.create_cone(bm_r, cap_ends=True, segments=64, radius1=r_ring, radius2=r_ring, depth=0.6,
                          matrix=Matrix.Translation((x_off, 0.0, dz_c)) @ Euler((0, pi * 0.5, 0)).to_matrix().to_4x4())
    attach_to_target(build_obj(r_name, bm_r, col_stage, mat_r))

# Jagged Realistic Clay Impact Splatter Marks (NOT smooth round coins!)
rng = random.Random(202612304)
IMPACT_COORDS = [(1.4, 1.8), (-4.5, -2.5), (3.8, -1.8), (-1.2, 4.2), (2.2, -3.2)]
crater_marks = []
for idx, (iy, iz) in enumerate(IMPACT_COORDS):
    bm_sm = bmesh.new()
    n_pts = 22
    vc = bm_sm.verts.new((-4.65, iy, dz_c + iz))
    ring_v = []
    for k in range(n_pts):
        ang = 2.0 * pi * k / n_pts
        # Star-splatter radius modulation for organic clay smash stain!
        r_sp = rng.uniform(3.2, 7.6) if (k % 2 == 0) else rng.uniform(2.0, 4.4)
        ring_v.append(bm_sm.verts.new((-4.65, iy + r_sp * cos(ang), dz_c + iz + r_sp * sin(ang))))
    for k in range(n_pts):
        bm_sm.faces.new([vc, ring_v[k], ring_v[(k + 1) % n_pts]])
    # Add 5 tiny radial clay micro-specks around the impact stain
    for _ in range(5):
        sa = rng.uniform(0, 2.0 * pi)
        sr = rng.uniform(7.5, 14.5)
        bmesh.ops.create_icosphere(
            bm_sm, subdivisions=1, radius=rng.uniform(0.7, 1.4),
            matrix=Matrix.Translation((-4.60, iy + sr * cos(sa), dz_c + iz + sr * sin(sa))) @ Matrix.Diagonal((0.3, 1.2, 1.2, 1.0))
        )
    o_sm = build_obj(f"Target_Splatter_{idx}", bm_sm, col_stage, mat_clay_dark)
    attach_to_target(o_sm)
    crater_marks.append(o_sm)

# 72 Multi-Scale High-Velocity Irregular Clay Shards + 18 Layered Soft Fresnel Dust Puffs!
shards = []
shard_specs = []
for i in range(72):
    bm_s = bmesh.new()
    if i < 18:
        rad_s = rng.uniform(1.65, 3.25)  # Bold primary clay chunks
        m_use = mat_clay
    elif i < 46:
        rad_s = rng.uniform(0.90, 1.85)  # Sharp medium splinters
        m_use = mat_clay_chip
    else:
        rad_s = rng.uniform(0.45, 0.95)  # Ultra-fast fine clay grit sparks!
        m_use = mat_clay_dark
    bmesh.ops.create_icosphere(bm_s, subdivisions=1, radius=rad_s)
    for v in bm_s.verts:
        v.co.x *= rng.uniform(0.42, 1.48)
        v.co.y *= rng.uniform(0.55, 1.45)
        v.co.z *= rng.uniform(0.55, 1.45)
    ob_s = build_obj(f"ClayShard_{i}", bm_s, col_anim, m_use, world_loc=(0, 0, -600))
    shards.append(ob_s)
    ang_yz = (i / 72.0) * 2.0 * pi + rng.uniform(-0.22, 0.22)
    spd = rng.uniform(210.0, 490.0) if i < 46 else rng.uniform(340.0, 680.0)
    vx = -rng.uniform(75.0, 290.0)
    vy = cos(ang_yz) * spd
    vz = sin(ang_yz) * spd + rng.uniform(15.0, 130.0)
    rot_spd = Vector((rng.uniform(-24, 24), rng.uniform(-24, 24), rng.uniform(-24, 24)))
    shard_specs.append((Vector((vx, vy, vz)), rot_spd))

dust_puffs = []
puff_specs = []
for i in range(12):
    bm_pf = bmesh.new()
    bmesh.ops.create_icosphere(bm_pf, subdivisions=2, radius=8.5)
    ob_pf = build_obj(f"DustPuff_{i}", bm_pf, col_anim, mat_dust_puff, world_loc=(0, 0, -600))
    for p in ob_pf.data.polygons:
        p.use_smooth = True
    dust_puffs.append(ob_pf)
    a = (i / 12.0) * 2.0 * pi + rng.uniform(-0.18, 0.18)
    if i < 7:
        # Rapid radial wall-sheet dust blasting out along target face!
        puff_specs.append(Vector((-rng.uniform(12.0, 32.0), cos(a) * rng.uniform(44.0, 105.0), sin(a) * rng.uniform(44.0, 105.0) + 6.0)))
    else:
        # Rebounding central terracotta dust plume!
        puff_specs.append(Vector((-rng.uniform(36.0, 88.0), cos(a) * rng.uniform(18.0, 50.0), sin(a) * rng.uniform(18.0, 50.0) + 14.0)))

# Camera with Real Shallow Depth-of-Field + Crisp 5-Light Industrial Softbox Rig
cam_d = bpy.data.cameras.new("CinemaV4Cam")
cam_d.lens = 50.0
cam_d.clip_start = 1.0
cam_d.clip_end = 6000.0
cam_d.dof.use_dof = True
cam_d.dof.aperture_fstop = 4.5
cam = bpy.data.objects.new("CinemaV4Cam", cam_d)
col_stage.objects.link(cam)
sc.camera = cam

def aim_cam(loc, target, lens=50.0, fstop=5.0, focus_pt=None, shake=Vector((0, 0, 0))):
    cam.location = Vector(loc) + shake
    cam_d.lens = lens
    cam.rotation_euler = (Vector(target) + shake * 0.65 - cam.location).to_track_quat("-Z", "Y").to_euler()
    fp = Vector(focus_pt if focus_pt is not None else target)
    cam_d.dof.focus_distance = max(20.0, (fp - cam.location).length)
    cam_d.dof.aperture_fstop = fstop

def add_area(name, loc, target, size_xy, watts, tint, shadow=True):
    ld = bpy.data.lights.new(name, "AREA")
    ld.shape = "RECTANGLE"
    ld.size, ld.size_y = size_xy
    ld.energy = watts * 1.18e5
    ld.color = tint
    ld.use_shadow = shadow
    lo = bpy.data.objects.new(name, ld)
    col_stage.objects.link(lo)
    lo.location = Vector(loc)
    lo.rotation_euler = (Vector(target) - lo.location).to_track_quat("-Z", "Y").to_euler()
    return lo

add_area("KeyWarm",   (-160, -230, 320), (45, 0, 95), (180, 220), 4.4, (1.00, 0.96, 0.90), True)
add_area("PearlRim",  ( 185,  150, 250), (40, 0, 95), (130, 260), 5.0, (0.82, 0.93, 1.00), False)
add_area("CyanEdge",  (-115,  195, 135), (10, 0, 85), ( 65, 260), 2.5, (0.36, 0.92, 0.88), False)
add_area("FrontFill", ( 130, -290, 105), (60, 0, 90), (220, 180), 2.2, (0.90, 0.95, 1.00), False)
add_area("RangeSpot", ( 270, -250, 255), (335, 0, 142), (185, 185), 4.8, (1.00, 0.97, 0.93), True)

def set_vis(ob, visible: bool):
    ob.hide_render = not visible
    ob.hide_viewport = not visible

def world_to_root(pt):
    return Vector(pt) - ROOT_PIVOT


# ===========================================================================
# HIGH-IMPACT FX: VIOLENT STEEL PLATE KICK + SHOCK-RING + 56 SHARDS + DUST
# ===========================================================================
def compute_camera_shake(f: int, shock_events: list[tuple[int, float]]) -> Vector:
    """Heavy cinema tripod thud impulse (smooth 6.5 Hz damped dip — WCAG flash-safe, weighty recoil!)."""
    sx = sy = sz = 0.0
    for f0, amp in shock_events:
        if f0 <= f <= f0 + 10:
            dt = (f - f0) / FPS
            env = exp(-12.5 * dt) * amp
            sz += -env * sin(2.0 * pi * 6.5 * dt + 0.5)
            sy += env * 0.45 * sin(2.0 * pi * 5.2 * dt + 0.2)
    return Vector((sx, sy, sz))


def update_impact_fx(f: int, impacts: list[tuple[int, int]]):
    """impacts = list of (impact_frame, crater_idx 0..4)."""
    swing_ang = 0.0
    for idx_c, o_sm in enumerate(crater_marks):
        hit_frames = [fh for fh, ci in impacts if ci == idx_c]
        set_vis(o_sm, bool(hit_frames and f >= min(hit_frames)))

    for f_hit, _ in impacts:
        if f >= f_hit:
            dt = (f - f_hit) / FPS
            # Snappy ballistic steel kick: snaps violently to -48 deg within 3 frames, then heavy damped pendulum swing!
            rise = 1.0 - exp(-52.0 * dt)
            swing_ang += rad(-50.0 * rise * exp(-2.1 * dt) * cos(2.0 * pi * 1.65 * dt - 0.25))
    target_pivot.rotation_euler = Euler((0.0, swing_ang, 0.0), "XYZ")

    # Active impact burst (most recent hit within 34 frames)
    active = None
    for f_hit, s_idx in impacts:
        if f_hit <= f <= f_hit + 34:
            active = (f_hit, s_idx)
    if active is None:
        for ob in shards + dust_puffs:
            set_vis(ob, False)
        imp_ld.energy = 0.0
        return

    f_hit, s_idx = active
    dt = (f - f_hit) / FPS
    iy, iz = IMPACT_COORDS[s_idx]
    origin = Vector((TARGET_X - 5.2, iy, TARGET_Z + iz))

    # 1. Physical 3-frame warm terracotta kinetic bounce light at impact point (subtle, WCAG flash-safe!)
    if f <= f_hit + 3:
        u_fl = lin(f, f_hit, f_hit + 3)
        impact_flash_light.location = origin + Vector((-14.0, 0.0, 0.0))
        imp_ld.energy = 0.42e5 * ((1.0 - u_fl) ** 1.4)
    else:
        imp_ld.energy = 0.0

    # 2. 72 High-Velocity Multi-Scale Irregular Clay Shards & Fine Grit!
    for i, ob_s in enumerate(shards):
        vel, rspd = shard_specs[i]
        # Advance 0.022s on impact frame so shards visibly explode outward right on the hit frame!
        dt_eff = dt + 0.022
        pos = origin + vel * dt_eff + Vector((0.0, 0.0, -540.0 * dt_eff * dt_eff))
        if pos.z < FLOOR_Z + 1.5:
            pos.z = FLOOR_Z + 1.5
        sc_s = max(0.01, 1.0 - max(0.0, dt - 0.50) / 0.56)
        set_vis(ob_s, sc_s > 0.05)
        ob_s.location = pos
        ob_s.rotation_euler = Euler((rspd.x * dt_eff, rspd.y * dt_eff, rspd.z * dt_eff), "XYZ")
        ob_s.scale = Vector((sc_s, sc_s, sc_s))

    # 3. 18 Layered Ultra-Soft Fresnel-Faded Billowing Clay Dust Clouds!
    if dt > 0.65:
        for ob_pf in dust_puffs:
            set_vis(ob_pf, False)
    else:
        u_p = dt / 0.65
        dust_alpha_val.outputs[0].default_value = (1.0 - u_p) ** 1.45
        for i, ob_pf in enumerate(dust_puffs):
            set_vis(ob_pf, True)
            vel_p = puff_specs[i]
            dt_eff = dt + 0.018
            ob_pf.location = origin + vel_p * (1.0 - exp(-6.8 * dt_eff)) * 0.62
            sc_p = lerp(0.70, 3.10, ease_out(dt_eff, 0.0, 0.65))
            ob_pf.scale = Vector((sc_p, sc_p, sc_p))


# ===========================================================================
# ACT 1 (Frames 1..330 | 0.0s–11.0s): HIGH-IMPACT SHOOTING — 3 STEADY SHOTS!
#   * Shot 1 (  1..130): Steady Hero Range View — Fast 3-Shot Rapid Fire!
#                        #1: pop 4..10, draw 11..28, release 32, impact 38!
#                        #2: pop 46..51, draw 52..67, release 70, impact 75!
#                        #3: pop 84..89, draw 90..104, release 107, impact 112!
#   * Shot 2 (131..225): Ultra-Clear Macro Muzzle Launch Close-Up!
#                        #4: pop 135..147, draw 149..171, hold 172..175, SNAP LAUNCH 176 (high-speed slow-mo muzzle exit 176..198)!
#   * Shot 3 (226..330): Unobstructed Telephoto Bullseye Close-Up (ZERO blocking poles!)
#                        Hit A slams dead-center at f=243; Hit B slams at f=286!
# ===========================================================================
def apply_act1_shooting(f: int):
    set_vis(floor_ob, True)
    set_vis(range_lines, True)
    set_vis(target_stand, True)
    for o in target_pivot.children:
        set_vis(o, True)
    front_bsdf.inputs["Alpha"].default_value = 1.0

    for ob in ALL_ROOT_PARTS:
        set_vis(ob, True)
        ob.location = REST_LOCAL[ob.name].copy()
        ob.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")
    for strand in (draw_cord_l, draw_cord_r, power_band_l, power_band_r, pouch_ob, spring_ob):
        set_vis(strand, True)
    update_deformed_catch(0.0)
    update_deformed_mag_lips(1.0)

    # (pop_start, pop_end, fold_start, draw_end, release_f, impact_f, crater_idx, is_macro_slomo)
    SHOTS = [
        (  4,  10,  11,  28,  32,  38, 0, False),  # Shot #1 — ACCELERATED! Hits at 1.27s!
        ( 46,  51,  52,  67,  70,  75, 1, False),  # Shot #2 — Rapid follow-up!
        ( 84,  89,  90, 104, 107, 112, 2, False),  # Shot #3 — Third bullseye strike!
        (135, 147, 149, 171, 176, 206, 3, True),   # Shot #4 — MACRO MUZZLE LAUNCH CLOSE-UP!
        (228, 232, 232, 234, 235, 243, 3, False),  # Shot #5 — Telephoto Bullseye SLAM A (f=243)
        (271, 275, 275, 277, 278, 286, 4, False),  # Shot #6 — Telephoto Bullseye SLAM B (f=286)
    ]

    if f <= 225:
        impacts_for_fx = [(38, 0), (75, 1), (112, 2)]
    else:
        impacts_for_fx = [(38, 0), (75, 1), (112, 2), (243, 3), (286, 4)]

    # Trigger pull pulses
    u_trig = 0.0
    for ps, pe, _, _, _, _, _, _ in SHOTS[:4]:
        if ps - 3 <= f <= pe + 3:
            if f < ps:
                u_trig = smooth(f, ps - 3, ps)
            elif f <= pe - 1:
                u_trig = 1.0
            else:
                u_trig = 1.0 - smooth(f, pe - 1, pe + 3)
    update_deformed_trigger(u_trig)

    # Pouch draw, elastic whip wave, recoil kick & muzzle air-puff ring!
    pouch_rest = Vector((0.0, 0.0, POUCH_Z))
    pouch_pinch = Vector((-10.0, 0.0, POUCH_Z))
    pouch_draw = Vector((-124.0, 0.0, POUCH_Z))
    pouch_pos_w = pouch_rest.copy()
    pouch_fold = 0.0
    band_sag = 0.8
    band_whip = 0.0
    wave_amp = 0.0
    wave_phase = 0.0
    root_tilt_y = 0.0
    root_kick_x = 0.0

    for ob_g in ball_ghosts:
        set_vis(ob_g, False)
    for ob_m, _ in muzzle_motes:
        set_vis(ob_m, False)

    for ps, pe, fs, de, rf, imf, _, is_macro in SHOTS[:4]:
        fold_mid = fs + max(4, int((de - fs) * 0.25))
        snap_dur = 5 if is_macro else 3  # Slightly stretched high-speed snap in macro close-up so you see every detail!
        if fs <= f < fold_mid:
            t = smoother(f, fs, fold_mid)
            pouch_pos_w = lerp_v(pouch_rest, pouch_pinch, t)
            pouch_fold = t
            band_sag = lerp(0.8, 0.0, t)
        elif fold_mid <= f < de:
            t = smoother(f, fold_mid, de)
            pouch_pos_w = lerp_v(pouch_pinch, pouch_draw, t)
            pouch_fold = 1.0
            band_sag = 0.0
            root_tilt_y = rad(-2.6 * t)
        elif de <= f < rf:
            # Taut full-draw anticipation micro-tremor!
            trem_z = 0.55 * sin((f - de) * 2.5)
            trem_y = 0.28 * cos((f - de) * 2.0)
            pouch_pos_w = pouch_draw + Vector((0.0, trem_y, trem_z))
            pouch_fold = 1.0
            band_sag = 0.0
            root_tilt_y = rad(-2.6)
        elif rf <= f < rf + 38:
            dt = (f - rf) / FPS
            if f <= rf + snap_dur:
                t = ease_in(f, rf, rf + snap_dur)
                pouch_pos_w = lerp_v(pouch_draw, pouch_rest + Vector((14.0, 0.0, 0.0)), t)
                pouch_fold = 1.0
                band_whip = 11.5 * t * (1.0 - t)
                wave_amp = 4.2 * t
                wave_phase = (f - rf) * 2.2
            else:
                dt2 = (f - (rf + snap_dur)) / FPS
                osc_x = 12.0 * exp(-5.8 * dt2) * cos(2.0 * pi * 5.2 * dt2)
                osc_z = 4.4 * exp(-5.2 * dt2) * sin(2.0 * pi * 5.6 * dt2)
                pouch_pos_w = pouch_rest + Vector((osc_x, 0.0, max(-1.5, osc_z)))
                pouch_fold = 1.0 - smooth(f, rf + snap_dur, rf + snap_dur + 12)
                band_whip = 11.0 * damped_osc(dt2, 6.2, 5.8)
                wave_amp = 5.5 * exp(-7.2 * dt2)
                wave_phase = (f - rf) * 2.6
                band_sag = lerp(0.0, 0.8, clamp01(dt2 * 2.5))
            # Crisp kinetic wrist/frame recoil snap right as ball clears the fork!
            kick_impulse = (1.0 - exp(-42.0 * dt)) * exp(-7.5 * dt)
            root_tilt_y = rad(-2.6 * exp(-18.0 * dt) + 5.8 * kick_impulse * cos(2.0 * pi * 4.2 * dt - 0.2))
            root_kick_x = -5.2 * kick_impulse

            # Subtle real clay/chalk dust motes & soft puffs shaking off pouch at fork exit!
            f_exit = rf + snap_dur - 1
            if f_exit <= f <= f_exit + 14:
                dt_m = (f - f_exit + 0.35) / FPS
                u_m = lin(f, f_exit, f_exit + 14)
                mdust_alpha_val.outputs[0].default_value = (1.0 - u_m) ** 1.4
                for idx_m, (ob_m, is_puff) in enumerate(muzzle_motes):
                    set_vis(ob_m, True)
                    vm = muzzle_mote_specs[idx_m]
                    if is_puff:
                        ob_m.location = Vector((8.0, 0.0, FIRE_LINE_Z)) + vm * (1.0 - exp(-6.5 * dt_m)) * 0.45
                        sc_m = lerp(0.45, 2.20, u_m)
                        ob_m.scale = Vector((sc_m, sc_m, sc_m))
                    else:
                        ob_m.location = Vector((6.0, 0.0, FIRE_LINE_Z)) + vm * dt_m + Vector((0.0, 0.0, -320.0 * dt_m * dt_m))
                        sc_m = max(0.05, 1.0 - u_m * 0.85)
                        ob_m.scale = Vector((sc_m, sc_m, sc_m))

    slingshot_root.location = ROOT_PIVOT + Vector((root_kick_x, 0.0, 0.0))
    slingshot_root.rotation_euler = Euler((0.0, root_tilt_y, 0.0), "XYZ")
    root_rot_m = Euler((0.0, root_tilt_y, 0.0), "XYZ").to_matrix()

    draw_payout = max(0.0, -pouch_pos_w.x)
    roller_rad_abs = rad(270.5 * clamp01(draw_payout / 124.0))
    roller_rot_y = -roller_rad_abs - rad(band_whip * 1.1)
    clamp_l.rotation_euler = Euler((0.0, roller_rot_y, 0.0), "XYZ")
    clamp_r.rotation_euler = Euler((0.0, roller_rot_y, 0.0), "XYZ")

    pouch_eul = Euler((0.0, -rad(90.0 * pouch_fold), 0.0), "XYZ")
    pouch_rot_m = pouch_eul.to_matrix()
    update_deformable_pouch(pouch_fold)
    pouch_ob.location = pouch_pos_w - ROOT_PIVOT
    pouch_ob.rotation_euler = pouch_eul
    mag_pouch_clip.location = pouch_pos_w - ROOT_PIVOT
    mag_pouch_clip.rotation_euler = pouch_eul
    n52_magnet.location = pouch_pos_w - ROOT_PIVOT
    n52_magnet.rotation_euler = pouch_eul
    update_two_track_rigging(pouch_pos_w, pouch_fold, roller_rad_abs, sag=band_sag,
                             whip_x=band_whip, wave_amp=wave_amp, wave_phase=wave_phase)

    # Magazine follower & spring rise cleanly with each shot
    shots_fired_so_far = sum(1 for ps, _, _, _, _, _, _, _ in SHOTS[:4] if f >= ps)
    PITCH = 8.08
    dz_fol = 17.45 + min(4, shots_fired_so_far) * PITCH
    follower.location = REST_LOCAL[follower.name] + Vector((0.0, 0.0, dz_fol))
    spring_ob.location = world_to_root((0.0, 0.0, -0.85))
    spring_ob.scale = Vector((1.0, 1.0, max(1.0, (10.6 + dz_fol) / 10.0)))

    # 7 Clay Balls + Subtle Aerodynamic Air-Wake Streak on Flying Ball
    pouch_ball_w = pouch_pos_w + pouch_rot_m @ Vector((0.0, 0.0, -7.10))
    clip_open = 0.0

    for k, b_ob in enumerate(clay_balls):
        b_ob.scale = Vector((1.0, 1.0, 1.0))
        b_ob.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")
        if k < len(SHOTS):
            ps, pe, fs, de, rf, imf, c_idx, is_macro = SHOTS[k]
            snap_dur = 5 if is_macro else 3
            iy, iz = IMPACT_COORDS[c_idx]
            if k >= 4 and f < 226:
                set_vis(b_ob, False)
                continue
            if k >= 4:
                # Incoming telephoto bullseye shots (#5 hits f=243, #6 hits f=286)
                f_in0 = imf - 10
                if f_in0 <= f < imf:
                    set_vis(b_ob, True)
                    t = lin(f, f_in0, imf)
                    bx = lerp(175.0, TARGET_X - 5.2, t)
                    bz = lerp(TARGET_Z + iz - 2.5, TARGET_Z + iz, t) + 1.8 * sin(pi * t)
                    b_ob.location = Vector((bx, iy * t, bz))
                    # Horizontal velocity stretch ONLY — ZERO rotation on stretched sphere!
                    b_ob.scale = Vector((1.75, 0.94, 0.94))
                    for gi, ob_g in enumerate(ball_ghosts):
                        set_vis(ob_g, True)
                        ob_g.location = b_ob.location - Vector(((gi + 1) * 4.6, 0.0, 0.0))
                        ob_g.scale = Vector((1.65, 0.91, 0.91))
                else:
                    set_vis(b_ob, False)
                continue

            if f < ps:
                set_vis(b_ob, True)
                stack_z = 28.15 + dz_fol + max(0, 5 - k) * PITCH
                b_ob.location = slingshot_root.location + root_rot_m @ (Vector((0.0, 0.0, min(85.5, stack_z))) - ROOT_PIVOT)
            elif f < pe:
                set_vis(b_ob, True)
                z_cur = lerp(86.0, CATCH_BALL_Z, ease_out(f, ps, pe))
                clip_open = max(clip_open, clip_flex_for_ball_z(z_cur))
                b_ob.location = slingshot_root.location + root_rot_m @ (Vector((0.0, 0.0, z_cur)) - ROOT_PIVOT)
            elif f < rf:
                set_vis(b_ob, True)
                b_ob.location = slingshot_root.location + root_rot_m @ (pouch_ball_w - ROOT_PIVOT)
            elif f <= rf + snap_dur:
                set_vis(b_ob, True)
                t = ease_in(f, rf, rf + snap_dur)
                bx = pouch_pos_w.x + 7.10 + 18.0 * (t ** 2)
                b_ob.location = slingshot_root.location + root_rot_m @ (Vector((bx, 0.0, FIRE_LINE_Z)) - ROOT_PIVOT)
                b_ob.scale = Vector((1.0 + 0.65 * t, 0.96, 0.96))
                if t > 0.45:
                    for gi, ob_g in enumerate(ball_ghosts):
                        set_vis(ob_g, True)
                        ob_g.location = b_ob.location - Vector(((gi + 1) * 3.8 * t, 0.0, 0.0))
                        ob_g.scale = Vector((1.45, 0.92, 0.92))
            elif f < imf:
                set_vis(b_ob, True)
                if is_macro:
                    # Dramatic high-speed slow-mo muzzle exit flying cleanly across right half of macro frame!
                    t = lin(f, rf + snap_dur, rf + snap_dur + 18)
                    bx = lerp(22.0, 265.0, ease_out(f, rf + snap_dur, rf + snap_dur + 18))
                    b_ob.location = Vector((bx, 0.0, FIRE_LINE_Z + 1.2 * sin(pi * t)))
                    # Pure horizontal aerodynamic motion smear — tightly overlapping ghosts!
                    b_ob.scale = Vector((1.85, 0.94, 0.94))
                    for gi, ob_g in enumerate(ball_ghosts):
                        set_vis(ob_g, True)
                        ob_g.location = b_ob.location - Vector(((gi + 1) * 4.8, 0.0, 0.0))
                        ob_g.scale = Vector((1.75, 0.91, 0.91))
                else:
                    t = lin(f, rf + snap_dur, imf)
                    bx = lerp(24.0, TARGET_X - 5.2, t)
                    bz = lerp(FIRE_LINE_Z, TARGET_Z + iz, t) + 2.8 * sin(pi * t)
                    b_ob.location = Vector((bx, iy * t, bz))
                    b_ob.scale = Vector((2.20, 0.92, 0.92))
                    for gi, ob_g in enumerate(ball_ghosts):
                        set_vis(ob_g, True)
                        ob_g.location = b_ob.location - Vector(((gi + 1) * 6.0, 0.0, 0.0))
                        ob_g.scale = Vector((2.05, 0.89, 0.89))
            else:
                set_vis(b_ob, False)
        else:
            set_vis(b_ob, True)
            stack_z = 28.15 + dz_fol + max(0, 6 - k) * PITCH
            b_ob.location = slingshot_root.location + root_rot_m @ (Vector((0.0, 0.0, min(78.0, stack_z))) - ROOT_PIVOT)
    update_deformed_clip_petals(clip_open)
    update_impact_fx(f, impacts_for_fx)

    # 3 ROCK-STEADY PURPOSEFUL SHOOTING CAMERAS (with visceral micro-shock ONLY at launch/impact!)
    if f <= 130:
        # SHOT 1 (0.0s–4.3s): Steady Hero Range View — Fast 3-Shot Rapid Fire!
        t = smoother(f, 1, 130)
        cam_loc = lerp_v((-268, -295, 196), (-255, -300, 194), t)
        cam_tgt = lerp_v((58, 2, 134), (68, 2, 135), t)
        shake = compute_camera_shake(f, [(32, 2.0), (38, 4.0), (70, 2.0), (75, 4.0), (107, 2.0), (112, 4.2)])
        aim_cam(cam_loc, cam_tgt, lens=35.0, fstop=6.3, focus_pt=(50, 0, 134), shake=shake)
    elif f <= 225:
        # SHOT 2 (4.3s–7.5s): CRYSTAL-CLEAR ELEVATED 3/4 MACRO MUZZLE LAUNCH CLOSE-UP!
        # Sees 100% of full-draw pouch + vivid clay ball + BOTH Ø17.6mm flush rollers spinning + fork mouth + ball exit!
        t = smoother(f, 131, 225)
        cam_loc = lerp_v((-165, -285, 206), (-148, -280, 202), t)
        cam_tgt = lerp_v((-26, 0, 132), (-10, 0, 134), t)
        shake = compute_camera_shake(f, [(176, 2.2), (180, 4.4)])
        aim_cam(cam_loc, cam_tgt, lens=44.0, fstop=5.6, focus_pt=(-12, 0, 134), shake=shake)
    else:
        # SHOT 3 (7.5s–11.0s): UNOBSTRUCTED TELEPHOTO BULLSEYE IMPACT CLOSE-UP (ZERO blocking poles!)
        t = smoother(f, 226, 330)
        cam_loc = lerp_v((116, -278, 162), (124, -270, 160), t)
        cam_tgt = (328, 0, 145)
        shake = compute_camera_shake(f, [(243, 3.0), (286, 3.0)])
        aim_cam(cam_loc, cam_tgt, lens=48.0, fstop=4.8, focus_pt=(330, 0, 142), shake=shake)


# ===========================================================================
# ACT 2 & 3 (Frames 331..870 | 11.0s–29.0s): ONE UNBROKEN 18-SECOND SINGLE TAKE!
#   ZERO cuts, ZERO camera jumps — ONE liquid-smooth breathing studio dolly!
#   * 331..630 (10.0s): Slow, deliberate 3-layer disassembly + calm full-exploded hold
#   * 631..870 ( 8.0s): Seamless slow bolt-by-bolt reassembly + X-ray magazine click-lock
# ===========================================================================
def apply_unbroken_disassembly_reassembly(f: int):
    set_vis(floor_ob, False)
    set_vis(range_lines, False)
    set_vis(target_stand, False)
    for o in target_pivot.children:
        set_vis(o, False)
    for ob in shards + dust_puffs + ball_ghosts + [m[0] for m in muzzle_motes]:
        set_vis(ob, False)
    imp_ld.energy = 0.0

    slingshot_root.location = ROOT_PIVOT.copy()
    slingshot_root.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")
    update_deformed_clip_petals(0.0)
    update_deformable_pouch(0.0)

    for ob in ALL_ROOT_PARTS:
        set_vis(ob, True)
        ob.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")

    # Unified smooth displacement factors across the ENTIRE 18-second unbroken take:
    #   Each factor = 0 when assembled, 1 when exploded!
    if f <= 630:
        # ---- SLOW LAYER-BY-LAYER DISASSEMBLY (10.0 full seconds!) ----
        # Layer 1 (352..422): Magazine + follower + spring + dovetail baseplate drop smoothly down
        d_mag_in  = smoother(f, 352, 404)
        d_mag_sub = smoother(f, 372, 422)
        # Layer 2 (422..502): Top pouch, 08 nozzle, compact fork, Ø17.6mm rollers, bearings & M4 axles glide up/out
        d_pouch   = smoother(f, 422, 464)
        d_rolb    = smoother(f, 434, 476)
        d_rol     = smoother(f, 448, 494)
        d_m4j     = smoother(f, 444, 486)
        d_fork    = smoother(f, 456, 502)
        # Layer 3 (502..582): 6x M3 bolts spin out first, then clamshell grip opens exposing 09 trigger & 04 catch
        d_m3      = smoother(f, 502, 548)
        d_shells  = smoother(f, 524, 574)
        d_core    = smoother(f, 540, 582)
        bolt_spin_m3   = -720.0 * d_m3
        bolt_spin_m4j  = -720.0 * d_m4j
        bolt_spin_rolb = -720.0 * d_rolb
        front_alpha = 1.0
        u_trig = 0.0
        cam_u = sin(pi * lin(d_mag_in, 0.08, 0.52)) if 0.08 <= d_mag_in <= 0.52 else 0.0
        lip_cam = 1.0 - smooth(d_mag_in, 0.05, 0.35)
    else:
        # ---- SEAMLESS SLOW STEP-BY-STEP REASSEMBLY (8.0 full seconds, SAME CAMERA!) ----
        # Stage A (634..706): Grip core -> shells close -> 6x M3 bolts thread tight
        d_core    = 1.0 - smoother(f, 634, 664)
        d_shells  = 1.0 - smoother(f, 654, 684)
        d_m3      = 1.0 - smoother(f, 676, 706)
        # Stage B (706..792): Compact fork + 2x M4 cross-bolts -> flush rollers + bearings + axles -> top pouch/bands
        d_fork    = 1.0 - smoother(f, 706, 734)
        d_m4j     = 1.0 - smoother(f, 724, 750)
        d_rol     = 1.0 - smoother(f, 740, 768)
        d_rolb    = 1.0 - smoother(f, 758, 782)
        d_pouch   = 1.0 - smoother(f, 768, 792)
        # Stage C (792..862): Magazine assembles + X-ray front grip reveals loaded mag clicking locked!
        d_mag_sub = 1.0 - smoother(f, 792, 822)
        d_mag_in  = 1.0 - smoother(f, 824, 854)
        bolt_spin_m3   = 1080.0 * (1.0 - d_m3)
        bolt_spin_m4j  = 1080.0 * (1.0 - d_m4j)
        bolt_spin_rolb = 1080.0 * (1.0 - d_rolb)
        # Smooth X-ray reveal as magazine slides home & clicks locked (f=814..864)
        front_alpha = 1.0 - 0.80 * smooth(f, 814, 828) * (1.0 - smooth(f, 856, 868))
        u_trig = 0.65 * sin(pi * lin(f, 662, 674)) if 662 <= f <= 674 else 0.0
        u_in = 1.0 - d_mag_in
        cam_u = sin(pi * lin(u_in, 0.38, 0.94)) if 0.38 <= u_in <= 0.94 else 0.0
        lip_cam = smooth(u_in, 0.82, 0.98)

    front_bsdf.inputs["Alpha"].default_value = front_alpha
    update_deformed_trigger(u_trig)
    update_deformed_catch(0.172 * cam_u)
    update_deformed_mag_lips(lip_cam)

    # Tighter, cleaner vertical offsets so EVERY part stays 35% BIGGER & SHARPER in 16:9!
    # 1. Grip Core + Clamshell + 6x M3 Bolts
    grip_back.location    = REST_LOCAL[grip_back.name]    + Vector((0.0,  34.0 * d_shells, 0.0))
    grip_front.location   = REST_LOCAL[grip_front.name]   + Vector((0.0, -40.0 * d_shells, 0.0))
    mag_catch.location    = REST_LOCAL[mag_catch.name]    + Vector((-36.0 * d_core, -14.0 * d_core, 0.0))
    feed_trigger.location = REST_LOCAL[feed_trigger.name] + Vector(( 36.0 * d_core, -12.0 * d_core, 0.0))
    for bolt in m3_bolts:
        bolt.location = REST_LOCAL[bolt.name] + Vector((0.0, -64.0 * d_m3, 0.0))
        bolt.rotation_euler = Euler((0.0, rad(bolt_spin_m3), 0.0), "XYZ")
    for nut in m3_nuts:
        nut.location = REST_LOCAL[nut.name] + Vector((0.0, 52.0 * d_shells, 0.0))

    # 2. Compact Fork + Flush Ø17.6mm Rollers + MR84ZZ Bearings + M4 Hardware + Top Pouch
    fork_z = 24.0 * d_fork
    fork.location        = REST_LOCAL[fork.name]        + Vector((0.0, 0.0, fork_z))
    feed_collar.location = REST_LOCAL[feed_collar.name] + Vector((0.0, 0.0, 42.0 * d_fork))
    clamp_l.location     = REST_LOCAL[clamp_l.name]     + Vector((0.0, -34.0 * d_rol, fork_z))
    clamp_r.location     = REST_LOCAL[clamp_r.name]     + Vector((0.0,  34.0 * d_rol, fork_z))
    for idx, s in enumerate((-1, 1)):
        m4_joint_bolts[idx].location  = REST_LOCAL[m4_joint_bolts[idx].name]  + Vector((-38.0 * d_m4j, 0.0, fork_z))
        m4_joint_bolts[idx].rotation_euler = Euler((rad(bolt_spin_m4j), 0.0, 0.0), "XYZ")
        m4_joint_nuts[idx].location   = REST_LOCAL[m4_joint_nuts[idx].name]   + Vector(( 38.0 * d_m4j, 0.0, fork_z))
        cam_bearings[idx].location    = REST_LOCAL[cam_bearings[idx].name]    + Vector((0.0, s * 18.0 * d_rol, fork_z))
        m4_clamp_bolts[idx].location  = REST_LOCAL[m4_clamp_bolts[idx].name]  + Vector((0.0, s * 52.0 * d_rolb, fork_z))
        m4_clamp_bolts[idx].rotation_euler = Euler((0.0, rad(bolt_spin_rolb), 0.0), "XYZ")
        m4_clamp_nuts[idx].location   = REST_LOCAL[m4_clamp_nuts[idx].name]   + Vector((0.0, s * 8.0 * d_fork, fork_z))
        m4_anchor_bolts[idx].location = REST_LOCAL[m4_anchor_bolts[idx].name] + Vector((0.0, s * 46.0 * d_rolb, fork_z))
        m4_anchor_bolts[idx].rotation_euler = Euler((0.0, rad(bolt_spin_rolb), 0.0), "XYZ")
        m4_anchor_nuts[idx].location  = REST_LOCAL[m4_anchor_nuts[idx].name]  + Vector((-22.0 * d_rol, 0.0, fork_z))

    pouch_pos_w = Vector((0.0, 0.0, POUCH_Z + 36.0 * d_pouch))
    pouch_ob.location = pouch_pos_w - ROOT_PIVOT
    mag_pouch_clip.location = pouch_pos_w - ROOT_PIVOT
    n52_magnet.location = (pouch_pos_w - ROOT_PIVOT) + Vector((15.0 * d_pouch, 0.0, 0.0))
    show_bands = (d_pouch < 0.08)
    for st in (draw_cord_l, draw_cord_r, power_band_l, power_band_r):
        set_vis(st, show_bands)
    if show_bands:
        update_two_track_rigging(pouch_pos_w, 0.0, 0.0, sag=0.8)
    set_vis(pouch_ob, True)

    # 3. 7-Round Magazine Subassembly
    mag_z = -34.0 * d_mag_in
    mag_body.location = REST_LOCAL[mag_body.name] + Vector((0.0, 0.0, mag_z))
    follower.location = REST_LOCAL[follower.name] + Vector((0.0, 0.0, mag_z + lerp(14.0, -20.0, d_mag_sub)))
    lock_pin.location = REST_LOCAL[lock_pin.name] + Vector((0.0, 0.0, mag_z - 38.0 * d_mag_sub))
    mag_base.location = REST_LOCAL[mag_base.name] + Vector((0.0, -20.0 * d_mag_sub, mag_z - 30.0 * d_mag_sub))
    set_vis(spring_ob, True)
    sp_z_bot = mag_z + lerp(-0.5, -20.0, d_mag_sub)
    spring_ob.location = world_to_root((0.0, 0.0, sp_z_bot))
    spring_ob.scale = Vector((1.0, 1.0, lerp(2.5, 3.8, d_mag_sub)))

    for k, b_ob in enumerate(clay_balls):
        b_ob.scale = Vector((1.0, 1.0, 1.0))
        b_ob.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")
        if k == 0:
            set_vis(b_ob, True)
            b_ob.location = Vector((0.0, 0.0, CATCH_BALL_Z + 28.0 * d_pouch))
        elif k < 6:
            set_vis(b_ob, d_mag_in > 0.06 or front_alpha < 0.95)
            b_ob.location = Vector((0.0, 0.0, (24.0 + k * 8.1) + mag_z))
        else:
            set_vis(b_ob, False)

    # ONE TRUE UNBROKEN C2-SMOOTH CAMERA ACROSS ALL 540 FRAMES (ZERO cuts, ZERO piecewise jumps, generous top/bottom margins!)
    u_exp = smoother(f, 348, 582) * (1.0 - smoother(f, 632, 858))
    ang = lerp(rad(-130.0), rad(-104.0), u_exp) + rad(4.0) * smoother(f, 331, 870)
    dist = lerp(430.0, 710.0, u_exp)
    tgt_z = lerp(70.0, 50.0, u_exp)
    cam_z = lerp(136.0, 146.0, u_exp)
    aim_cam((dist * cos(ang), dist * sin(ang), cam_z), (0.0, 0.0, tgt_z), lens=50.0, fstop=8.0, focus_pt=(0.0, 0.0, tgt_z))


def apply_master(f: int):
    if f <= 330:
        apply_act1_shooting(f)
    else:
        apply_unbroken_disassembly_reassembly(f)


if MODE == "preview":
    # 6 Critical Director Preview Frames to visually audit EVERY fix before full render!
    #   f=38  Shot 1 Accelerated First Shot Bullseye Impact (1.27s!)
    #   f=172 Shot 2 Macro Muzzle Close-Up Full Draw (check pouch & flush rollers!)
    #   f=183 Shot 2 Macro Muzzle Close-Up Ball Blasting Out + Air Ring + Band Wave!
    #   f=244 Shot 3 Unobstructed Telephoto Bullseye SLAM (shock-ring + 56 shards + -44 deg kick, ZERO poles!)
    #   f=605 Shot 4 Unbroken Single-Take Full Exploded Hold (check big sharp framing!)
    #   f=840 Shot 4 Unbroken Single-Take X-Ray Magazine Click-Lock!
    preview_frames = [183, 245]
    print(f"\n=== RENDERING {len(preview_frames)} V4 CINEMA 1080P PREVIEW FRAMES ===", flush=True)
    for pf in preview_frames:
        sc.frame_set(pf)
        apply_master(pf)
        bpy.context.view_layer.update()
        out_p = PREV_DIR / f"v4_prev_{pf:04d}.png"
        sc.render.filepath = str(out_p)
        bpy.ops.render.render(write_still=True)
        print(f"  [PREVIEW] f={pf:04d} -> {out_p.name}", flush=True)
    print("V4 PREVIEW COMPLETE!", flush=True)
elif MODE == "range":
    todo = [f for a, b in FRAME_RANGES for f in range(a, b + 1)]
    print(f"\n=== PATCH-RENDERING {len(todo)} V4 FRAMES ===", flush=True)
    for f in todo:
        out_p = FRAMES_DIR / f"f_{f:04d}.png"
        sc.frame_set(f)
        apply_master(f)
        bpy.context.view_layer.update()
        sc.render.filepath = str(out_p)
        bpy.ops.render.render(write_still=True)
        print(f"  [PATCH] f={f:04d}", flush=True)
    print("PATCH RENDER COMPLETE!", flush=True)
elif MODE == "render":
    print(f"\n=== RENDERING ALL {TOTAL_3D_FRAMES} V4 CINEMA 1080P FRAMES ===", flush=True)
    for f in range(1, TOTAL_3D_FRAMES + 1):
        out_p = FRAMES_DIR / f"f_{f:04d}.png"
        sc.frame_set(f)
        apply_master(f)
        bpy.context.view_layer.update()
        sc.render.filepath = str(out_p)
        bpy.ops.render.render(write_still=True)
        if f % 60 == 0 or f == 1 or f == TOTAL_3D_FRAMES:
            print(f"  [FRAME] {f:04d}/{TOTAL_3D_FRAMES} ({100.0 * f / TOTAL_3D_FRAMES:5.1f}%)", flush=True)
    print("ALL 870 V4 CINEMA FRAMES RENDERED!", flush=True)
