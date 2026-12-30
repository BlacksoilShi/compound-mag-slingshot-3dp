"""Pure 3D Disassembly, Step-by-Step Assembly & Simulated Target Shooting Film (v2.0 Unified Ø17.6mm Flush Rollers).
840 frames @ 30 fps (28.0 s) · 1920x1080 Dark Obsidian Studio EEVEE GPU · 0 BVH overlaps!

Act 1 (  1..120): Hero 3/4 Turn -> Dramatic 14-Part 3D Exploded Disassembly (3D 拆分)
Act 2 (121..430): Step-by-Step Mechanical Assembly (3D 组装: Grip + M3 Bolts -> Compact Fork + Ø17.6mm Flush Rollers + MR84ZZ + M4 Bolts + Top Pouch -> 7-Rd Mag + Balls)
Act 3 (431..780): X-Ray Mag Lock & 1-Step Trigger Pop-Up -> 2-Shot Simulated Shooting with Hinged Bullseye Recoil & Dust Burst -> Tactical Mag Drop
Act 4 (781..840): Clean Hero Showcase Orbit

Usage:
  blender -b --factory-startup --python-exit-code 1 -P src_print_functional/build_v2_showcase_anim.py -- --preview
  blender -b --factory-startup --python-exit-code 1 -P src_print_functional/build_v2_showcase_anim.py -- --render-all
"""
from __future__ import annotations

import math
import sys
from math import cos, exp, pi, radians as rad, sin
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parent.parent
MODEL = ROOT / "3D打印版-供弹可发射改装版" / "弹弓与弹夹-8mm供弹改装工程.blend"
QA_DIR = ROOT / ".qa" / "v2_showcase_anim"
PREV_DIR = QA_DIR / "preview"
FRAMES_DIR = QA_DIR / "frames"
for d in (PREV_DIR, FRAMES_DIR):
    d.mkdir(parents=True, exist_ok=True)

argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
MODE = "render" if "--render-all" in argv else ("audit" if "--audit-only" in argv else "preview")

FPS = 30
TOTAL_FRAMES = 840
SHIFT = 120  # Original 720-frame assembly+shoot choreography runs cleanly on f_orig = f - SHIFT (1..720)!

# Exact Unified v2.0 Constants (Ø17.6mm Flush Rollers · 91.98mm Compact Fork · Raised Clevis Floor)
Y_HALF = 48.6 * 0.244
X_FORK = 48.6 * 0.328
ROLLER_X = -3.60
ROLLER_Y = 35.20
ROLLER_Z = 131.20
ROLLER_R_WRAP = 9.42   # Ø17.6mm flange R=8.80 + 0.42 cord + 0.20 clearance!
POWER_R_WRAP  = 8.15   # Track 2 max R=7.40 + 0.48 band + 0.27 clearance!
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
FLOOR_Z = -132.0
TARGET_X = 355.0
TARGET_Z = 148.0
TARGET_HINGE_Z = 216.0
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


def ease_out_cubic(f: float, f0: float, f1: float) -> float:
    t = 1.0 - lin(f, f0, f1)
    return 1.0 - t * t * t


def ease_in_cubic(f: float, f0: float, f1: float) -> float:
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
# Load Verified Unified v2.0 CAD Scene & Configure Cinematic Dark Studio EEVEE
# ---------------------------------------------------------------------------
bpy.ops.wm.open_mainfile(filepath=str(MODEL), load_ui=False, use_scripts=False)
sc = bpy.context.scene
for lc in sc.view_layers[0].layer_collection.children:
    lc.exclude = lc.name not in ("01_Assembled_组装预览", "00_Demo_参考五金与泥丸")
bpy.context.view_layer.update()

sc.render.engine = "BLENDER_EEVEE"
sc.eevee.taa_render_samples = 24
if hasattr(sc.eevee, "use_raytracing"):
    sc.eevee.use_raytracing = False
if hasattr(sc.eevee, "use_shadows"):
    sc.eevee.use_shadows = True
if hasattr(sc.eevee, "use_gtao"):
    sc.eevee.use_gtao = True
sc.render.resolution_x = 1920
sc.render.resolution_y = 1080
sc.render.resolution_percentage = 100
sc.render.fps = FPS
sc.frame_start = 1
sc.frame_end = TOTAL_FRAMES
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGB"
sc.view_settings.view_transform = "AgX"
try:
    sc.view_settings.look = "AgX - Punchy"
except TypeError:
    pass
sc.view_settings.exposure = 0.58

# Deep Obsidian Architectural Gradient World (Matches our sleek Cycles studio look!)
world = bpy.data.worlds.new("DarkStudioWorld")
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
cr.elements[0].position = 0.00; cr.elements[0].color = (0.048, 0.105, 0.135, 1.0)
cr.elements[1].position = 0.72; cr.elements[1].color = (0.004, 0.009, 0.014, 1.0)
w_bg_cam = wnt.nodes.new("ShaderNodeBackground")
w_bg_cam.inputs["Strength"].default_value = 1.0
w_bg_env = wnt.nodes.new("ShaderNodeBackground")
w_bg_env.inputs["Color"].default_value = (0.14, 0.20, 0.25, 1.0)
w_bg_env.inputs["Strength"].default_value = 0.65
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

col_anim = bpy.data.collections.new("99_Anim_Runtime")
col_stage = bpy.data.collections.new("98_Anim_Stage")
sc.collection.children.link(col_anim)
sc.collection.children.link(col_stage)


def make_mat(name, color, roughness=0.35, metallic=0.0, alpha=1.0, coat=0.0, sheen=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
    if coat > 0 and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = coat
    if sheen > 0 and "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = sheen
    return m


# Tactile Industrial Materials (High specular contrast against dark obsidian studio!)
mat_grip_back = make_mat("S_GripBack",   (0.28, 0.34, 0.40), roughness=0.28, metallic=0.58, coat=0.18)
mat_fork      = make_mat("S_Fork",       (0.48, 0.55, 0.62), roughness=0.24, metallic=0.72, coat=0.22)
mat_roller    = make_mat("S_FlushCam",   (0.76, 0.80, 0.84), roughness=0.18, metallic=0.88, coat=0.25)
mat_mag       = make_mat("S_MagBody",    (0.42, 0.47, 0.54), roughness=0.27, metallic=0.65)
mat_orange    = make_mat("S_Orange",     (0.86, 0.24, 0.04), roughness=0.32, metallic=0.12, coat=0.15)
mat_mint      = make_mat("S_Mint",       (0.03, 0.64, 0.44), roughness=0.30, metallic=0.10, coat=0.15)
mat_charcoal  = make_mat("S_Charcoal",   (0.08, 0.10, 0.13), roughness=0.32, metallic=0.25)
mat_steel     = make_mat("S_Steel",      (0.74, 0.79, 0.84), roughness=0.20, metallic=0.95)
mat_bearing   = make_mat("S_Bearing",    (0.82, 0.85, 0.88), roughness=0.14, metallic=0.98)
mat_band      = make_mat("S_JadeBand",   (0.04, 0.78, 0.52), roughness=0.30, metallic=0.05)
mat_cord      = make_mat("S_Dyneema",    (0.06, 0.84, 0.58), roughness=0.34, metallic=0.04)
mat_pouch     = make_mat("S_WovenCloth", (0.12, 0.14, 0.16), roughness=0.82, metallic=0.02, sheen=0.35)
mat_clay      = make_mat("S_ClayBall",   (0.82, 0.34, 0.08), roughness=0.42, metallic=0.04, coat=0.10)
mat_clay_splat = make_mat("S_ClaySplat", (0.58, 0.24, 0.06), roughness=0.72, metallic=0.00)
mat_stage     = make_mat("S_DarkFloor",  (0.042, 0.068, 0.088), roughness=0.42, metallic=0.14)
mat_target_dark  = make_mat("S_TgtDark",  (0.18, 0.22, 0.28), roughness=0.32, metallic=0.58)
mat_target_white = make_mat("S_TgtWhite", (0.94, 0.96, 0.98), roughness=0.38, metallic=0.02)
mat_target_red   = make_mat("S_TgtRed",   (0.88, 0.12, 0.09), roughness=0.30, metallic=0.05)
mat_tracer = bpy.data.materials.new("S_BallTracer")
mat_tracer.use_nodes = True
_tr_bsdf = next(n for n in mat_tracer.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
_tr_bsdf.inputs["Base Color"].default_value = (1.0, 0.55, 0.16, 1.0)
_tr_bsdf.inputs["Emission Color"].default_value = (1.0, 0.48, 0.12, 1.0)
_tr_bsdf.inputs["Emission Strength"].default_value = 4.5
_tr_bsdf.inputs["Alpha"].default_value = 0.68
if hasattr(mat_tracer, "surface_render_method"):
    mat_tracer.surface_render_method = "BLENDED"

# X-Ray Material for Front Grip Shell
mat_grip_front = make_mat("S_GripFront_XRay", (0.34, 0.40, 0.46), roughness=0.28, metallic=0.58, alpha=1.0, coat=0.18)
if hasattr(mat_grip_front, "surface_render_method"):
    mat_grip_front.surface_render_method = "BLENDED"
front_bsdf = next(n for n in mat_grip_front.node_tree.nodes if n.type == "BSDF_PRINCIPLED")

# Hide the static CAD PracticeBall #11 so only our animated 6-ball magazine stack appears!
for o in list(bpy.data.collections["01_Assembled_组装预览"].objects):
    if o.name.startswith("11_"):
        o.hide_render = True
        o.hide_viewport = True
# Fetch all real CAD parts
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

# 6 x 8mm Practice / Clay Balls
clay_balls = []
for i in range(6):
    bm_b = bmesh.new()
    bmesh.ops.create_uvsphere(bm_b, u_segments=24, v_segments=14, radius=3.94)
    ob_b = build_obj(f"Anim_ClayBall_{i}", bm_b, col_anim, mat_clay, world_loc=(0, 0, -500))
    for p in ob_b.data.polygons:
        p.use_smooth = True
    clay_balls.append(ob_b)

# Soft Woven Cloth Pouch Ribbon
P_NY = 28
P_RING2 = [(-3.80, -0.42), (3.80, -0.42), (3.80, 0.42), (-3.80, 0.42)]
bm_p = bmesh.new()
p_rings = [[bm_p.verts.new((x, -18.2 + 36.4 * iy / P_NY, z)) for x, z in P_RING2] for iy in range(P_NY + 1)]
for iy in range(P_NY):
    r0, r1 = p_rings[iy], p_rings[iy + 1]
    for k in range(4):
        nk = (k + 1) % 4
        bm_p.faces.new([r0[k], r1[k], r1[nk], r0[nk]])
bm_p.faces.new(list(reversed(p_rings[0]))); bm_p.faces.new(p_rings[-1])
pouch_ob = build_obj("Anim_LeatherPouch", bm_p, col_anim, mat_pouch, world_loc=(0.0, 0.0, POUCH_Z), to_root=True)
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

# Two-Track Elastic & Draw Cord Tubes (Updated to Flush Ø17.6mm Rollers with 0-Hit Clevis Guard!)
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

_d_ax_x = ROLLER_X - ANCHOR_X
_d_ax_z = ROLLER_Z - ANCHOR_Z
_d_ax = math.hypot(_d_ax_x, _d_ax_z)
_base_ang = math.atan2(_d_ax_z, _d_ax_x)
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
        if tan.length < 1e-6:
            tan = Vector((1.0, 0.0, 0.0))
        else:
            tan.normalize()
        n1 = prev_n - tan * prev_n.dot(tan)
        if n1.length < 1e-4:
            n1 = Vector((0.0, 0.0, 1.0)) - tan * tan.z
        n1.normalize()
        prev_n = n1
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
        c2 = c1.lerp(p_end, 0.56) + Vector((whip_x * 0.45, 0.0, -sag * 0.30))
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
        _write_tube_verts(cord_ob, pts1, r_tube=0.42, taper_end=True)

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
        _write_tube_verts(band_ob, pts2, r_tube=0.48 / (stretch ** 0.24), taper_end=False)

# Subtle Dark Studio Floor + Hinged Bullseye Target Stand
bm_fl = bmesh.new()
bmesh.ops.create_grid(bm_fl, x_segments=16, y_segments=16, size=2400.0)
for v in bm_fl.verts:
    v.co.x += 160.0
    v.co.z = FLOOR_Z
floor_ob = build_obj("Studio_Floor", bm_fl, col_stage, mat_stage)

bm_ts = bmesh.new()
stand_h = TARGET_HINGE_Z - FLOOR_Z
bmesh.ops.create_cube(bm_ts, size=1.0, matrix=Matrix.Translation((TARGET_X, 0.0, FLOOR_Z + 6.0)) @ Matrix.Diagonal((88.0, 168.0, 12.0, 1.0)))
for sy in (-70.0, 70.0):
    bmesh.ops.create_cone(bm_ts, cap_ends=True, segments=18, radius1=4.5, radius2=4.5, depth=stand_h,
                          matrix=Matrix.Translation((TARGET_X, sy, FLOOR_Z + stand_h * 0.5)))
bmesh.ops.create_cone(bm_ts, cap_ends=True, segments=18, radius1=4.5, radius2=4.5, depth=150.0,
                      matrix=Matrix.Translation((TARGET_X, 0.0, TARGET_HINGE_Z)) @ Euler((pi * 0.5, 0, 0)).to_matrix().to_4x4())
target_stand = build_obj("Target_Stand", bm_ts, col_stage, mat_target_dark)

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
bmesh.ops.create_cone(bm_tp, cap_ends=True, segments=48, radius1=54.0, radius2=54.0, depth=4.8,
                      matrix=Matrix.Translation((0.0, 0.0, dz_c)) @ Euler((0, pi * 0.5, 0)).to_matrix().to_4x4())
for sy in (-24.0, 24.0):
    bmesh.ops.create_cube(bm_tp, size=1.0, matrix=Matrix.Translation((0.0, sy, dz_c * 0.5)) @ Matrix.Diagonal((4.2, 8.5, abs(dz_c), 1.0)))
    bmesh.ops.create_cone(bm_tp, cap_ends=True, segments=16, radius1=7.5, radius2=7.5, depth=9.0,
                          matrix=Matrix.Translation((0.0, sy, 0.0)) @ Euler((pi * 0.5, 0, 0)).to_matrix().to_4x4())
attach_to_target(build_obj("Target_PlateBack", bm_tp, col_stage, mat_target_dark))

for r_ring, x_off, mat_r, r_name in [
    (50.0, -2.7, mat_target_white, "Target_Ring_W1"),
    (38.0, -3.1, mat_target_red,   "Target_Ring_R1"),
    (26.0, -3.5, mat_target_white, "Target_Ring_W2"),
    (13.0, -3.9, mat_target_red,   "Target_Ring_Bullseye"),
]:
    bm_r = bmesh.new()
    bmesh.ops.create_cone(bm_r, cap_ends=True, segments=48, radius1=r_ring, radius2=r_ring, depth=0.6,
                          matrix=Matrix.Translation((x_off, 0.0, dz_c)) @ Euler((0, pi * 0.5, 0)).to_matrix().to_4x4())
    attach_to_target(build_obj(r_name, bm_r, col_stage, mat_r))

splat_marks = []
for idx, (sy, sz) in enumerate([(1.5, dz_c + 1.0), (-4.0, dz_c - 2.5)]):
    bm_sm = bmesh.new()
    bmesh.ops.create_cone(bm_sm, cap_ends=True, segments=16, radius1=5.4, radius2=3.8, depth=1.0,
                          matrix=Matrix.Translation((-4.4, sy, sz)) @ Euler((0, pi * 0.5, 0)).to_matrix().to_4x4())
    o_sm = build_obj(f"Target_Splat_{idx}", bm_sm, col_stage, mat_clay_splat)
    attach_to_target(o_sm)
    splat_marks.append(o_sm)

dust_pellets = []
dust_dirs = [
    (-0.55,  0.65,  0.45), (-0.48, -0.70,  0.38), (-0.62,  0.22,  0.72), (-0.42, -0.35,  0.68),
    (-0.50,  0.80, -0.15), (-0.45, -0.78, -0.22), (-0.70,  0.10, -0.35), (-0.58, -0.18,  0.50),
    (-0.40,  0.52,  0.60), (-0.65, -0.48,  0.20),
]
for i in range(10):
    bm_d = bmesh.new()
    bmesh.ops.create_icosphere(bm_d, subdivisions=1, radius=2.3 + (i % 3) * 0.65)
    dust_pellets.append(build_obj(f"ClayDust_{i}", bm_d, col_anim, mat_clay, world_loc=(0, 0, -500)))

# Subtle Glowing Ball Motion-Blur Tracer Tail (visible ONLY during ballistic flight!)
bm_tr = bmesh.new()
bmesh.ops.create_cone(bm_tr, cap_ends=True, segments=16, radius1=0.6, radius2=3.6, depth=62.0,
                      matrix=Matrix.Translation((-31.0, 0.0, 0.0)) @ Euler((0.0, pi * 0.5, 0.0)).to_matrix().to_4x4())
ball_tracer = build_obj("Anim_BallTracer", bm_tr, col_anim, mat_tracer, world_loc=(0, 0, -500))
for p in ball_tracer.data.polygons:
    p.use_smooth = True

# Camera & Studio 5-Light Rim/Key Rig (Same aesthetic family as studio.py!)
cam_d = bpy.data.cameras.new("AnimCam")
cam_d.lens = 50.0
cam_d.clip_start = 1.0
cam_d.clip_end = 6000.0
cam = bpy.data.objects.new("AnimCam", cam_d)
col_stage.objects.link(cam)
sc.camera = cam

def aim_obj(ob, target):
    ob.rotation_euler = (Vector(target) - ob.location).to_track_quat("-Z", "Y").to_euler()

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
    aim_obj(lo, target)
    return lo

add_area("KeyWarm",   (-160, -220, 310), (40, 0, 95), (180, 220), 4.0, (1.00, 0.96, 0.91), True)
add_area("PearlRim",  ( 185,  140, 240), (40, 0, 95), (120, 260), 4.6, (0.82, 0.93, 1.00), False)
add_area("CyanEdge",  (-110,  190, 130), (10, 0, 85), ( 60, 260), 2.4, (0.36, 0.92, 0.88), False)
add_area("FrontFill", ( 130, -280, 100), (60, 0, 90), (220, 180), 2.1, (0.90, 0.95, 1.00), False)
add_area("RangeFill", ( 310, -290, 270), (355, 0, 148), (220, 220), 3.6, (1.00, 0.98, 0.95), False)

def set_vis(ob, visible: bool):
    ob.hide_render = not visible
    ob.hide_viewport = not visible

def world_to_root(pt):
    return Vector(pt) - ROOT_PIVOT


# ===========================================================================
# ACT 1 (Frames 1..120): HERO ASSEMBLED -> 3D EXPLODED DISASSEMBLY (3D 拆分!)
# ===========================================================================
def apply_explode_act(f: int):
    # u_exp rises smoothly 0 -> 1 over frames 22..78, holds cleanly 78..100, then transitions into Act 2 start!
    u_exp = smoother(f, 22, 78)
    set_vis(target_stand, False)
    for o in target_pivot.children:
        set_vis(o, False)
    for dp in dust_pellets:
        set_vis(dp, False)
    set_vis(ball_tracer, False)
    set_vis(floor_ob, False)  # Pure floating studio void during dramatic 3D explode!

    front_bsdf.inputs["Alpha"].default_value = 1.0
    slingshot_root.location = ROOT_PIVOT.copy()
    slingshot_root.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")
    update_deformed_trigger(0.0)
    update_deformed_catch(0.0)
    update_deformed_mag_lips(1.0 - u_exp)
    update_deformed_clip_petals(0.0)
    update_deformable_pouch(0.0)

    # Reset all rotations first
    for ob in ALL_ROOT_PARTS:
        set_vis(ob, True)
        ob.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")

    # Clean mechanical explosion offsets — tightened cleanly so ALL 14 parts + fasteners fit 100% inside 16:9 frame!
    grip_back.location      = REST_LOCAL[grip_back.name]      + Vector((0.0,  34.0 * u_exp,  0.0))
    grip_front.location     = REST_LOCAL[grip_front.name]     + Vector((0.0, -40.0 * u_exp,  0.0))
    mag_catch.location      = REST_LOCAL[mag_catch.name]      + Vector((-34.0 * u_exp, -14.0 * u_exp, 0.0))
    feed_trigger.location   = REST_LOCAL[feed_trigger.name]   + Vector(( 34.0 * u_exp, -12.0 * u_exp, 0.0))
    fork.location           = REST_LOCAL[fork.name]           + Vector((0.0,   0.0,  28.0 * u_exp))
    feed_collar.location    = REST_LOCAL[feed_collar.name]    + Vector((0.0,   0.0,  50.0 * u_exp))
    clamp_l.location        = REST_LOCAL[clamp_l.name]        + Vector((0.0, -34.0 * u_exp,  28.0 * u_exp))
    clamp_r.location        = REST_LOCAL[clamp_r.name]        + Vector((0.0,  34.0 * u_exp,  28.0 * u_exp))
    mag_body.location       = REST_LOCAL[mag_body.name]       + Vector((0.0,   0.0, -40.0 * u_exp))
    follower.location       = REST_LOCAL[follower.name]       + Vector((0.0,   0.0, -68.0 * u_exp))
    lock_pin.location       = REST_LOCAL[lock_pin.name]       + Vector((0.0,   0.0, -90.0 * u_exp))
    mag_base.location       = REST_LOCAL[mag_base.name]       + Vector((0.0, -22.0 * u_exp, -78.0 * u_exp))

    # Fasteners & bearings float cleanly out along their bolt axes
    for idx, bolt in enumerate(m3_bolts):
        bolt.location = REST_LOCAL[bolt.name] + Vector((0.0, -62.0 * u_exp, 0.0))
    for idx, nut in enumerate(m3_nuts):
        nut.location = REST_LOCAL[nut.name] + Vector((0.0, 52.0 * u_exp, 0.0))
    for idx, s in enumerate((-1, 1)):
        m4_joint_bolts[idx].location = REST_LOCAL[m4_joint_bolts[idx].name] + Vector((-40.0 * u_exp, 0.0, 28.0 * u_exp))
        m4_joint_nuts[idx].location  = REST_LOCAL[m4_joint_nuts[idx].name]  + Vector(( 40.0 * u_exp, 0.0, 28.0 * u_exp))
        cam_bearings[idx].location   = REST_LOCAL[cam_bearings[idx].name]   + Vector((0.0, s * 18.0 * u_exp, 28.0 * u_exp))
        m4_clamp_bolts[idx].location = REST_LOCAL[m4_clamp_bolts[idx].name] + Vector((0.0, s * 50.0 * u_exp, 28.0 * u_exp))
        m4_clamp_nuts[idx].location  = REST_LOCAL[m4_clamp_nuts[idx].name]  + Vector((0.0, s * 8.0 * u_exp,  28.0 * u_exp))
        m4_anchor_bolts[idx].location = REST_LOCAL[m4_anchor_bolts[idx].name] + Vector((0.0, s * 44.0 * u_exp, 28.0 * u_exp))
        m4_anchor_nuts[idx].location  = REST_LOCAL[m4_anchor_nuts[idx].name]  + Vector((-22.0 * u_exp, 0.0, 28.0 * u_exp))

    # Top pouch pad + bands stay cleanly visible when assembled (fade bands away as explode opens!)
    pouch_pos_w = Vector((0.0, 0.0, POUCH_Z + 44.0 * u_exp))
    pouch_ob.location = pouch_pos_w - ROOT_PIVOT
    mag_pouch_clip.location = pouch_pos_w - ROOT_PIVOT
    n52_magnet.location = (pouch_pos_w - ROOT_PIVOT) + Vector((16.0 * u_exp, 0.0, 0.0))
    show_bands_exp = (u_exp < 0.06)
    for strand in (draw_cord_l, draw_cord_r, power_band_l, power_band_r):
        set_vis(strand, show_bands_exp)
    if show_bands_exp:
        update_two_track_rigging(pouch_pos_w, 0.0, 0.0, sag=0.8, whip_x=0.0)
    set_vis(pouch_ob, True)

    # Spring & top 8mm practice ball floating above nozzle!
    set_vis(spring_ob, True)
    spring_ob.location = world_to_root((0.0, 0.0, 6.0 - 70.0 * u_exp))
    spring_ob.scale = Vector((1.0, 1.0, 4.2))
    for k, b_ob in enumerate(clay_balls):
        if k == 0:
            set_vis(b_ob, True)
            b_ob.location = Vector((0.0, 0.0, CATCH_BALL_Z + 32.0 * u_exp))
        else:
            set_vis(b_ob, u_exp > 0.08)
            b_ob.location = Vector((0.0, 0.0, (24.0 + k * 8.4) - 40.0 * u_exp))

    # Wide full-body hero camera pulling smoothly back so 100% of the exploded assembly has clean top/bottom headroom!
    t_orb = lin(f, 1, 120)
    ang = lerp(rad(-140.0), rad(-62.0), smoother(f, 1, 120))
    dist = lerp(450.0, 755.0, smoother(f, 18, 84))
    cam_z = lerp(142.0, 165.0, t_orb)
    tgt_z = lerp(74.0, 52.0, smoother(f, 18, 84))
    cam.location = Vector((dist * cos(ang), dist * sin(ang), cam_z))
    cam_d.lens = 45.0
    aim_obj(cam, (0.0, 0.0, tgt_z))


# ===========================================================================
# ACTS 2-4 (Frames 121..840 -> f_orig = f - 120 in 1..720):
#   STEP-BY-STEP 3D ASSEMBLY -> X-RAY POP-UP -> 2-SHOT TARGET SHOOTING!
# ===========================================================================
def apply_assembly_and_shoot(f_orig: int):
    f = f_orig
    root_tilt_y = 0.0
    front_alpha = 1.0

    show_target = (460 <= f <= 682)
    set_vis(floor_ob, show_target)
    set_vis(target_stand, show_target)
    for o in target_pivot.children:
        set_vis(o, show_target)
    set_vis(splat_marks[0], show_target and f >= 539)
    set_vis(splat_marks[1], show_target and f >= 634)

    # Reset rotations cleanly
    for ob in ALL_ROOT_PARTS:
        ob.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")

    set_vis(grip_back, True)
    grip_back.location = REST_LOCAL[grip_back.name].copy()

    for idx, nut in enumerate(m3_nuts):
        t = ease_out_cubic(f, 6 + idx * 3, 20 + idx * 3)
        set_vis(nut, f >= 5 + idx * 3)
        nut.location = REST_LOCAL[nut.name] + Vector((0.0, lerp(28.0, 0.0, t), 0.0))

    set_vis(mag_catch, f >= 20)
    t_mc = ease_out_cubic(f, 22, 42)
    mag_catch.location = REST_LOCAL[mag_catch.name] + Vector((0.0, lerp(-38.0, 0.0, t_mc), 0.0))

    set_vis(feed_trigger, f >= 26)
    t_ft_in = ease_out_cubic(f, 28, 48)
    u_trig = 0.0
    if 50 <= f <= 62:
        u_trig = sin(pi * lin(f, 50, 62))
    elif 434 <= f <= 456:
        if f < 441:
            u_trig = smooth(f, 434, 441)
        elif f <= 448:
            u_trig = 1.0
        else:
            u_trig = 1.0 - smooth(f, 448, 456)
    elif 566 <= f <= 586:
        if f < 572:
            u_trig = smooth(f, 566, 572)
        elif f <= 579:
            u_trig = 1.0
        else:
            u_trig = 1.0 - smooth(f, 579, 586)
    update_deformed_trigger(u_trig)
    feed_trigger.location = REST_LOCAL[feed_trigger.name] + Vector((0.0, lerp(-42.0, 0.0, t_ft_in), 0.0))

    set_vis(grip_front, f >= 60)
    t_gf = ease_out_cubic(f, 62, 84)
    grip_front.location = REST_LOCAL[grip_front.name] + Vector((0.0, lerp(-68.0, 0.0, t_gf), 0.0))

    for idx, bolt in enumerate(m3_bolts):
        f0 = 78 + idx * 2.5
        t = ease_out_cubic(f, f0, f0 + 18)
        set_vis(bolt, f >= f0 - 1)
        bolt.location = REST_LOCAL[bolt.name] + Vector((0.0, lerp(-34.0, 0.0, t), 0.0))
        bolt.rotation_euler = Euler((0.0, rad(1080.0 * t), 0.0), "XYZ")

    set_vis(fork, f >= 102)
    t_fk = ease_out_cubic(f, 104, 128)
    fork_dz = Vector((0.0, 0.0, lerp(68.0, 0.0, t_fk)))
    fork.location = REST_LOCAL[fork.name] + fork_dz
    for nut_r in m4_clamp_nuts:
        set_vis(nut_r, f >= 102)
        nut_r.location = REST_LOCAL[nut_r.name] + fork_dz

    for idx, s in enumerate((-1, 1)):
        f0 = 128 + idx * 5
        t = ease_out_cubic(f, f0, f0 + 18)
        set_vis(m4_joint_bolts[idx], f >= f0 - 1)
        set_vis(m4_joint_nuts[idx], f >= f0 - 1)
        m4_joint_bolts[idx].location = REST_LOCAL[m4_joint_bolts[idx].name] + Vector((lerp(-36.0, 0.0, t), 0.0, 0.0))
        m4_joint_bolts[idx].rotation_euler = Euler((rad(1080.0 * t), 0.0, 0.0), "XYZ")
        m4_joint_nuts[idx].location = REST_LOCAL[m4_joint_nuts[idx].name] + Vector((lerp(32.0, 0.0, t), 0.0, 0.0))

    set_vis(feed_collar, f >= 150)
    t_fc = ease_out_cubic(f, 151, 166)
    feed_collar.location = REST_LOCAL[feed_collar.name] + Vector((0.0, 0.0, lerp(44.0, 0.0, t_fc)))

    for idx, (cl, s) in enumerate(((clamp_l, -1), (clamp_r, +1))):
        f0 = 168 + idx * 8
        t_cl = ease_out_cubic(f, f0, f0 + 16)
        set_vis(cl, f >= f0 - 1)
        set_vis(cam_bearings[idx], f >= f0 - 1)
        cam_drop_off = Vector((0.0, 0.0, lerp(36.0, 0.0, t_cl)))
        cl.location = REST_LOCAL[cl.name] + cam_drop_off
        cam_bearings[idx].location = REST_LOCAL[cam_bearings[idx].name] + cam_drop_off

        fn0 = f0 + 2
        t_n = ease_out_cubic(f, fn0, fn0 + 14)
        set_vis(m4_anchor_nuts[idx], f >= fn0 - 1)
        m4_anchor_nuts[idx].location = REST_LOCAL[m4_anchor_nuts[idx].name] + Vector((lerp(-22.0, 0.0, t_n), 0.0, 0.0))

        fb0 = f0 + 17
        t_b = ease_out_cubic(f, fb0, fb0 + 16)
        set_vis(m4_clamp_bolts[idx], f >= fb0)
        m4_clamp_bolts[idx].location = REST_LOCAL[m4_clamp_bolts[idx].name] + Vector((0.0, s * lerp(22.0, 0.0, t_b), 0.0))
        m4_clamp_bolts[idx].rotation_euler = Euler((0.0, rad(1080.0 * t_b), 0.0), "XYZ")

        t_ab = ease_out_cubic(f, fb0 + 2, fb0 + 18)
        set_vis(m4_anchor_bolts[idx], f >= fb0 + 2)
        m4_anchor_bolts[idx].location = REST_LOCAL[m4_anchor_bolts[idx].name] + Vector((0.0, s * lerp(22.0, 0.0, t_ab), 0.0))
        m4_anchor_bolts[idx].rotation_euler = Euler((0.0, rad(1080.0 * t_ab), 0.0), "XYZ")

    show_bands = (f >= 224)
    for strand in (draw_cord_l, draw_cord_r, power_band_l, power_band_r, pouch_ob, mag_pouch_clip):
        set_vis(strand, show_bands)
    set_vis(n52_magnet, f >= 238)
    t_top_in = ease_out_cubic(f, 224, 238)
    t_n52 = ease_out_cubic(f, 238, 250)

    # Magazine assembly & insertion
    if f < 396:
        mag_z_off = -114.0
    elif f < 424:
        mag_z_off = lerp(-114.0, 0.0, ease_in_cubic(f, 396, 424))
    elif f < 689:
        mag_z_off = 0.0
    else:
        mag_z_off = lerp(0.0, -38.0, ease_out_cubic(f, 689, 708))

    set_vis(mag_body, f >= 271)
    t_mb = ease_out_cubic(f, 271, 285)
    mag_body.location = REST_LOCAL[mag_body.name] + Vector((0.0, lerp(-35.0, 0.0, t_mb), mag_z_off))

    if 344 <= f <= 390:
        t_lips = 0.65 * smooth(f, 344, 347) * (1.0 - smooth(f, 387, 390))
    else:
        u_cam = clamp01((mag_z_off - (-4.5)) / 4.3)
        t_lips = u_cam * u_cam * (3.0 - 2.0 * u_cam)
    update_deformed_mag_lips(t_lips)

    theta_test = 0.172 * sin(pi * lin(f, 44, 56)) if 44 <= f <= 56 else 0.0
    if -36.8 < mag_z_off < -0.04:
        if mag_z_off <= -31.0:
            ts = (mag_z_off - (-36.8)) / 5.8
            cam_u = ts * ts * (3.0 - 2.0 * ts)
        elif mag_z_off < -0.85:
            cam_u = 1.0
        else:
            ts = (mag_z_off - (-0.85)) / 0.81
            cam_u = 1.0 - ts * ts * (3.0 - 2.0 * ts)
    else:
        cam_u = 0.0
    theta_eject = 0.0
    if 680 <= f <= 708:
        theta_eject = 0.174 * smooth(f, 680, 686) * (1.0 - smooth(f, 702, 708))
    update_deformed_catch(max(theta_test, 0.174 * cam_u, theta_eject))

    set_vis(follower, f >= 285)
    set_vis(spring_ob, f >= 298)
    set_vis(lock_pin, f >= 304)
    set_vis(mag_base, f >= 314)

    PITCH = 8.08
    if f < 300:
        dz_fol = lerp(-36.0, 36.0, ease_out_cubic(f, 285, 300))
    elif f < 335:
        dz_fol = 36.0
    elif f < 345:
        dz_fol = lerp(36.0, 1.0, smooth(f, 335, 345))
    elif f < 390:
        dz_fol = 1.0
    elif f < 396:
        dz_fol = lerp(1.0, 77.60 - 28.15 - 5 * PITCH, ease_out_cubic(f, 390, 396))
    elif f < 424:
        dz_fol = 77.60 - 28.15 - 5 * PITCH
    elif f < 441:
        dz_fol = lerp(9.05, 86.00 - 28.15 - 5 * PITCH, ease_out_cubic(f, 424, 431))
    elif f < 447:
        dz_fol = lerp(17.45, 86.00 - 28.15 - 4 * PITCH, ease_out_cubic(f, 441, 447))
    elif f < 572:
        dz_fol = 25.53
    elif f < 578:
        dz_fol = lerp(25.53, 86.00 - 28.15 - 3 * PITCH, ease_out_cubic(f, 572, 578))
    elif f < 685:
        dz_fol = 33.61
    else:
        dz_fol = lerp(33.61, 77.60 - 28.15 - 3 * PITCH, ease_out_cubic(f, 685, 689))

    follower.location = REST_LOCAL[follower.name] + Vector((0.0, 0.0, dz_fol + mag_z_off))

    if f < 313:
        lp_extra_z = lerp(-26.0, 8.4, ease_out_cubic(f, 304, 313))
    elif f < 326:
        lp_extra_z = 8.4
    else:
        lp_extra_z = lerp(8.4, 0.0, ease_out_cubic(f, 326, 333))
    lock_pin.location = REST_LOCAL[lock_pin.name] + Vector((0.0, 0.0, lp_extra_z + mag_z_off))

    t_bp = ease_out_cubic(f, 314, 326)
    mag_base.location = REST_LOCAL[mag_base.name] + Vector((0.0, lerp(-28.0, 0.0, t_bp), mag_z_off))

    if f < 306:
        z_sp_bot = lerp(-36.0, 7.5, ease_out_cubic(f, 298, 306))
        z_sp_top = max(z_sp_bot + 10.0, 11.0 + dz_fol - 0.45)
    else:
        z_sp_bot = (-1.25 + lp_extra_z) + 0.40
        z_sp_top = max(z_sp_bot + 5.0, (11.0 + dz_fol) - 0.40)
    spring_ob.location = world_to_root((0.0, 0.0, z_sp_bot + mag_z_off))
    spring_ob.scale = Vector((1.0, 1.0, (z_sp_top - z_sp_bot) / 10.0))

    if 394 <= f <= 466:
        if f < 406:
            front_alpha = lerp(1.0, 0.16, smooth(f, 394, 406))
        elif f < 454:
            front_alpha = 0.16
        else:
            front_alpha = lerp(0.16, 1.0, smooth(f, 454, 466))
    front_bsdf.inputs["Alpha"].default_value = front_alpha

    # Shooting kinematics
    pouch_rest   = Vector((0.0, 0.0, POUCH_Z)) + Vector((0.0, 0.0, lerp(28.0, 0.0, t_top_in)))
    pouch_pinch  = Vector((-10.0, 0.0, POUCH_Z))
    pouch_draw_1 = Vector((-125.0, 0.0, POUCH_Z))
    pouch_draw_2 = Vector((-127.0, 0.0, POUCH_Z))

    pouch_pos_w = pouch_rest.copy()
    pouch_fold = 0.0
    band_sag = 0.8
    band_whip = 0.0

    if f >= 474:
        if f < 490:
            t = smoother(f, 474, 490)
            pouch_pos_w = lerp_v(pouch_rest, pouch_pinch, t)
            pouch_fold = t
            band_sag = lerp(0.8, 0.0, t)
        elif f < 524:
            t = smoother(f, 490, 524)
            pouch_pos_w = lerp_v(pouch_pinch, pouch_draw_1, t)
            pouch_fold = 1.0
            band_sag = 0.0
            root_tilt_y = rad(-1.8 * t)
        elif f < 530:
            trem = 0.25 * sin((f - 524) * 1.9)
            pouch_pos_w = pouch_draw_1 + Vector((0.0, 0.0, trem))
            pouch_fold = 1.0
            band_sag = 0.0
            root_tilt_y = rad(-1.8)
        elif f < 584:
            dt = (f - 530) / FPS
            if f <= 533:
                t = ease_in_cubic(f, 530, 533)
                pouch_pos_w = lerp_v(pouch_draw_1, pouch_rest, t)
                pouch_fold = 1.0
                band_whip = 6.0 * t * (1.0 - t)
            else:
                dt2 = (f - 533) / FPS
                osc_x = 6.5 * exp(-5.8 * dt2) * cos(2.0 * pi * 3.8 * dt2)
                osc_z = 2.4 * exp(-5.2 * dt2) * sin(2.0 * pi * 4.0 * dt2)
                pouch_pos_w = pouch_rest + Vector((osc_x, 0.0, max(-0.8, osc_z)))
                pouch_fold = 1.0 - smooth(f, 533, 546)
                band_whip = 7.0 * damped_osc(dt2, 5.0, 6.5)
                band_sag = lerp(0.0, 0.8, clamp01(dt2 * 2.0))
            root_tilt_y = rad(-1.8 * exp(-10.0 * dt) + 2.8 * damped_osc(dt, 4.2, 7.5))
        elif f < 598:
            t = smoother(f, 584, 598)
            pouch_pos_w = lerp_v(pouch_rest, pouch_pinch, t)
            pouch_fold = t
            band_sag = lerp(0.8, 0.0, t)
        elif f < 622:
            t = smoother(f, 598, 622)
            pouch_pos_w = lerp_v(pouch_pinch, pouch_draw_2, t)
            pouch_fold = 1.0
            band_sag = 0.0
            root_tilt_y = rad(-2.0 * t)
        elif f < 626:
            pouch_pos_w = pouch_draw_2 + Vector((0.0, 0.0, 0.25 * sin((f - 622) * 2.1)))
            pouch_fold = 1.0
            band_sag = 0.0
            root_tilt_y = rad(-2.0)
        else:
            dt = (f - 626) / FPS
            if f <= 629:
                t = ease_in_cubic(f, 626, 629)
                pouch_pos_w = lerp_v(pouch_draw_2, pouch_rest, t)
                pouch_fold = 1.0
                band_whip = 6.0 * t * (1.0 - t)
            else:
                dt2 = (f - 629) / FPS
                osc_x = 6.5 * exp(-5.6 * dt2) * cos(2.0 * pi * 3.6 * dt2)
                osc_z = 2.4 * exp(-5.0 * dt2) * sin(2.0 * pi * 3.9 * dt2)
                pouch_pos_w = pouch_rest + Vector((osc_x, 0.0, max(-0.8, osc_z)))
                pouch_fold = 1.0 - smooth(f, 629, 642)
                band_whip = 7.0 * damped_osc(dt2, 4.8, 6.2)
                band_sag = lerp(0.0, 0.8, clamp01(dt2 * 2.0))
            root_tilt_y = rad(-2.0 * exp(-10.0 * dt) + 3.0 * damped_osc(dt, 4.2, 7.2))

    slingshot_root.location = ROOT_PIVOT.copy()
    slingshot_root.rotation_euler = Euler((0.0, root_tilt_y, 0.0), "XYZ")
    root_rot_m = Euler((0.0, root_tilt_y, 0.0), "XYZ").to_matrix()

    draw_payout = max(0.0, -pouch_pos_w.x)
    roller_rad_abs = rad(270.5 * clamp01(draw_payout / 125.0))
    roller_rot_y = -roller_rad_abs - rad(band_whip * 0.8)
    clamp_l.rotation_euler = Euler((0.0, roller_rot_y, 0.0), "XYZ")
    clamp_r.rotation_euler = Euler((0.0, roller_rot_y, 0.0), "XYZ")

    pouch_eul = Euler((0.0, -rad(90.0 * pouch_fold), 0.0), "XYZ")
    pouch_rot_m = pouch_eul.to_matrix()
    update_deformable_pouch(pouch_fold)
    pouch_ob.location = pouch_pos_w - ROOT_PIVOT
    pouch_ob.rotation_euler = pouch_eul
    mag_pouch_clip.location = pouch_pos_w - ROOT_PIVOT
    mag_pouch_clip.rotation_euler = pouch_eul
    n52_magnet.location = (pouch_pos_w - ROOT_PIVOT) + pouch_rot_m @ Vector((lerp(18.0, 0.0, t_n52), 0.0, 0.0))
    n52_magnet.rotation_euler = pouch_eul

    if show_bands:
        update_two_track_rigging(pouch_pos_w, pouch_fold, roller_rad_abs, sag=band_sag, whip_x=band_whip)

    pouch_ball_w = pouch_pos_w + pouch_rot_m @ Vector((0.0, 0.0, -7.10))
    clip_petal_open = 0.0

    for k, b_ob in enumerate(clay_balls):
        drop_order = 5 - k
        f_drop0 = 346 + drop_order * 7
        f_drop1 = f_drop0 + 7
        stack_z = 28.15 + dz_fol + drop_order * PITCH + mag_z_off

        if f < f_drop0:
            set_vis(b_ob, False)
            continue
        set_vis(b_ob, True)

        if f < f_drop1:
            t = ease_in_cubic(f, f_drop0, f_drop1)
            z_cur = lerp(104.0 + mag_z_off, stack_z, t)
            b_ob.location = ROOT_PIVOT + root_rot_m @ (Vector((0.0, 0.0, z_cur)) - ROOT_PIVOT)
        elif k == 0 and f >= 441:
            if f < 447:
                z_cur = lerp(86.00, CATCH_BALL_Z, ease_out_cubic(f, 441, 447))
                clip_petal_open = max(clip_petal_open, clip_flex_for_ball_z(z_cur))
                b_ob.location = ROOT_PIVOT + root_rot_m @ (Vector((0.0, 0.0, z_cur)) - ROOT_PIVOT)
            elif f < 530:
                b_ob.location = ROOT_PIVOT + root_rot_m @ (pouch_ball_w - ROOT_PIVOT)
            elif f <= 533:
                t = ease_in_cubic(f, 530, 533)
                bx = pouch_pos_w.x + 7.10 + 16.0 * (t ** 3)
                b_ob.location = ROOT_PIVOT + root_rot_m @ (Vector((bx, 0.0, FIRE_LINE_Z)) - ROOT_PIVOT)
            elif f <= 539:
                t = lin(f, 533, 539)
                bx = lerp(23.10, TARGET_X - 4.5, t)
                bz = lerp(FIRE_LINE_Z, TARGET_Z + 1.0, t) + 2.4 * sin(pi * t)
                b_ob.location = Vector((bx, 1.5 * t, bz))
            else:
                set_vis(b_ob, False)
        elif k == 1 and f >= 572:
            if f < 578:
                z_cur = lerp(86.00, CATCH_BALL_Z, ease_out_cubic(f, 572, 578))
                clip_petal_open = max(clip_petal_open, clip_flex_for_ball_z(z_cur))
                b_ob.location = ROOT_PIVOT + root_rot_m @ (Vector((0.0, 0.0, z_cur)) - ROOT_PIVOT)
            elif f < 626:
                b_ob.location = ROOT_PIVOT + root_rot_m @ (pouch_ball_w - ROOT_PIVOT)
            elif f <= 629:
                t = ease_in_cubic(f, 626, 629)
                bx = pouch_pos_w.x + 7.10 + 16.0 * (t ** 3)
                b_ob.location = ROOT_PIVOT + root_rot_m @ (Vector((bx, 0.0, FIRE_LINE_Z)) - ROOT_PIVOT)
            elif f <= 634:
                t = lin(f, 629, 634)
                bx = lerp(23.10, TARGET_X - 4.5, t)
                bz = lerp(FIRE_LINE_Z, TARGET_Z - 2.5, t) + 2.2 * sin(pi * t)
                b_ob.location = Vector((bx, -4.0 * t, bz))
            else:
                set_vis(b_ob, False)
        else:
            b_ob.location = ROOT_PIVOT + root_rot_m @ (Vector((0.0, 0.0, stack_z)) - ROOT_PIVOT)
    update_deformed_clip_petals(clip_petal_open)

    swing_ang = 0.0
    if f >= 539:
        swing_ang += rad(-34.0 * damped_osc((f - 539) / FPS, 1.35, 2.4))
    if f >= 634:
        swing_ang += rad(-36.0 * damped_osc((f - 634) / FPS, 1.35, 2.4))
    target_pivot.rotation_euler = Euler((0.0, swing_ang, 0.0), "XYZ")

    dust_t = None
    dust_origin = Vector((TARGET_X - 5.0, 1.5, TARGET_Z + 1.0))
    if 539 <= f <= 562:
        dust_t = (f - 539) / FPS
    elif 634 <= f <= 658:
        dust_t = (f - 634) / FPS
        dust_origin = Vector((TARGET_X - 5.0, -4.0, TARGET_Z - 2.5))

    for i, dp in enumerate(dust_pellets):
        if dust_t is None:
            set_vis(dp, False)
        else:
            set_vis(dp, True)
            v_dir = Vector(dust_dirs[i]) * (165.0 + (i % 4) * 35.0)
            dp.location = dust_origin + v_dir * dust_t + Vector((0.0, 0.0, -320.0 * dust_t * dust_t))
            sc_f = max(0.01, 1.0 - dust_t / 0.75)
            dp.scale = Vector((sc_f, sc_f, sc_f))

    # Glowing ballistic tracer tail during active flight!
    set_vis(ball_tracer, False)
    if 533 < f <= 539:
        set_vis(ball_tracer, True)
        ball_tracer.location = clay_balls[0].location.copy()
        ball_tracer.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")
    elif 629 < f <= 634:
        set_vis(ball_tracer, True)
        ball_tracer.location = clay_balls[1].location.copy()
        ball_tracer.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")

    # Tighter, sharper framing tuned to the compact 91.98mm fork & flush Ø17.6mm rollers!
    cam_keys = [
        (  1, (-195, -260, 122), ( -6,   0,  52), 52.0),
        ( 95, (-205, -280, 150), ( -8,   0,  68), 50.0),
        (150, ( 155, -295, 204), ( -8,   0, 120), 54.0),
        (255, ( 160, -295, 198), ( -6,   0, 124), 56.0),
        (280, (-165, -245, -22), (-10,   0, -64), 52.0),
        (388, (-152, -232, -16), (-10,   0, -58), 52.0),
        (415, ( 142, -395, 122), (-12,   0,  76), 46.0),
        (458, ( 148, -385, 134), ( -8,   0,  94), 48.0),
        (474, (-182, -595, 206), ( 88,   0, 118), 42.0),
        (530, (-192, -590, 204), ( 84,   0, 118), 42.0),
        (552, (-115, -560, 204), (124,   0, 122), 44.0),
        (574, ( 124, -550, 198), ( 78,   0, 116), 43.0),
        (624, (-192, -590, 204), ( 84,   0, 118), 42.0),
        (648, (-115, -558, 204), (126,   0, 122), 44.0),
        (686, (-230, -380, 136), ( -8,   0,  62), 48.0),
        (720, (-195, -365, 152), ( -4,   0,  70), 50.0),
    ]
    c_pos, c_tgt, c_lens = cam_keys[-1][1], cam_keys[-1][2], cam_keys[-1][3]
    for i in range(len(cam_keys) - 1):
        f0, p0, g0, l0 = cam_keys[i]
        f1, p1, g1, l1 = cam_keys[i + 1]
        if f0 <= f <= f1:
            t = smoother(f, f0, f1)
            c_pos = lerp_v(p0, p1, t)
            c_tgt = lerp_v(g0, g1, t)
            c_lens = lerp(l0, l1, t)
            break
    cam.location = Vector(c_pos)
    cam_d.lens = c_lens
    aim_obj(cam, c_tgt)


def apply_master(f: int):
    if f <= SHIFT:
        apply_explode_act(f)
    else:
        apply_assembly_and_shoot(f - SHIFT)


if MODE == "preview":
    # 8 milestone frames covering ALL beats: Assembled Hero -> Full 3D Explode -> Grip Assembly -> Flush Rollers -> Mag Load -> X-Ray Pop -> Ball In Flight -> Bullseye Impact!
    preview_frames = [10, 82, 362, 566, 646, 656, 661, 822]
    print(f"\n=== RENDERING {len(preview_frames)} DARK-STUDIO 1080P PREVIEW FRAMES ===", flush=True)
    for pf in preview_frames:
        sc.frame_set(pf)
        apply_master(pf)
        bpy.context.view_layer.update()
        out_p = PREV_DIR / f"prev_{pf:04d}.png"
        sc.render.filepath = str(out_p)
        bpy.ops.render.render(write_still=True)
        print(f"  [PREVIEW] f={pf:04d} -> {out_p.name}", flush=True)
    print("PREVIEW COMPLETE!", flush=True)
elif MODE == "render":
    print(f"\n=== RENDERING ALL {TOTAL_FRAMES} FRAMES (1920x1080 @ 30fps DARK STUDIO EEVEE) ===", flush=True)
    for f in range(1, TOTAL_FRAMES + 1):
        out_p = FRAMES_DIR / f"f_{f:04d}.png"
        sc.frame_set(f)
        apply_master(f)
        bpy.context.view_layer.update()
        sc.render.filepath = str(out_p)
        bpy.ops.render.render(write_still=True)
        if f % 60 == 0 or f == 1 or f == TOTAL_FRAMES:
            print(f"  [FRAME] {f:04d}/{TOTAL_FRAMES} ({100.0 * f / TOTAL_FRAMES:5.1f}%)", flush=True)
    print("ALL 840 FRAMES RENDERED!", flush=True)
