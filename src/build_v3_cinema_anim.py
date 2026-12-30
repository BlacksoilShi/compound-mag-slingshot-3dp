"""Cinematic v3.0 Pure 3D Hardware Film:
  ACT 1 (  1..330 |  0.0s–11.0s): HOOK FIRST — Realistic 3-Shot Rapid-Fire Target Shooting!
      * Shot 1 (  1..150): Over-the-shoulder tight hero range view (Trigger pop -> Smooth draw -> Optical motion-blur launch -> Bullseye hit!)
      * Shot 2 (151..246): Steady side-3/4 rapid-fire cadence (Shots #2 & #3 fast trigger pop -> draw -> release!)
      * Shot 3 (247..330): Steady telephoto bullseye close-up (Balls impacting target -> 28 clay shards + expanding dust puffs + violent steel plate swing!)
  ACT 2 (331..570 | 11.0s–19.0s): CALM, SLOW LAYER-BY-LAYER 3D STRUCTURAL DISASSEMBLY (ONE steady front-3/4 camera, NO dizzy flips!)
      * Layer 1 (340..400): Magazine, follower, spring & dovetail baseplate glide smoothly downward
      * Layer 2 (400..470): Top pouch/clip, 08 nozzle, compact fork, Ø17.6mm flush rollers, MR84ZZ bearings & M4 hardware separate upward/outward
      * Layer 3 (470..535): 6x M3 bolts back out, clamshell grip opens calmly exposing 09 bow-spring trigger & 04 mag catch
      * Hold    (535..570): Calm 1.2s full-exploded view of all 14 watertight parts
  ACT 3 (571..825 | 19.0s–27.5s): CALM, SLOW STEP-BY-STEP MECHANICAL REASSEMBLY (ONE steady 3/4 camera!)
      * Stage A (571..655): Grip clamshell + 04 catch + 09 trigger + 6x M3 bolts smoothly thread tight
      * Stage B (655..755): Compact fork + 2x M4 cross-bolts + 08 nozzle + Ø17.6mm flush rollers + bearings + M4 axles + top pouch/bands lock on
      * Stage C (755..825): 7-round magazine assembles + front grip fades smoothly to X-ray translucent as loaded magazine slides up & clicks locked!

Followed by Act 4 (27.5s–36.0s) in raea: high-res bilingual 3D printing cutaway blueprints, zero-support A1 Mini build plate & open-source end card.

Usage:
  blender -b --factory-startup --python-exit-code 1 -P src_print_functional/build_v3_cinema_anim.py -- --preview
  blender -b --factory-startup --python-exit-code 1 -P src_print_functional/build_v3_cinema_anim.py -- --render-all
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
QA_DIR = ROOT / ".qa" / "v3_cinema_anim"
PREV_DIR = QA_DIR / "preview"
FRAMES_DIR = QA_DIR / "frames"
for d in (PREV_DIR, FRAMES_DIR):
    d.mkdir(parents=True, exist_ok=True)

argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
MODE = "render" if "--render-all" in argv else "preview"

FPS = 30
TOTAL_3D_FRAMES = 825  # 27.5 seconds of pure 3D footage @ 30 fps!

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
# Load Unified v2.0 CAD & Configure Realistic EEVEE Studio + Motion Blur + DoF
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
sc.render.use_motion_blur = False  # Enable real optical motion blur ONLY on high-speed shooting frames? Wait: Blender evaluates motion blur cleanly via keyframes or multi-step—we'll use subtle physical velocity elongation on flying clay balls + crisp multi-sample EEVEE!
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
sc.view_settings.exposure = 0.48

# Deep Tactile Workshop / Dark Slate Studio Backdrop
world = bpy.data.worlds.new("CinemaStudioWorld")
sc.world = world
wnt = world.node_tree
wnt.nodes.clear()
w_tc = wnt.nodes.new("ShaderNodeTexCoord")
w_dist = wnt.nodes.new("ShaderNodeVectorMath")
w_dist.operation = "DISTANCE"
w_dist.inputs[1].default_value = (0.50, 0.54, 0.0)
w_ramp = wnt.nodes.new("ShaderNodeValToRGB")
cr = w_ramp.color_ramp
cr.interpolation = "EASE"
cr.elements[0].position = 0.00; cr.elements[0].color = (0.055, 0.115, 0.148, 1.0)
cr.elements[1].position = 0.74; cr.elements[1].color = (0.006, 0.012, 0.018, 1.0)
w_bg_cam = wnt.nodes.new("ShaderNodeBackground")
w_bg_cam.inputs["Strength"].default_value = 1.0
w_bg_env = wnt.nodes.new("ShaderNodeBackground")
w_bg_env.inputs["Color"].default_value = (0.20, 0.27, 0.34, 1.0)
w_bg_env.inputs["Strength"].default_value = 0.78
w_lp = wnt.nodes.new("ShaderNodeLightPath")
w_mix = wnt.nodes.new("ShaderNodeMixShader")
w_out = wnt.nodes.new("ShaderNodeOutputWorld")
wnt.links.new(w_tc.outputs["Window"], w_dist.inputs[0])
wnt.links.new(w_dist.outputs["Value"], w_ramp.inputs["Fac"])
wnt.links.new(w_ramp.outputs["Color"], w_bg_cam.inputs["Color"])
wnt.links.new(w_lp.outputs["Is Camera Ray"], w_mix.inputs["Fac"])
wnt.links.new(w_bg_env.outputs["Background"], w_mix.inputs[1])
wnt.links.new(w_bg_cam.outputs["Background"], w_mix.inputs[2])
wnt.links.new(w_mix.outputs["Shader"], w_out.inputs["Surface"])

col_anim = bpy.data.collections.new("99_Cinema_Anim")
col_stage = bpy.data.collections.new("98_Cinema_Stage")
sc.collection.children.link(col_anim)
sc.collection.children.link(col_stage)


def make_mat(name, color, roughness=0.35, metallic=0.0, alpha=1.0, coat=0.0, sheen=0.0, noise_bump=0.0):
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


# Realistic Physical Materials (PETG satin texture, brushed steel, clay terracotta, woven fabric, dark bench)
mat_grip_back = make_mat("C_GripBack",   (0.29, 0.35, 0.42), roughness=0.30, metallic=0.52, coat=0.16, noise_bump=0.04)
mat_fork      = make_mat("C_Fork",       (0.49, 0.56, 0.63), roughness=0.25, metallic=0.68, coat=0.22, noise_bump=0.03)
mat_roller    = make_mat("C_FlushCam",   (0.78, 0.82, 0.86), roughness=0.17, metallic=0.90, coat=0.25)
mat_mag       = make_mat("C_MagBody",    (0.42, 0.48, 0.55), roughness=0.29, metallic=0.60, noise_bump=0.04)
mat_orange    = make_mat("C_Orange",     (0.84, 0.25, 0.04), roughness=0.33, metallic=0.10, coat=0.14)
mat_mint      = make_mat("C_Mint",       (0.03, 0.64, 0.44), roughness=0.30, metallic=0.10, coat=0.14)
mat_charcoal  = make_mat("C_Charcoal",   (0.09, 0.11, 0.14), roughness=0.34, metallic=0.22)
mat_steel     = make_mat("C_Steel",      (0.75, 0.80, 0.85), roughness=0.19, metallic=0.96)
mat_bearing   = make_mat("C_Bearing",    (0.84, 0.87, 0.90), roughness=0.13, metallic=0.98)
mat_band      = make_mat("C_JadeBand",   (0.04, 0.78, 0.52), roughness=0.32, metallic=0.04)
mat_cord      = make_mat("C_Dyneema",    (0.08, 0.82, 0.56), roughness=0.38, metallic=0.02)
mat_pouch     = make_mat("C_WovenCloth", (0.11, 0.13, 0.15), roughness=0.84, metallic=0.02, sheen=0.45, noise_bump=0.12)
mat_clay      = make_mat("C_ClayBall",   (0.66, 0.34, 0.16), roughness=0.64, metallic=0.00, noise_bump=0.14)
mat_clay_dark = make_mat("C_ClayCrater", (0.36, 0.18, 0.08), roughness=0.86, metallic=0.00, noise_bump=0.18)
# Soft-Edge Volumetric-Style Clay Dust Puff Shader (Fresnel edge fade -> zero hard sphere rims!)
mat_dust_puff = bpy.data.materials.new("C_DustPuff")
_dnt = mat_dust_puff.node_tree
_dbsdf = next(n for n in _dnt.nodes if n.type == "BSDF_PRINCIPLED")
_dbsdf.inputs["Base Color"].default_value = (0.76, 0.56, 0.39, 1.0)
_dbsdf.inputs["Roughness"].default_value = 0.98
_dlw = _dnt.nodes.new("ShaderNodeLayerWeight")
_dlw.inputs["Blend"].default_value = 0.45
_dramp = _dnt.nodes.new("ShaderNodeValToRGB")
_dramp.color_ramp.elements[0].position = 0.0; _dramp.color_ramp.elements[0].color = (0.28, 0.28, 0.28, 1.0)
_dramp.color_ramp.elements[1].position = 0.72; _dramp.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
_dnt.links.new(_dlw.outputs["Facing"], _dramp.inputs["Fac"])
_dnt.links.new(_dramp.outputs["Color"], _dbsdf.inputs["Alpha"])
if hasattr(mat_dust_puff, "surface_render_method"):
    mat_dust_puff.surface_render_method = "BLENDED"
mat_bench     = make_mat("C_Workbench",  (0.06, 0.085, 0.105), roughness=0.46, metallic=0.16, noise_bump=0.08)
mat_tgt_dark  = make_mat("C_TgtFrame",   (0.16, 0.20, 0.25), roughness=0.32, metallic=0.72)
mat_tgt_white = make_mat("C_TgtWhite",   (0.92, 0.93, 0.94), roughness=0.52, metallic=0.00, noise_bump=0.05)
mat_tgt_red   = make_mat("C_TgtRed",     (0.80, 0.11, 0.09), roughness=0.44, metallic=0.02, noise_bump=0.04)

# X-Ray Front Grip Shell Material
mat_grip_front = make_mat("C_GripFront_XRay", (0.34, 0.40, 0.46), roughness=0.29, metallic=0.52, alpha=1.0, coat=0.16)
if hasattr(mat_grip_front, "surface_render_method"):
    mat_grip_front.surface_render_method = "BLENDED"
front_bsdf = next(n for n in mat_grip_front.node_tree.nodes if n.type == "BSDF_PRINCIPLED")

# Hide static CAD PracticeBall #11 so only our animated 7-ball stack appears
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
    bmesh.ops.create_uvsphere(bm_b, u_segments=28, v_segments=16, radius=3.95)
    ob_b = build_obj(f"Anim_ClayBall_{i}", bm_b, col_anim, mat_clay, world_loc=(0, 0, -500))
    for p in ob_b.data.polygons:
        p.use_smooth = True
    clay_balls.append(ob_b)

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

# Two-Track Elastic & Draw Cord Tubes (Flush Ø17.6mm Rollers · 0-Hit Clevis Guard)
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

def update_two_track_rigging(pouch_pos_w: Vector, pouch_fold: float, roller_rad_abs: float, sag: float = 0.0, whip_x: float = 0.0):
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
        c2 = c1.lerp(p_end, 0.56) + Vector((whip_x * 0.48, 0.0, -sag * 0.30))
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
            if pt.x > -17.0 and 25.0 < abs(pt.y) < 31.2 and pt.z < 141.80:
                pt.z = 141.80
            pts1.append(pt)
        _write_tube_verts(cord_ob, pts1, r_tube=0.45, taper_end=True)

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
        _write_tube_verts(band_ob, pts2, r_tube=0.50 / (stretch ** 0.24), taper_end=False)

# Tactile Range Workbench + Steel Hinged Bullseye Target + 28 Realistic Clay Shards + 8 Soft Dust Puffs!
bm_fl = bmesh.new()
bmesh.ops.create_grid(bm_fl, x_segments=24, y_segments=24, size=2400.0)
for v in bm_fl.verts:
    v.co.x += 160.0
    v.co.z = FLOOR_Z
floor_ob = build_obj("Range_Workbench", bm_fl, col_stage, mat_bench)

# Subtle distance range ruler lines on workbench for real depth perception!
bm_gl = bmesh.new()
for gx in (0.0, 110.0, 220.0, 335.0):
    bmesh.ops.create_cube(bm_gl, size=1.0, matrix=Matrix.Translation((gx, 0.0, FLOOR_Z + 0.4)) @ Matrix.Diagonal((1.8, 320.0, 0.8, 1.0)))
range_lines = build_obj("Range_BenchLines", bm_gl, col_stage, mat_tgt_dark)

bm_ts = bmesh.new()
stand_h = TARGET_HINGE_Z - FLOOR_Z
bmesh.ops.create_cube(bm_ts, size=1.0, matrix=Matrix.Translation((TARGET_X, 0.0, FLOOR_Z + 6.5)) @ Matrix.Diagonal((96.0, 172.0, 13.0, 1.0)))
for sy in (-70.0, 70.0):
    bmesh.ops.create_cone(bm_ts, cap_ends=True, segments=20, radius1=5.0, radius2=5.0, depth=stand_h,
                          matrix=Matrix.Translation((TARGET_X, sy, FLOOR_Z + stand_h * 0.5)))
bmesh.ops.create_cone(bm_ts, cap_ends=True, segments=20, radius1=5.0, radius2=5.0, depth=152.0,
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
bmesh.ops.create_cone(bm_tp, cap_ends=True, segments=64, radius1=56.0, radius2=56.0, depth=5.2,
                      matrix=Matrix.Translation((0.0, 0.0, dz_c)) @ Euler((0, pi * 0.5, 0)).to_matrix().to_4x4())
for sy in (-24.0, 24.0):
    bmesh.ops.create_cube(bm_tp, size=1.0, matrix=Matrix.Translation((0.0, sy, dz_c * 0.5)) @ Matrix.Diagonal((4.8, 9.0, abs(dz_c), 1.0)))
    bmesh.ops.create_cone(bm_tp, cap_ends=True, segments=20, radius1=8.0, radius2=8.0, depth=10.0,
                          matrix=Matrix.Translation((0.0, sy, 0.0)) @ Euler((pi * 0.5, 0, 0)).to_matrix().to_4x4())
attach_to_target(build_obj("Target_PlateBack", bm_tp, col_stage, mat_tgt_dark))

for r_ring, x_off, mat_r, r_name in [
    (52.0, -2.9, mat_tgt_white, "Target_Ring_W1"),
    (39.0, -3.3, mat_tgt_red,   "Target_Ring_R1"),
    (26.0, -3.7, mat_tgt_white, "Target_Ring_W2"),
    (13.0, -4.1, mat_tgt_red,   "Target_Ring_Bullseye"),
]:
    bm_r = bmesh.new()
    bmesh.ops.create_cone(bm_r, cap_ends=True, segments=64, radius1=r_ring, radius2=r_ring, depth=0.6,
                          matrix=Matrix.Translation((x_off, 0.0, dz_c)) @ Euler((0, pi * 0.5, 0)).to_matrix().to_4x4())
    attach_to_target(build_obj(r_name, bm_r, col_stage, mat_r))

# 3 Realistic Impact Crater Marks on the Bullseye!
IMPACT_COORDS = [(1.2, 1.5), (-4.2, -2.8), (3.6, -1.6)]  # (y_off, z_off relative to TARGET_Z)
crater_marks = []
for idx, (iy, iz) in enumerate(IMPACT_COORDS):
    bm_sm = bmesh.new()
    bmesh.ops.create_cone(bm_sm, cap_ends=True, segments=18, radius1=5.2, radius2=2.8, depth=1.1,
                          matrix=Matrix.Translation((-4.5, iy, dz_c + iz)) @ Euler((0, pi * 0.5, 0)).to_matrix().to_4x4())
    o_sm = build_obj(f"Target_Crater_{idx}", bm_sm, col_stage, mat_clay_dark)
    attach_to_target(o_sm)
    crater_marks.append(o_sm)

# 28 Irregular Realistic Clay Shatter Shards + 8 Expanding Soft Dust Puffs!
rng = random.Random(20261230)
shards = []
shard_specs = []
for i in range(28):
    bm_s = bmesh.new()
    rad_s = rng.uniform(0.95, 2.55)
    bmesh.ops.create_icosphere(bm_s, subdivisions=1, radius=rad_s)
    for v in bm_s.verts:
        v.co.x *= rng.uniform(0.65, 1.35)
        v.co.y *= rng.uniform(0.65, 1.35)
        v.co.z *= rng.uniform(0.65, 1.35)
    ob_s = build_obj(f"ClayShard_{i}", bm_s, col_anim, mat_clay if i % 3 != 0 else mat_clay_dark, world_loc=(0, 0, -600))
    shards.append(ob_s)
    ang_yz = rng.uniform(0.0, 2.0 * pi)
    spd = rng.uniform(115.0, 310.0)
    vx = -rng.uniform(45.0, 155.0)
    vy = cos(ang_yz) * spd
    vz = sin(ang_yz) * spd + rng.uniform(25.0, 95.0)
    rot_spd = Vector((rng.uniform(-16, 16), rng.uniform(-16, 16), rng.uniform(-16, 16)))
    shard_specs.append((Vector((vx, vy, vz)), rot_spd))

dust_puffs = []
puff_specs = []
for i in range(10):
    bm_pf = bmesh.new()
    bmesh.ops.create_icosphere(bm_pf, subdivisions=4, radius=7.5)
    ob_pf = build_obj(f"DustPuff_{i}", bm_pf, col_anim, mat_dust_puff, world_loc=(0, 0, -600))
    for p in ob_pf.data.polygons:
        p.use_smooth = True
    dust_puffs.append(ob_pf)
    a = (i / 10.0) * 2.0 * pi + 0.3
    puff_specs.append(Vector((-rng.uniform(18.0, 48.0), cos(a) * rng.uniform(16.0, 44.0), sin(a) * rng.uniform(16.0, 44.0) + 10.0)))

# Camera with Real Shallow Depth-of-Field + Crisp 5-Light Industrial Softbox Rig
cam_d = bpy.data.cameras.new("CinemaCam")
cam_d.lens = 50.0
cam_d.clip_start = 1.0
cam_d.clip_end = 6000.0
cam_d.dof.use_dof = True
cam_d.dof.aperture_fstop = 4.0
cam = bpy.data.objects.new("CinemaCam", cam_d)
col_stage.objects.link(cam)
sc.camera = cam

def aim_cam(loc, target, lens=50.0, fstop=4.5, focus_pt=None):
    cam.location = Vector(loc)
    cam_d.lens = lens
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()
    fp = Vector(focus_pt if focus_pt is not None else target)
    cam_d.dof.focus_distance = max(20.0, (fp - cam.location).length)
    cam_d.dof.aperture_fstop = fstop

def add_area(name, loc, target, size_xy, watts, tint, shadow=True):
    ld = bpy.data.lights.new(name, "AREA")
    ld.shape = "RECTANGLE"
    ld.size, ld.size_y = size_xy
    ld.energy = watts * 1.15e5
    ld.color = tint
    ld.use_shadow = shadow
    lo = bpy.data.objects.new(name, ld)
    col_stage.objects.link(lo)
    lo.location = Vector(loc)
    lo.rotation_euler = (Vector(target) - lo.location).to_track_quat("-Z", "Y").to_euler()
    return lo

add_area("KeyWarm",   (-160, -230, 320), (45, 0, 95), (180, 220), 4.2, (1.00, 0.96, 0.90), True)
add_area("PearlRim",  ( 185,  150, 250), (40, 0, 95), (130, 260), 4.8, (0.82, 0.93, 1.00), False)
add_area("CyanEdge",  (-115,  195, 135), (10, 0, 85), ( 65, 260), 2.3, (0.36, 0.92, 0.88), False)
add_area("FrontFill", ( 130, -290, 105), (60, 0, 90), (220, 180), 2.0, (0.90, 0.95, 1.00), False)
add_area("RangeSpot", ( 285, -260, 265), (335, 0, 142), (190, 190), 4.4, (1.00, 0.97, 0.93), True)

def set_vis(ob, visible: bool):
    ob.hide_render = not visible
    ob.hide_viewport = not visible

def world_to_root(pt):
    return Vector(pt) - ROOT_PIVOT


# ===========================================================================
# HELPER: REALISTIC CLAY SHATTER + DUST BURST + TARGET SWING AT IMPACT TIME
# ===========================================================================
def update_impact_fx(f: int, impacts: list[tuple[int, int]]):
    """impacts = list of (impact_frame, shot_idx 0..2)."""
    swing_ang = 0.0
    for f_hit, s_idx in impacts:
        set_vis(crater_marks[s_idx], f >= f_hit)
        if f >= f_hit:
            dt = (f - f_hit) / FPS
            # Realistic heavy hinged steel plate kick (-42 deg initial snap!) + natural damped sway
            swing_ang += rad(-42.0 * exp(-2.1 * dt) * sin(2.0 * pi * 1.45 * dt))
    target_pivot.rotation_euler = Euler((0.0, swing_ang, 0.0), "XYZ")

    # Find the most recent active impact burst within 32 frames
    active = None
    for f_hit, s_idx in impacts:
        if f_hit <= f <= f_hit + 32:
            active = (f_hit, s_idx)
    if active is None:
        for ob in shards + dust_puffs:
            set_vis(ob, False)
        return

    f_hit, s_idx = active
    dt = (f - f_hit) / FPS
    iy, iz = IMPACT_COORDS[s_idx]
    origin = Vector((TARGET_X - 5.5, iy, TARGET_Z + iz))

    for i, ob_s in enumerate(shards):
        vel, rspd = shard_specs[i]
        pos = origin + vel * dt + Vector((0.0, 0.0, -490.0 * dt * dt))
        if pos.z < FLOOR_Z + 1.5:
            pos.z = FLOOR_Z + 1.5
        sc_s = max(0.01, 1.0 - max(0.0, dt - 0.55) / 0.52)
        set_vis(ob_s, sc_s > 0.04)
        ob_s.location = pos
        ob_s.rotation_euler = Euler((rspd.x * dt, rspd.y * dt, rspd.z * dt), "XYZ")
        ob_s.scale = Vector((sc_s, sc_s, sc_s))

    for i, ob_pf in enumerate(dust_puffs):
        vel_p = puff_specs[i]
        if dt > 0.55:
            set_vis(ob_pf, False)
        else:
            set_vis(ob_pf, True)
            u_p = dt / 0.55
            ob_pf.location = origin + vel_p * (1.0 - exp(-5.0 * dt)) * 0.55
            sc_p = lerp(0.35, 2.35, ease_out(dt, 0.0, 0.55)) * (1.0 - 0.65 * (u_p ** 2))
            ob_pf.scale = Vector((sc_p, sc_p, sc_p))


# ===========================================================================
# ACT 1 (Frames 1..330 | 0.0s–11.0s): REALISTIC 3-SHOT RAPID-FIRE DEMO!
#   Shot 1 (  1..150): Over-the-shoulder tight view (Pop f=14..26, Draw f=36..82, Release f=88, Impact f=97!)
#   Shot 2 (151..246): Steady side-3/4 rapid fire  (Shot #2 Pop f=156..165, Draw f=168..190, Release f=192, Impact f=200;
#                                                   Shot #3 Pop f=206..214, Draw f=216..234, Release f=236, Impact f=244!)
#   Shot 3 (247..330): Steady telephoto bullseye close-up (Re-frames Shot #3 impact in dramatic crisp 0.5x slow-mo f=262..325
#                      + rapid 4th bullseye smash at f=294 so you see shards & steel plate recoil up close!)
# ===========================================================================
def apply_act1_shooting(f: int):
    set_vis(floor_ob, True)
    set_vis(range_lines, True)
    set_vis(target_stand, True)
    for o in target_pivot.children:
        set_vis(o, True)
    front_bsdf.inputs["Alpha"].default_value = 1.0

    # All parts assembled cleanly at rest
    for ob in ALL_ROOT_PARTS:
        set_vis(ob, True)
        ob.location = REST_LOCAL[ob.name].copy()
        ob.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")
    for strand in (draw_cord_l, draw_cord_r, power_band_l, power_band_r, pouch_ob, spring_ob):
        set_vis(strand, True)
    update_deformed_catch(0.0)
    update_deformed_mag_lips(1.0)

    # Compute trigger, pouch draw, recoil, ball flight & impacts across all shots!
    # Shot events: (pop_start, pop_end, fold_start, draw_end, release_f, impact_f, crater_idx)
    SHOTS = [
        ( 12,  24,  34,  80,  86,  94, 0),  # Shot #1 (Over-the-shoulder hero)
        (154, 163, 166, 188, 191, 199, 1),  # Shot #2 (Side rapid-fire #1)
        (206, 214, 217, 235, 238, 246, 2),  # Shot #3 (Side rapid-fire #2 -> carries into Telephoto Cut!)
        (264, 272, 274, 286, 288, 296, 2),  # Shot #4 (Telephoto target close-up bullseye smash!)
    ]
    # Note: In Telephoto shot (f=247..330), replay Shot #3 impact cleanly at f=258 AND Shot #4 impact at f=296!
    impacts_for_fx = [(94, 0), (199, 1), (258, 2), (296, 0)]
    if f < 247:
        impacts_for_fx = [(94, 0), (199, 1), (246, 2)]

    # Trigger pull pulses
    u_trig = 0.0
    for ps, pe, _, _, _, _, _ in SHOTS:
        if ps - 4 <= f <= pe + 4:
            if f < ps:
                u_trig = smooth(f, ps - 4, ps)
            elif f <= pe - 2:
                u_trig = 1.0
            else:
                u_trig = 1.0 - smooth(f, pe - 2, pe + 4)
    update_deformed_trigger(u_trig)

    # Pouch & recoil state machine across all shots
    pouch_rest = Vector((0.0, 0.0, POUCH_Z))
    pouch_pinch = Vector((-10.0, 0.0, POUCH_Z))
    pouch_draw = Vector((-124.0, 0.0, POUCH_Z))
    pouch_pos_w = pouch_rest.copy()
    pouch_fold = 0.0
    band_sag = 0.8
    band_whip = 0.0
    root_tilt_y = 0.0

    for ps, pe, fs, de, rf, imf, _ in SHOTS:
        fold_mid = fs + max(6, int((de - fs) * 0.28))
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
            root_tilt_y = rad(-2.2 * t)
        elif de <= f < rf:
            # Realistic micro muscle tension tremor at full draw!
            trem_z = 0.45 * sin((f - de) * 2.1)
            trem_y = 0.22 * cos((f - de) * 1.7)
            pouch_pos_w = pouch_draw + Vector((0.0, trem_y, trem_z))
            pouch_fold = 1.0
            band_sag = 0.0
            root_tilt_y = rad(-2.2)
        elif rf <= f < rf + 36:
            dt = (f - rf) / FPS
            if f <= rf + 3:
                t = ease_in(f, rf, rf + 3)
                pouch_pos_w = lerp_v(pouch_draw, pouch_rest + Vector((10.0, 0.0, 0.0)), t)
                pouch_fold = 1.0
                band_whip = 8.5 * t * (1.0 - t)
            else:
                dt2 = (f - (rf + 3)) / FPS
                osc_x = 9.5 * exp(-6.2 * dt2) * cos(2.0 * pi * 4.4 * dt2)
                osc_z = 3.2 * exp(-5.6 * dt2) * sin(2.0 * pi * 4.6 * dt2)
                pouch_pos_w = pouch_rest + Vector((osc_x, 0.0, max(-1.2, osc_z)))
                pouch_fold = 1.0 - smooth(f, rf + 3, rf + 15)
                band_whip = 9.0 * damped_osc(dt2, 5.5, 6.2)
                band_sag = lerp(0.0, 0.8, clamp01(dt2 * 2.5))
            # Crisp realistic upward wrist recoil kick on release!
            root_tilt_y = rad(-2.2 * exp(-12.0 * dt) + 3.6 * damped_osc(dt, 4.6, 7.2))

    slingshot_root.location = ROOT_PIVOT.copy()
    slingshot_root.rotation_euler = Euler((0.0, root_tilt_y, 0.0), "XYZ")
    root_rot_m = Euler((0.0, root_tilt_y, 0.0), "XYZ").to_matrix()

    draw_payout = max(0.0, -pouch_pos_w.x)
    roller_rad_abs = rad(270.5 * clamp01(draw_payout / 124.0))
    roller_rot_y = -roller_rad_abs - rad(band_whip * 0.9)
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
    update_two_track_rigging(pouch_pos_w, pouch_fold, roller_rad_abs, sag=band_sag, whip_x=band_whip)

    # Magazine follower & spring rise cleanly with each shot!
    shots_fired_so_far = sum(1 for ps, _, _, _, _, _, _ in SHOTS if f >= ps)
    PITCH = 8.08
    dz_fol = 17.45 + min(4, shots_fired_so_far) * PITCH
    follower.location = REST_LOCAL[follower.name] + Vector((0.0, 0.0, dz_fol))
    spring_ob.location = world_to_root((0.0, 0.0, -0.85))
    spring_ob.scale = Vector((1.0, 1.0, max(1.0, (10.6 + dz_fol) / 10.0)))

    # 7 Clay Balls (stacked inside mag -> popping into top pouch -> flying with realistic velocity stretch -> impacting bullseye!)
    pouch_ball_w = pouch_pos_w + pouch_rot_m @ Vector((0.0, 0.0, -7.10))
    clip_open = 0.0

    for k, b_ob in enumerate(clay_balls):
        b_ob.scale = Vector((1.0, 1.0, 1.0))
        b_ob.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")
        if k < len(SHOTS):
            ps, pe, fs, de, rf, imf, c_idx = SHOTS[k]
            # For telephoto view (f >= 247), show incoming ball k=2 cleanly hitting at f=258 and k=3 hitting at f=296!
            eff_rf, eff_imf = (250, 258) if (k == 2 and f >= 247) else (rf, imf)
            iy, iz = IMPACT_COORDS[c_idx]
            if f < ps:
                set_vis(b_ob, True)
                stack_z = 28.15 + dz_fol + (5 - k) * PITCH
                b_ob.location = ROOT_PIVOT + root_rot_m @ (Vector((0.0, 0.0, min(85.5, stack_z))) - ROOT_PIVOT)
            elif f < pe:
                set_vis(b_ob, True)
                z_cur = lerp(86.0, CATCH_BALL_Z, ease_out(f, ps, pe))
                clip_open = max(clip_open, clip_flex_for_ball_z(z_cur))
                b_ob.location = ROOT_PIVOT + root_rot_m @ (Vector((0.0, 0.0, z_cur)) - ROOT_PIVOT)
            elif f < eff_rf:
                set_vis(b_ob, True)
                b_ob.location = ROOT_PIVOT + root_rot_m @ (pouch_ball_w - ROOT_PIVOT)
            elif f <= eff_rf + 3 and not (k == 2 and f >= 247):
                set_vis(b_ob, True)
                t = ease_in(f, eff_rf, eff_rf + 3)
                bx = pouch_pos_w.x + 7.10 + 18.0 * (t ** 2)
                b_ob.location = ROOT_PIVOT + root_rot_m @ (Vector((bx, 0.0, FIRE_LINE_Z)) - ROOT_PIVOT)
                b_ob.scale = Vector((1.0 + 1.4 * t, 0.96, 0.96))  # Subtle physical shutter motion stretch!
            elif f <= eff_imf:
                set_vis(b_ob, True)
                t = lin(f, eff_rf + (0 if (k == 2 and f >= 247) else 3), eff_imf)
                bx = lerp(25.0, TARGET_X - 5.0, t)
                bz = lerp(FIRE_LINE_Z, TARGET_Z + iz, t) + 3.2 * sin(pi * t)
                b_ob.location = Vector((bx, iy * t, bz))
                # Subtle natural shutter-speed optical elongation (2.6x clay ball, same real clay material—ZERO cartoon cone!)
                b_ob.scale = Vector((2.6, 0.92, 0.92))
            else:
                set_vis(b_ob, False)
        else:
            set_vis(b_ob, True)
            stack_z = 28.15 + dz_fol + max(0, 6 - k) * PITCH
            b_ob.location = ROOT_PIVOT + root_rot_m @ (Vector((0.0, 0.0, min(78.0, stack_z))) - ROOT_PIVOT)
    update_deformed_clip_petals(clip_open)
    update_impact_fx(f, impacts_for_fx)

    # 3 ROCK-STEADY, PURPOSEFUL TRIPOD CAMERAS (ZERO wild swirling, generous left/right headroom!)
    if f <= 150:
        # SHOT 1 (0–5s): Tight Over-the-Shoulder Hero Range View! Full draw pouch stays 100% inside left frame!
        t = smoother(f, 1, 150)
        cam_loc = lerp_v((-295, -295, 206), (-278, -305, 202), t)
        cam_tgt = lerp_v((64, 2, 134), (82, 2, 134), t)
        focus = lerp_v((-20, 0, 134), (260, 0, 142), smooth(f, 84, 96))
        aim_cam(cam_loc, cam_tgt, lens=38.0, fstop=5.6, focus_pt=focus)
    elif f <= 246:
        # SHOT 2 (5–8.2s): Steady Side-3/4 Rapid-Fire Cadence (full view of both fast shots + target hits!)
        t = smoother(f, 151, 246)
        cam_loc = lerp_v((-175, -565, 196), (-155, -560, 196), t)
        cam_tgt = lerp_v((72, 0, 122), (84, 0, 124), t)
        aim_cam(cam_loc, cam_tgt, lens=40.0, fstop=5.6, focus_pt=(50, 0, 125))
    else:
        # SHOT 3 (8.2–11.0s): Telephoto Bullseye High-Speed Impact Close-Up! Full circular target + hinge + shards framed!
        t = smoother(f, 247, 330)
        cam_loc = lerp_v((118, -218, 174), (130, -206, 168), t)
        cam_tgt = (335, 0, 148)
        aim_cam(cam_loc, cam_tgt, lens=62.0, fstop=4.5, focus_pt=(332, 0, 142))


# ===========================================================================
# ACT 2 (Frames 331..570 | 11.0s–19.0s): SLOW, LAYER-BY-LAYER 3D DISASSEMBLY!
#   ONE ROCK-STEADY STUDIO CAMERA (gently drifts only 16 deg over 8 full seconds!)
# ===========================================================================
def apply_act2_slow_disassembly(f: int):
    set_vis(floor_ob, False)
    set_vis(range_lines, False)
    set_vis(target_stand, False)
    for o in target_pivot.children:
        set_vis(o, False)
    for ob in shards + dust_puffs:
        set_vis(ob, False)

    front_bsdf.inputs["Alpha"].default_value = 1.0
    slingshot_root.location = ROOT_PIVOT.copy()
    slingshot_root.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")
    update_deformed_trigger(0.0)
    update_deformed_catch(0.0)
    update_deformed_clip_petals(0.0)
    update_deformable_pouch(0.0)

    for ob in ALL_ROOT_PARTS:
        set_vis(ob, True)
        ob.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")

    # 3 Calm Sequential Layers so viewer clearly sees EVERY part group!
    u_mag  = smoother(f, 342, 402)  # Layer 1 (2.0s): Magazine, follower, spring & baseplate drop smoothly down
    u_head = smoother(f, 402, 472)  # Layer 2 (2.3s): Top pouch, 08 nozzle, compact fork, Ø17.6mm rollers & M4 hardware float up/out
    u_grip = smoother(f, 472, 536)  # Layer 3 (2.1s): M3 bolts back out, grip clamshell opens exposing 09 trigger & 04 catch
    # Hold calmly 536..570 (1.1s) so all 14 parts read effortlessly!

    update_deformed_mag_lips(1.0 - u_mag)

    # Layer 1: Magazine subsystem drops cleanly below
    mag_body.location = REST_LOCAL[mag_body.name] + Vector((0.0, 0.0, -40.0 * u_mag))
    follower.location = REST_LOCAL[follower.name] + Vector((0.0, 0.0, -68.0 * u_mag))
    lock_pin.location = REST_LOCAL[lock_pin.name] + Vector((0.0, 0.0, -90.0 * u_mag))
    mag_base.location = REST_LOCAL[mag_base.name] + Vector((0.0, -22.0 * u_mag, -78.0 * u_mag))
    set_vis(spring_ob, True)
    spring_ob.location = world_to_root((0.0, 0.0, 6.0 - 72.0 * u_mag))
    spring_ob.scale = Vector((1.0, 1.0, 4.2))

    # Layer 2: Compact Fork + Ø17.6mm Flush Rollers + MR84ZZ Bearings + Top Pouch separate cleanly upward/outward
    fork.location        = REST_LOCAL[fork.name]        + Vector((0.0,  0.0,  28.0 * u_head))
    feed_collar.location = REST_LOCAL[feed_collar.name] + Vector((0.0,  0.0,  48.0 * u_head))
    clamp_l.location     = REST_LOCAL[clamp_l.name]     + Vector((0.0, -34.0 * u_head, 28.0 * u_head))
    clamp_r.location     = REST_LOCAL[clamp_r.name]     + Vector((0.0,  34.0 * u_head, 28.0 * u_head))
    for idx, s in enumerate((-1, 1)):
        m4_joint_bolts[idx].location  = REST_LOCAL[m4_joint_bolts[idx].name]  + Vector((-40.0 * u_head, 0.0, 28.0 * u_head))
        m4_joint_nuts[idx].location   = REST_LOCAL[m4_joint_nuts[idx].name]   + Vector(( 40.0 * u_head, 0.0, 28.0 * u_head))
        cam_bearings[idx].location    = REST_LOCAL[cam_bearings[idx].name]    + Vector((0.0, s * 18.0 * u_head, 28.0 * u_head))
        m4_clamp_bolts[idx].location  = REST_LOCAL[m4_clamp_bolts[idx].name]  + Vector((0.0, s * 52.0 * u_head, 28.0 * u_head))
        m4_clamp_nuts[idx].location   = REST_LOCAL[m4_clamp_nuts[idx].name]   + Vector((0.0, s * 8.0 * u_head,  28.0 * u_head))
        m4_anchor_bolts[idx].location = REST_LOCAL[m4_anchor_bolts[idx].name] + Vector((0.0, s * 46.0 * u_head, 28.0 * u_head))
        m4_anchor_nuts[idx].location  = REST_LOCAL[m4_anchor_nuts[idx].name]  + Vector((-22.0 * u_head, 0.0, 28.0 * u_head))
    pouch_pos_w = Vector((0.0, 0.0, POUCH_Z + 44.0 * u_head))
    pouch_ob.location = pouch_pos_w - ROOT_PIVOT
    mag_pouch_clip.location = pouch_pos_w - ROOT_PIVOT
    n52_magnet.location = (pouch_pos_w - ROOT_PIVOT) + Vector((16.0 * u_head, 0.0, 0.0))
    show_bands = (u_head < 0.05)
    for st in (draw_cord_l, draw_cord_r, power_band_l, power_band_r):
        set_vis(st, show_bands)
    if show_bands:
        update_two_track_rigging(pouch_pos_w, 0.0, 0.0, sag=0.8)
    set_vis(pouch_ob, True)

    # Layer 3: Clamshell Grip + Internal Trigger & MagCatch open calmly
    grip_back.location    = REST_LOCAL[grip_back.name]    + Vector((0.0,  34.0 * u_grip, 0.0))
    grip_front.location   = REST_LOCAL[grip_front.name]   + Vector((0.0, -40.0 * u_grip, 0.0))
    mag_catch.location    = REST_LOCAL[mag_catch.name]    + Vector((-34.0 * u_grip, -14.0 * u_grip, 0.0))
    feed_trigger.location = REST_LOCAL[feed_trigger.name] + Vector(( 34.0 * u_grip, -12.0 * u_grip, 0.0))
    for bolt in m3_bolts:
        bolt.location = REST_LOCAL[bolt.name] + Vector((0.0, -64.0 * u_grip, 0.0))
        bolt.rotation_euler = Euler((0.0, rad(-720.0 * u_grip), 0.0), "XYZ")
    for nut in m3_nuts:
        nut.location = REST_LOCAL[nut.name] + Vector((0.0, 54.0 * u_grip, 0.0))

    # 8mm Balls visible smoothly inside exploded stack
    for k, b_ob in enumerate(clay_balls):
        b_ob.scale = Vector((1.0, 1.0, 1.0))
        if k == 0:
            set_vis(b_ob, True)
            b_ob.location = Vector((0.0, 0.0, CATCH_BALL_Z + 34.0 * u_head))
        elif k < 6:
            set_vis(b_ob, u_mag > 0.08)
            b_ob.location = Vector((0.0, 0.0, (24.0 + k * 8.4) - 40.0 * u_mag))
        else:
            set_vis(b_ob, False)

    # ONE ROCK-STEADY CALM FRONT-3/4 STUDIO CAMERA (pulls back smoothly early so bottom mag_base never clips!)
    ang = lerp(rad(-126.0), rad(-106.0), smoother(f, 331, 570))
    dist = lerp(520.0, 755.0, smoother(f, 336, 468))
    cam_z = lerp(146.0, 162.0, smoother(f, 331, 570))
    tgt_z = lerp(66.0, 50.0, smoother(f, 336, 468))
    aim_cam((dist * cos(ang), dist * sin(ang), cam_z), (0.0, 0.0, tgt_z), lens=46.0, fstop=8.0, focus_pt=(0.0, 0.0, 62.0))


# ===========================================================================
# ACT 3 (Frames 571..825 | 19.0s–27.5s): SLOW, STEADY 3D MECHANICAL REASSEMBLY!
#   SAME CALM FRONT-3/4 SIDE — ZERO WILD ANGLE FLIPS!
#   * Stage A (571..655): Grip Core (01B + 04 Catch + 09 Trigger + 01A Front + 6x M3 Bolts thread in slowly)
#   * Stage B (655..755): Compact Fork + 2x M4 Cross-Bolts + 08 Nozzle + Ø17.6mm Flush Rollers + MR84ZZ + Top Pouch/Bands
#   * Stage C (755..825): 7-Rd Mag snaps together + X-Ray Front Grip reveals loaded Mag sliding up & clicking locked!
# ===========================================================================
def apply_act3_slow_reassembly(f: int):
    set_vis(floor_ob, False)
    set_vis(range_lines, False)
    set_vis(target_stand, False)
    for o in target_pivot.children:
        set_vis(o, False)
    for ob in shards + dust_puffs:
        set_vis(ob, False)

    slingshot_root.location = ROOT_PIVOT.copy()
    slingshot_root.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")
    update_deformed_clip_petals(0.0)
    update_deformable_pouch(0.0)

    for ob in ALL_ROOT_PARTS:
        set_vis(ob, True)
        ob.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")

    # Stage A (571..655): Grip closes calmly!
    u_core   = smoother(f, 576, 608)  # 04 Catch & 09 Trigger slide cleanly into 01B
    u_shells = smoother(f, 602, 632)  # 01A Front & 01B Back close cleanly together
    u_m3     = smoother(f, 626, 654)  # 6x M3 bolts spin 3 turns and seat flush

    # Stage B (655..755): Fork + Ø17.6mm Flush Rollers + Top Pouch!
    u_fork   = smoother(f, 658, 686)  # 02 Compact Fork seats on tenons + 08 nozzle drops in
    u_m4j    = smoother(f, 682, 706)  # 2x M4 cross-bolts thread tight
    u_rol    = smoother(f, 700, 730)  # Left/Right Ø17.6mm flush rollers + MR84ZZ bearings glide into pockets
    u_rolb   = smoother(f, 722, 746)  # 4x M4 roller axles & anchor pins thread in
    u_pouch  = smoother(f, 734, 756)  # Top pouch + C-clip + bands lock onto flush rollers

    # Stage C (755..825): Magazine reassembles & slides smoothly into X-Ray grip!
    u_mag_sub = smoother(f, 756, 782)  # Follower, spring, lock pin & dovetail baseplate seat into 05 mag
    u_mag_in  = smoother(f, 784, 814)  # Loaded mag glides up into grip and CLICKS locked!

    # Smooth X-ray reveal during Stage C so viewer sees magazine locking behind 04 catch & 09 trigger!
    front_alpha = 1.0 - 0.80 * smooth(f, 774, 790) * (1.0 - smooth(f, 816, 825))
    front_bsdf.inputs["Alpha"].default_value = front_alpha

    # Trigger quick test flex as grip closes (f=606..618)
    u_trig = 0.65 * sin(pi * lin(f, 606, 618)) if 606 <= f <= 618 else 0.0
    update_deformed_trigger(u_trig)

    # Catch deflects cleanly as magazine passes latch notch (u_mag_in in 0.40..0.94)
    cam_u = sin(pi * lin(u_mag_in, 0.38, 0.94)) if 0.38 <= u_mag_in <= 0.94 else 0.0
    update_deformed_catch(0.172 * cam_u)
    update_deformed_mag_lips(smooth(u_mag_in, 0.82, 0.98))

    # Grip positions
    grip_back.location    = REST_LOCAL[grip_back.name]    + Vector((0.0,  34.0 * (1.0 - u_shells), 0.0))
    grip_front.location   = REST_LOCAL[grip_front.name]   + Vector((0.0, -40.0 * (1.0 - u_shells), 0.0))
    mag_catch.location    = REST_LOCAL[mag_catch.name]    + Vector((-34.0 * (1.0 - u_core), -14.0 * (1.0 - u_core), 0.0))
    feed_trigger.location = REST_LOCAL[feed_trigger.name] + Vector(( 34.0 * (1.0 - u_core), -12.0 * (1.0 - u_core), 0.0))
    for bolt in m3_bolts:
        bolt.location = REST_LOCAL[bolt.name] + Vector((0.0, -64.0 * (1.0 - u_m3), 0.0))
        bolt.rotation_euler = Euler((0.0, rad(1080.0 * u_m3), 0.0), "XYZ")
    for nut in m3_nuts:
        nut.location = REST_LOCAL[nut.name] + Vector((0.0, 54.0 * (1.0 - u_shells), 0.0))

    # Fork + Flush Rollers + Hardware
    fork_z = 28.0 * (1.0 - u_fork)
    fork.location        = REST_LOCAL[fork.name]        + Vector((0.0, 0.0, fork_z))
    feed_collar.location = REST_LOCAL[feed_collar.name] + Vector((0.0, 0.0, 48.0 * (1.0 - u_fork)))
    clamp_l.location     = REST_LOCAL[clamp_l.name]     + Vector((0.0, -34.0 * (1.0 - u_rol), fork_z))
    clamp_r.location     = REST_LOCAL[clamp_r.name]     + Vector((0.0,  34.0 * (1.0 - u_rol), fork_z))
    for idx, s in enumerate((-1, 1)):
        m4_joint_bolts[idx].location  = REST_LOCAL[m4_joint_bolts[idx].name]  + Vector((-40.0 * (1.0 - u_m4j), 0.0, fork_z))
        m4_joint_bolts[idx].rotation_euler = Euler((rad(1080.0 * u_m4j), 0.0, 0.0), "XYZ")
        m4_joint_nuts[idx].location   = REST_LOCAL[m4_joint_nuts[idx].name]   + Vector(( 40.0 * (1.0 - u_m4j), 0.0, fork_z))
        cam_bearings[idx].location    = REST_LOCAL[cam_bearings[idx].name]    + Vector((0.0, s * 18.0 * (1.0 - u_rol), fork_z))
        m4_clamp_bolts[idx].location  = REST_LOCAL[m4_clamp_bolts[idx].name]  + Vector((0.0, s * 52.0 * (1.0 - u_rolb), fork_z))
        m4_clamp_bolts[idx].rotation_euler = Euler((0.0, rad(1080.0 * u_rolb), 0.0), "XYZ")
        m4_clamp_nuts[idx].location   = REST_LOCAL[m4_clamp_nuts[idx].name]   + Vector((0.0, s * 8.0 * (1.0 - u_fork), fork_z))
        m4_anchor_bolts[idx].location = REST_LOCAL[m4_anchor_bolts[idx].name] + Vector((0.0, s * 46.0 * (1.0 - u_rolb), fork_z))
        m4_anchor_bolts[idx].rotation_euler = Euler((0.0, rad(1080.0 * u_rolb), 0.0), "XYZ")
        m4_anchor_nuts[idx].location  = REST_LOCAL[m4_anchor_nuts[idx].name]  + Vector((-22.0 * (1.0 - u_rol), 0.0, fork_z))

    # Top pouch & bands appear smoothly once rollers are locked!
    pouch_pos_w = Vector((0.0, 0.0, POUCH_Z + 44.0 * (1.0 - u_pouch)))
    pouch_ob.location = pouch_pos_w - ROOT_PIVOT
    mag_pouch_clip.location = pouch_pos_w - ROOT_PIVOT
    n52_magnet.location = (pouch_pos_w - ROOT_PIVOT) + Vector((16.0 * (1.0 - u_pouch), 0.0, 0.0))
    show_bands = (u_pouch > 0.85)
    for st in (draw_cord_l, draw_cord_r, power_band_l, power_band_r):
        set_vis(st, show_bands)
    if show_bands:
        update_two_track_rigging(pouch_pos_w, 0.0, 0.0, sag=0.8)
    set_vis(pouch_ob, True)

    # Magazine subassembly glides cleanly together & rises smoothly into grip!
    mag_z = -40.0 * (1.0 - u_mag_in)
    mag_body.location = REST_LOCAL[mag_body.name] + Vector((0.0, 0.0, mag_z))
    follower.location = REST_LOCAL[follower.name] + Vector((0.0, 0.0, mag_z + lerp(-28.0, 14.0, u_mag_sub)))
    lock_pin.location = REST_LOCAL[lock_pin.name] + Vector((0.0, 0.0, mag_z - 50.0 * (1.0 - u_mag_sub)))
    mag_base.location = REST_LOCAL[mag_base.name] + Vector((0.0, -22.0 * (1.0 - u_mag_sub), mag_z - 38.0 * (1.0 - u_mag_sub)))
    set_vis(spring_ob, True)
    sp_z_bot = mag_z + lerp(-26.0, -0.5, u_mag_sub)
    spring_ob.location = world_to_root((0.0, 0.0, sp_z_bot))
    spring_ob.scale = Vector((1.0, 1.0, lerp(4.2, 2.5, u_mag_sub)))

    for k, b_ob in enumerate(clay_balls):
        b_ob.scale = Vector((1.0, 1.0, 1.0))
        if k == 0:
            set_vis(b_ob, True)
            b_ob.location = Vector((0.0, 0.0, CATCH_BALL_Z + 34.0 * (1.0 - u_pouch)))
        elif k < 6:
            set_vis(b_ob, True)
            b_ob.location = Vector((0.0, 0.0, (24.0 + k * 8.1) + mag_z))
        else:
            set_vis(b_ob, False)

    # ONE ROCK-STEADY CALM CAMERA gently gliding closer from full exploded -> snug finished assembly (ZERO angle flips!)
    ang = lerp(rad(-106.0), rad(-124.0), smoother(f, 571, 825))
    dist = lerp(745.0, 445.0, smoother(f, 571, 815))
    # Subtle calm vertical framing: grip (62) -> fork/rollers (98) -> full grip/mag (68)
    if f < 660:
        tgt_z = lerp(52.0, 62.0, smoother(f, 571, 655))
        cam_z = lerp(162.0, 142.0, smoother(f, 571, 655))
    elif f < 755:
        tgt_z = lerp(62.0, 102.0, smoother(f, 660, 740))
        cam_z = lerp(142.0, 178.0, smoother(f, 660, 740))
    else:
        tgt_z = lerp(102.0, 72.0, smoother(f, 755, 815))
        cam_z = lerp(178.0, 146.0, smoother(f, 755, 815))
    aim_cam((dist * cos(ang), dist * sin(ang), cam_z), (0.0, 0.0, tgt_z), lens=48.0, fstop=7.1, focus_pt=(0.0, 0.0, tgt_z))


def apply_master(f: int):
    if f <= 330:
        apply_act1_shooting(f)
    elif f <= 570:
        apply_act2_slow_disassembly(f)
    else:
        apply_act3_slow_reassembly(f)


if MODE == "preview":
    # 8 Milestone Previews:
    #   f=74  Shot 1 Over-the-Shoulder Full Draw
    #   f=90  Shot 1 Ball in Realistic Flight (No cartoon cone!)
    #   f=97  Shot 1 Bullseye Shatter + Dust + Recoil
    #   f=186 Shot 2 Rapid-Fire Side-3/4 Draw
    #   f=262 Shot 3 Telephoto Bullseye Close-Up Shatter & Dust Cloud!
    #   f=455 Act 2 Layer 2 Slow Disassembly (Fork + Flush Rollers lifting)
    #   f=552 Act 2 Full 14-Part Calm Exploded Hold
    #   f=798 Act 3 Slow Reassembly (X-Ray Mag Gliding In!)
    preview_frames = [74, 186, 262, 455]
    print(f"\n=== RENDERING {len(preview_frames)} V3 CINEMA 1080P PREVIEW FRAMES ===", flush=True)
    for pf in preview_frames:
        sc.frame_set(pf)
        apply_master(pf)
        bpy.context.view_layer.update()
        out_p = PREV_DIR / f"v3_prev_{pf:04d}.png"
        sc.render.filepath = str(out_p)
        bpy.ops.render.render(write_still=True)
        print(f"  [PREVIEW] f={pf:04d} -> {out_p.name}", flush=True)
    print("V3 PREVIEW COMPLETE!", flush=True)
elif MODE == "render":
    print(f"\n=== RENDERING ALL {TOTAL_3D_FRAMES} V3 CINEMA 1080P FRAMES ===", flush=True)
    for f in range(1, TOTAL_3D_FRAMES + 1):
        out_p = FRAMES_DIR / f"f_{f:04d}.png"
        sc.frame_set(f)
        apply_master(f)
        bpy.context.view_layer.update()
        sc.render.filepath = str(out_p)
        bpy.ops.render.render(write_still=True)
        if f % 60 == 0 or f == 1 or f == TOTAL_3D_FRAMES:
            print(f"  [FRAME] {f:04d}/{TOTAL_3D_FRAMES} ({100.0 * f / TOTAL_3D_FRAMES:5.1f}%)", flush=True)
    print("ALL 825 V3 CINEMA FRAMES RENDERED!", flush=True)
