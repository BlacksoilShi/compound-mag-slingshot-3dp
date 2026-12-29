"""Complete 3D Assembly & Simulated Firing Promo Animation for Scheme 2C:
  8mm Magazine-Fed Slingshot with Stationary Fork Ball-Catch + Ø56.0mm Single-Turn Compound Cams.

Loads the verified Scheme-2C CAD file `弹弓与弹夹-8mm供弹改装工程.blend`, builds:
  - True compliant mesh deformations on 09_FeedTrigger bow-springs, 04_MagCatch leaf spring,
    05_MagBody auto-opening top feed lips, and 10_ForkBallCatch open-top C-petals (0 intersections!)
  - Verified manifold M3/M4 steel bolts, center-bored hex nuts, and MR84ZZ (4x8x3mm) ball bearings
  - Stationary Fork-Mounted Open-Top C-Petal Universal Ball Catch (0.00g moving plastic!)
  - Authentic Two-Track Compound Rigging:
      * Track 1 (|Y|=44.82mm): Braided Dyneema main draw cord -> 0.45g soft microfiber pouch on Z=165.6mm
      * Track 2 (|Y|=48.85mm): High-energy short latex power band -> coplanar lower Z=84.0mm M4 anchor
  - Single-turn 193.4-deg Ø56mm cam rotation into the 67.2% let-off valley + 30.27 m/s rapid-fire target hits
  - Full 720-frame (24.0 s @ 30 fps) choreography verified with 0 BVH mesh overlaps across all 720 frames!

Modes:
  --preview     Render 10 milestone keyframes to `.qa/print_functional/anim_preview/`
  --render-all  Render all 720 PNG frames to `.qa/print_functional/anim_frames/`
"""
from __future__ import annotations

import math
import sys
from math import cos, exp, pi, radians as rad, sin
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "3D打印版-供弹可发射改装版"
QA_DIR = ROOT / ".qa" / "print_functional"
PREV_DIR = QA_DIR / "anim_preview"
FRAMES_DIR = QA_DIR / "anim_frames"
for d in (PREV_DIR, FRAMES_DIR):
    d.mkdir(parents=True, exist_ok=True)

argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
MODE = "render" if "--render-all" in argv else ("audit" if "--audit-only" in argv else "preview")

FPS = 30
TOTAL_FRAMES = 720

# Exact Scheme 2C Mechanical Constants matching build_functional.py (in mm)
Y_HALF = 48.6 * 0.244   # 11.8584 mm
X_FORK = 48.6 * 0.328   # 15.9408 mm
ROLLER_X = -2.00
ROLLER_Y = 47.00
ROLLER_Z = 136.00
ROLLER_R_WRAP = 28.82   # > 28.00 mm Ø56mm cam flange + 0.48 mm cord radius -> 0 flange/chord hits!
POWER_R_WRAP  = 23.75   # > 22.60 mm max Track 2 floor across 360° -> 0 chord hits!
ANCHOR_X = -4.00
ANCHOR_Z = 84.00
ANCHOR_R_WRAP = 3.05
CATCH_BALL_Z = 126.50
FIRE_LINE_Z  = 165.60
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
TARGET_Z = 158.0
TARGET_HINGE_Z = 224.0
ROOT_PIVOT = Vector((0.0, 0.0, 65.0))


# ---------------------------------------------------------------------------
# Easing & Physics Helpers
# ---------------------------------------------------------------------------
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
# Scene Cleanup & High-Contrast Studio EEVEE Setup
# ---------------------------------------------------------------------------
sc = bpy.context.scene
for lc in sc.view_layers[0].layer_collection.children:
    lc.exclude = lc.name not in ("01_Assembled_组装预览", "00_Demo_参考五金与泥丸")
bpy.context.view_layer.update()

sc.render.engine = "BLENDER_EEVEE"
sc.eevee.taa_render_samples = 16
if hasattr(sc.eevee, "use_raytracing"):
    sc.eevee.use_raytracing = False
if hasattr(sc.eevee, "use_shadows"):
    sc.eevee.use_shadows = True
sc.render.resolution_x = 1280
sc.render.resolution_y = 720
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
sc.view_settings.exposure = 0.28

world = bpy.data.worlds.new("AnimStudioWorld")
sc.world = world
wnt = world.node_tree
wnt.nodes.clear()
w_tc = wnt.nodes.new("ShaderNodeTexCoord")
w_sep = wnt.nodes.new("ShaderNodeSeparateXYZ")
w_ramp = wnt.nodes.new("ShaderNodeValToRGB")
cr = w_ramp.color_ramp
cr.elements[0].position = 0.00; cr.elements[0].color = (0.12, 0.15, 0.20, 1.0)
e1 = cr.elements.new(0.28); e1.color = (0.24, 0.30, 0.38, 1.0)
e2 = cr.elements.new(0.55); e2.color = (0.74, 0.79, 0.86, 1.0)
cr.elements[1].position = 0.88; cr.elements[1].color = (0.90, 0.93, 0.96, 1.0)
w_map = wnt.nodes.new("ShaderNodeMapRange")
w_map.inputs["From Min"].default_value = -0.35
w_map.inputs["From Max"].default_value = 0.85
w_bg = wnt.nodes.new("ShaderNodeBackground")
w_bg.inputs["Strength"].default_value = 0.95
w_out = wnt.nodes.new("ShaderNodeOutputWorld")
wnt.links.new(w_tc.outputs["Generated"], w_sep.inputs["Vector"])
wnt.links.new(w_sep.outputs["Z"], w_map.inputs["Value"])
wnt.links.new(w_map.outputs["Result"], w_ramp.inputs["Fac"])
wnt.links.new(w_ramp.outputs["Color"], w_bg.inputs["Color"])
wnt.links.new(w_bg.outputs["Background"], w_out.inputs["Surface"])

col_anim = bpy.data.collections.new("05_Animation_Props")
sc.collection.children.link(col_anim)
col_stage = bpy.data.collections.new("06_Studio_Stage")
sc.collection.children.link(col_stage)


def make_pbr_mat(name, col, metallic=0.0, roughness=0.4, coat=0.05):
    m = bpy.data.materials.new(name)
    bs = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bs.inputs["Base Color"].default_value = col
    bs.inputs["Metallic"].default_value = metallic
    bs.inputs["Roughness"].default_value = roughness
    if "Coat Weight" in bs.inputs:
        bs.inputs["Coat Weight"].default_value = coat
    return m


def tune_existing_mat(name, col, metallic, roughness, coat=0.10):
    m = bpy.data.materials.get(name)
    if not m:
        return
    bs = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bs.inputs["Base Color"].default_value = col
    bs.inputs["Metallic"].default_value = metallic
    bs.inputs["Roughness"].default_value = roughness
    if "Coat Weight" in bs.inputs:
        bs.inputs["Coat Weight"].default_value = coat


tune_existing_mat("M_PETG_TacticalSilver", (0.62, 0.68, 0.75, 1.0), 0.62, 0.26, 0.18)
tune_existing_mat("M_PETG_SteelGrey",      (0.38, 0.44, 0.52, 1.0), 0.58, 0.30, 0.14)
tune_existing_mat("M_PETG_CoolGrey",       (0.74, 0.80, 0.86, 1.0), 0.68, 0.24, 0.18)
tune_existing_mat("M_PETG_CompoundCam",    (0.84, 0.88, 0.93, 1.0), 0.86, 0.18, 0.18)
tune_existing_mat("M_PETG_SignalOrange",   (0.92, 0.26, 0.04, 1.0), 0.04, 0.30, 0.12)
tune_existing_mat("M_PETG_Charcoal",       (0.08, 0.10, 0.13, 1.0), 0.12, 0.38, 0.08)
tune_existing_mat("M_TPU_Mint",            (0.03, 0.70, 0.49, 1.0), 0.04, 0.32, 0.10)

mat_steel = make_pbr_mat("M_Anim_Steel", (0.22, 0.26, 0.32, 1.0), 0.94, 0.20, 0.14)
mat_bearing = make_pbr_mat("M_Anim_Bearing", (0.72, 0.77, 0.83, 1.0), 0.96, 0.14, 0.16)
mat_cord = make_pbr_mat("M_Anim_DyneemaCord", (0.10, 0.14, 0.20, 1.0), 0.18, 0.42, 0.08)
mat_band = make_pbr_mat("M_Anim_LatexBand", (0.02, 0.72, 0.44, 1.0), 0.02, 0.28, 0.14)
mat_pouch = make_pbr_mat("M_Anim_LeatherPouch", (0.08, 0.07, 0.07, 1.0), 0.02, 0.55, 0.04)
mat_clay = make_pbr_mat("M_Anim_ClayBall", (0.92, 0.28, 0.04, 1.0), 0.02, 0.32, 0.10)
mat_clay_splat = make_pbr_mat("M_Anim_ClaySplat", (0.76, 0.22, 0.04, 1.0), 0.00, 0.72, 0.00)
mat_stage = make_pbr_mat("M_Anim_StudioFloor", (0.76, 0.80, 0.86, 1.0), 0.00, 0.58, 0.02)
mat_target_white = make_pbr_mat("M_Target_White", (0.94, 0.95, 0.96, 1.0), 0.00, 0.45, 0.02)
mat_target_red = make_pbr_mat("M_Target_Red", (0.82, 0.08, 0.07, 1.0), 0.00, 0.38, 0.06)
mat_target_dark = make_pbr_mat("M_Target_Dark", (0.11, 0.13, 0.17, 1.0), 0.48, 0.34, 0.08)

asm = {o.name: o for o in bpy.data.collections["01_Assembled_组装预览"].objects}
grip_front = asm["01A_握把前壳_Grip_Front"]
grip_back = asm["01B_握把后壳_Grip_Back"]
fork = asm["02_供弹弓头_Fork"]
clamp_l = asm["03_复合偏心滚轮_L_CompoundRoller_L"]
clamp_r = asm["03_复合偏心滚轮_R_CompoundRoller_R"]
mag_catch = asm["04_弹夹释放卡扣_MagCatch"]
mag_body = asm["05_空心供弹弹夹_MagBody"]
mag_base = asm["06A_弹夹底盖_MagBase"]
lock_pin = asm["06B_尾钮锁销_BaseLockPin"]
follower = asm["07_托弹板_Follower"]
feed_collar = asm["08_出弹口限位圈_FeedCollar"]
feed_trigger = asm["09_食指供弹扳机_FeedTrigger"]
mag_pouch_clip = asm["10_顶部磁吸捏环座_MagPouchClip"]
if "11_8mm打印练习弹丸_PracticeBall" in asm:
    bpy.data.objects.remove(asm.pop("11_8mm打印练习弹丸_PracticeBall"), do_unlink=True)

BASE_VERTS = {
    ob.name: [v.co.copy() for v in ob.data.vertices]
    for ob in (mag_catch, feed_trigger, mag_body, feed_collar)
}
_mag_nb_min_z = [v.co.z for v in mag_body.data.vertices]
for _e in mag_body.data.edges:
    _v0, _v1 = _e.vertices[0], _e.vertices[1]
    _z0, _z1 = mag_body.data.vertices[_v0].co.z, mag_body.data.vertices[_v1].co.z
    if _z1 < _mag_nb_min_z[_v0]:
        _mag_nb_min_z[_v0] = _z1
    if _z0 < _mag_nb_min_z[_v1]:
        _mag_nb_min_z[_v1] = _z0
MAG_FLEX_VIDS = {
    i for i, v in enumerate(mag_body.data.vertices)
    if v.co.z > 67.20 and _mag_nb_min_z[i] >= 60.0 and 3.40 <= abs(v.co.x) <= 6.85 and abs(v.co.y) <= 4.45
}

mat_front_xray = grip_front.data.materials[0].copy()
mat_front_xray.name = "M_GripFront_XRay"
grip_front.data.materials[0] = mat_front_xray
front_bsdf = next(n for n in mat_front_xray.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def set_origin_world(ob, world_pivot):
    p = Vector(world_pivot)
    ob.data.transform(Matrix.Translation(-p))
    ob.data.update()
    ob.location = p


set_origin_world(clamp_l, (ROLLER_X, -ROLLER_Y, ROLLER_Z))
set_origin_world(clamp_r, (ROLLER_X,  ROLLER_Y, ROLLER_Z))
set_origin_world(mag_pouch_clip, (0.0, 0.0, CATCH_BALL_Z))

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
    m4_clamp_nuts.append(adopt_demo_hw(f"Demo_M4RollerAxle_{s}_Nut", (ROLLER_X, s * 39.30, ROLLER_Z)))
    m4_anchor_bolts.append(adopt_demo_hw(f"Demo_M4PowerAnchor_{s}_Bolt", (ANCHOR_X, s * ROLLER_Y, ANCHOR_Z)))
    m4_anchor_nuts.append(adopt_demo_hw(f"Demo_M4PowerAnchor_{s}_Nut", (ANCHOR_X, s * 39.30, ANCHOR_Z)))
    cam_bearings.append(adopt_demo_hw(f"Demo_684ZZ_Bearing_{s}", (ROLLER_X, s * 44.65, ROLLER_Z), mat_override=mat_bearing))

n52_magnet = adopt_demo_hw("Demo_N52_Magnet_8x4", (0.0, 0.0, CATCH_BALL_Z), mat_override=mat_bearing)
CLIP_BASE_LOCAL = [v.co.copy() for v in mag_pouch_clip.data.vertices]
_last_clip_open = -1.0


def update_deformed_clip_petals(u_open: float):
    """Flex compliant open-top C-petal jaws outward ±0.62 mm (leaving rear backbone x<=-4.30 & fork feet z<=-9.85 rigid!)."""
    global _last_clip_open
    if abs(u_open - _last_clip_open) < 1e-4:
        return
    _last_clip_open = u_open
    verts = mag_pouch_clip.data.vertices
    for i, bco in enumerate(CLIP_BASE_LOCAL):
        if u_open > 0.0 and bco.x > -4.15 and bco.z > -5.20 and 2.20 < abs(bco.y) < 8.80:
            uf = clamp01((bco.z + 5.20) / 2.20)
            sy = 1.0 if bco.y >= 0 else -1.0
            verts[i].co = Vector((bco.x, bco.y + sy * 0.62 * u_open * uf, bco.z))
        else:
            verts[i].co = bco.copy()
    mag_pouch_clip.data.update()


def clip_flex_for_ball_z(z_mm: float) -> float:
    if 119.2 < z_mm < 126.47:
        if z_mm < 120.8:
            return smooth(z_mm, 119.2, 120.8)
        if z_mm <= 126.22:
            return 1.0
        return 1.0 - smooth(z_mm, 126.22, 126.47)
    if 126.53 < z_mm < 133.8:
        if z_mm < 126.78:
            return smooth(z_mm, 126.53, 126.78)
        if z_mm <= 132.2:
            return 1.0
        return 1.0 - smooth(z_mm, 132.2, 133.8)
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


# ---------------------------------------------------------------------------
# Compliant Mesh Deformers (Exact CAD-Verified Zero-Overlap Equations!)
# ---------------------------------------------------------------------------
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


# 2. Animated 304 Compression Spring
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

# 3. 6 x 8mm Safe Toy Practice / Clay Balls (R = 3.94 mm)
clay_balls = []
for i in range(6):
    bm_b = bmesh.new()
    bmesh.ops.create_uvsphere(bm_b, u_segments=24, v_segments=14, radius=3.94)
    clay_balls.append(build_obj(f"Anim_ClayBall_{i}", bm_b, col_anim, mat_clay, world_loc=(0, 0, -500)))

# 4. Ultralight 0.45 g Bare Microfiber Pouch on Ø56mm Cam Sightline (Z = 165.60 mm, 0.00g moving plastic!)
P_NY = 28
P_RING2 = [(-4.20, -0.45), (4.20, -0.45), (4.20, 0.45), (-4.20, 0.45)]
bm_p = bmesh.new()
p_rings = [[bm_p.verts.new((x, -18.0 + 36.0 * iy / P_NY, z)) for x, z in P_RING2] for iy in range(P_NY + 1)]
for iy in range(P_NY):
    r0, r1 = p_rings[iy], p_rings[iy + 1]
    for k in range(4):
        nk = (k + 1) % 4
        bm_p.faces.new([r0[k], r1[k], r1[nk], r0[nk]])
bm_p.faces.new(list(reversed(p_rings[0]))); bm_p.faces.new(p_rings[-1])
pouch_ob = build_obj("Anim_LeatherPouch", bm_p, col_anim, mat_pouch, world_loc=(-2.0, 0.0, FIRE_LINE_Z), to_root=True)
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
        y_cur = fy * 18.2 * (1.0 - 0.22 * fold * (wing ** 1.35))
        z_curl = lerp(0.8 * (wing ** 1.5), -6.2 * (wing ** 1.45), fold)
        w_sc = 1.0 - 0.42 * (wing ** 2)
        base_i = iy * 4
        for k, (rx, rz) in enumerate(P_RING2):
            verts[base_i + k].co = Vector((rx * w_sc, y_cur, z_curl + rz))
    pouch_ob.data.update()
    # Return wing tip & tangent in pouch local coords
    y_tip = 18.2 * (1.0 - 0.22 * fold)
    z_tip = lerp(0.8, -6.2, fold)
    return y_tip, z_tip


# 5. Authentic Two-Track Rigging: Braided Dyneema Main Draw Cord (Track 1) + High-Energy Power Band (Track 2)!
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
    y_wing = 18.2 * (1.0 - 0.22 * pouch_fold) + 1.35  # +1.35 mm outside pouch wing edge -> 0 strap/cord touch!
    z_wing = lerp(0.8, -6.2, pouch_fold)

    for side, cord_ob, band_ob in ((-1, draw_cord_l, power_band_l), (+1, draw_cord_r, power_band_r)):
        # 1) TRACK 1 (|Y| = 44.82 mm): Braided Dyneema Main Draw Cord -> 0.45g Soft Pouch!
        y_t1 = side * 44.82
        p_end = pouch_pos_w + pouch_rot @ Vector((0.0, side * y_wing, z_wing))
        dx_p = p_end.x - ROLLER_X
        dz_p = p_end.z - ROLLER_Z
        dist_xz = max(ROLLER_R_WRAP + 0.5, math.hypot(dx_p, dz_p))
        ang_to_p = math.atan2(dz_p, dx_p)
        phi_tan = math.acos(max(-0.99, min(0.99, ROLLER_R_WRAP / dist_xz)))
        draw_frac = smooth(-p_end.x, 6.0, 42.0)
        theta_draw = max(rad(86.0), min(rad(174.0), ang_to_p - phi_tan))
        theta_exit = lerp(rad(88.0), theta_draw, draw_frac)

        n_rol = 28
        a_start = rad(-40.0)
        pts1 = [
            Vector((ROLLER_X + ROLLER_R_WRAP * cos(lerp(a_start, theta_exit, i / n_rol)),
                    y_t1,
                    ROLLER_Z + ROLLER_R_WRAP * sin(lerp(a_start, theta_exit, i / n_rol))))
            for i in range(n_rol + 1)
        ]
        p_exit = pts1[-1]
        t_exit = Vector((-sin(theta_exit), 0.0, cos(theta_exit)))
        c1 = p_exit + t_exit * 14.0
        c2 = c1.lerp(p_end, 0.55) + Vector((whip_x * 0.5, 0.0, -sag * 0.35))
        min_r = ROLLER_R_WRAP + 0.25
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
            pts1.append((u ** 3) * p_exit + 3.0 * (u ** 2) * t * c1 + 3.0 * u * (t ** 2) * c2 + (t ** 3) * p_end)
        _write_tube_verts(cord_ob, pts1, r_tube=0.46, taper_end=True)

        # 2) TRACK 2 (|Y| = 48.85 mm): High-Energy Latex Power Band -> Coplanar Z=84mm Lower M4 Anchor!
        y_t2 = side * 48.85
        n_anc = 10
        anc_start = rad(-150.0)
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
        wrap_end = ANG_FRONT_TAN + rad(lerp(115.0, 225.0, clamp01(roller_rad_abs / 3.38)))
        for i in range(n_wrap + 1):
            a = lerp(ANG_FRONT_TAN, wrap_end, i / n_wrap)
            pts2.append(Vector((ROLLER_X + POWER_R_WRAP * cos(a), y_t2, ROLLER_Z + POWER_R_WRAP * sin(a))))
        stretch = 1.0 + 0.85 * clamp01(roller_rad_abs / 3.38)
        _write_tube_verts(band_ob, pts2, r_tube=0.68 / (stretch ** 0.24), taper_end=False)


# 6. Seamless Studio Cyclorama + Hinged Bullseye Target Stand
bm_fl = bmesh.new()
bmesh.ops.create_grid(bm_fl, x_segments=32, y_segments=24, size=3200.0)
for v in bm_fl.verts:
    v.co.x += 180.0
    v.co.y += 260.0
    v.co.z = FLOOR_Z
    if v.co.y > 460.0:
        dy = v.co.y - 460.0
        v.co.z += (dy * dy) / 560.0
build_obj("Studio_Cyclorama", bm_fl, col_stage, mat_stage)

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
    bmesh.ops.create_icosphere(bm_d, subdivisions=1, radius=1.7 + (i % 3) * 0.5)
    dust_pellets.append(build_obj(f"ClayDust_{i}", bm_d, col_anim, mat_clay_splat, world_loc=(0, 0, -500)))

# ---------------------------------------------------------------------------
# Camera & Crisp Sun + Studio Area Lighting
# ---------------------------------------------------------------------------
cam_d = bpy.data.cameras.new("AnimCam")
cam_d.lens = 50.0
cam_d.clip_start = 1.0
cam_d.clip_end = 6000.0
cam = bpy.data.objects.new("AnimCam", cam_d)
col_stage.objects.link(cam)
sc.camera = cam


def aim_obj(ob, target):
    ob.rotation_euler = (Vector(target) - ob.location).to_track_quat("-Z", "Y").to_euler()


sun_d = bpy.data.lights.new("SunKey", "SUN")
sun_d.energy = 3.2
sun_d.color = (1.0, 0.98, 0.94)
sun_d.angle = rad(5.0)
sun_o = bpy.data.objects.new("SunKey", sun_d)
col_stage.objects.link(sun_o)
sun_o.location = Vector((-240, -350, 420))
aim_obj(sun_o, (80, 0, 80))

rim_d = bpy.data.lights.new("SunRim", "SUN")
rim_d.energy = 1.8
rim_d.color = (0.82, 0.91, 1.0)
rim_d.angle = rad(12.0)
rim_d.use_shadow = False
rim_o = bpy.data.objects.new("SunRim", rim_d)
col_stage.objects.link(rim_o)
rim_o.location = Vector((300, 320, 260))
aim_obj(rim_o, (40, 0, 80))

fill_d = bpy.data.lights.new("FrontFill", "SUN")
fill_d.energy = 0.95
fill_d.color = (0.94, 0.97, 1.0)
fill_d.angle = rad(28.0)
fill_d.use_shadow = False
fill_o = bpy.data.objects.new("FrontFill", fill_d)
col_stage.objects.link(fill_o)
fill_o.location = Vector((-120, -400, 120))
aim_obj(fill_o, (80, 0, 80))


# ---------------------------------------------------------------------------
# MASTER FRAME-BY-FRAME CHOREOGRAPHY (720 Frames · 24.0 s @ 30 fps · 0 Overlaps!)
# ---------------------------------------------------------------------------
def set_vis(ob, visible: bool):
    ob.hide_render = not visible
    ob.hide_viewport = not visible


def world_to_root(pt):
    return Vector(pt) - ROOT_PIVOT


def apply_pose(f: int):
    root_tilt_y = 0.0
    front_alpha = 1.0

    show_target = (460 <= f <= 682)
    set_vis(target_stand, show_target)
    for o in target_pivot.children:
        set_vis(o, show_target)
    set_vis(splat_marks[0], show_target and f >= 539)
    set_vis(splat_marks[1], show_target and f >= 634)

    # =======================================================================
    # ACT 1: GRIP CLAMSHELL + MAG CATCH + 09 TRIGGER + 6x M3 + FORK + 2x M4
    # =======================================================================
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

    # =======================================================================
    # ACT 2: 08 COLLAR + 10 STATIONARY FORK CATCH + Ø56MM CAMS + MR84ZZ BEARINGS + DUAL-TRACK RIGGING
    # =======================================================================
    set_vis(feed_collar, f >= 150)
    t_fc = ease_out_cubic(f, 151, 166)
    feed_collar.location = REST_LOCAL[feed_collar.name] + Vector((0.0, 0.0, lerp(44.0, 0.0, t_fc)))

    # Slide 10_Stationary Fork Ball-Catch forward from -X into 02_Fork shoulder mortises (after f=166!), then press N52 magnet!
    set_vis(mag_pouch_clip, f >= 166)
    t_catch_in = ease_out_cubic(f, 167, 181)
    mag_pouch_clip.location = REST_LOCAL[mag_pouch_clip.name] + Vector((lerp(-30.0, 0.0, t_catch_in), 0.0, 0.0))
    mag_pouch_clip.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")

    set_vis(n52_magnet, f >= 178)
    t_n52 = ease_out_cubic(f, 179, 190)
    n52_magnet.location = REST_LOCAL[n52_magnet.name] + Vector((lerp(-22.0, 0.0, t_n52), 0.0, 0.0))
    n52_magnet.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")

    for idx, (cl, s) in enumerate(((clamp_l, -1), (clamp_r, +1))):
        f0 = 188 + idx * 6
        t_cl = ease_out_cubic(f, f0, f0 + 16)
        set_vis(cl, f >= f0 - 1)
        set_vis(cam_bearings[idx], f >= f0 - 1)
        cam_drop_off = Vector((lerp(-24.0, 0.0, t_cl), 0.0, lerp(44.0, 0.0, t_cl)))
        cl.location = REST_LOCAL[cl.name] + cam_drop_off
        cam_bearings[idx].location = REST_LOCAL[cam_bearings[idx].name] + cam_drop_off

        fn0 = f0 + 2
        t_n = ease_out_cubic(f, fn0, fn0 + 14)
        set_vis(m4_anchor_nuts[idx], f >= fn0 - 1)
        m4_anchor_nuts[idx].location = REST_LOCAL[m4_anchor_nuts[idx].name] + Vector((0.0, s * lerp(-12.0, 0.0, t_n), 0.0))

        fb0 = f0 + 17
        t_b = ease_out_cubic(f, fb0, fb0 + 16)
        set_vis(m4_clamp_bolts[idx], f >= fb0)
        m4_clamp_bolts[idx].location = REST_LOCAL[m4_clamp_bolts[idx].name] + Vector((0.0, s * lerp(24.0, 0.0, t_b), 0.0))
        m4_clamp_bolts[idx].rotation_euler = Euler((0.0, rad(1080.0 * t_b), 0.0), "XYZ")

        t_ab = ease_out_cubic(f, fb0 + 2, fb0 + 18)
        set_vis(m4_anchor_bolts[idx], f >= fb0 + 2)
        m4_anchor_bolts[idx].location = REST_LOCAL[m4_anchor_bolts[idx].name] + Vector((0.0, s * lerp(24.0, 0.0, t_ab), 0.0))
        m4_anchor_bolts[idx].rotation_euler = Euler((0.0, rad(1080.0 * t_ab), 0.0), "XYZ")

    show_bands = (f >= 236)
    for strand in (draw_cord_l, draw_cord_r, power_band_l, power_band_r, pouch_ob):
        set_vis(strand, show_bands)

    # =======================================================================
    # ACT 3: HOLLOW MAGAZINE ASSEMBLY, BALL LOADING & INSERTION (F 271..460)
    # =======================================================================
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

    # =======================================================================
    # ACT 4: SCHEME 2C OPEN-TOP POUCH LIFT + Ø56MM 193.4° 67.2% LET-OFF + 2 RAPID-FIRE SHOTS!
    # =======================================================================
    pouch_rest   = Vector((-2.0, 0.0, FIRE_LINE_Z))
    pouch_pinch  = Vector((-12.0, 0.0, FIRE_LINE_Z))
    pouch_draw_1 = Vector((-125.0, 0.0, FIRE_LINE_Z))
    pouch_draw_2 = Vector((-127.0, 0.0, FIRE_LINE_Z))

    pouch_pos_w = pouch_rest.copy()
    pouch_fold = 0.0
    band_sag = 0.8
    band_whip = 0.0
    lift_frac_1 = -1.0
    lift_frac_2 = -1.0

    if f >= 474:
        if f < 490:
            # Lift Ball 0 smoothly upward out of stationary 10_ForkBallCatch open top into 0.45g soft pouch!
            t = smoother(f, 474, 490)
            lift_frac_1 = t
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
                osc_x = 7.0 * exp(-5.8 * dt2) * cos(2.0 * pi * 3.8 * dt2)
                osc_z = 2.6 * exp(-5.2 * dt2) * sin(2.0 * pi * 4.0 * dt2)
                pouch_pos_w = pouch_rest + Vector((osc_x, 0.0, max(-0.8, osc_z)))
                pouch_fold = 1.0 - smooth(f, 533, 546)
                band_whip = 7.5 * damped_osc(dt2, 5.0, 6.5)
                band_sag = lerp(0.0, 0.8, clamp01(dt2 * 2.0))
            root_tilt_y = rad(-1.8 * exp(-10.0 * dt) + 2.8 * damped_osc(dt, 4.2, 7.5))
        elif f < 598:
            t = smoother(f, 584, 598)
            lift_frac_2 = t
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
                osc_x = 7.0 * exp(-5.6 * dt2) * cos(2.0 * pi * 3.6 * dt2)
                osc_z = 2.6 * exp(-5.0 * dt2) * sin(2.0 * pi * 3.9 * dt2)
                pouch_pos_w = pouch_rest + Vector((osc_x, 0.0, max(-0.8, osc_z)))
                pouch_fold = 1.0 - smooth(f, 629, 642)
                band_whip = 7.5 * damped_osc(dt2, 4.8, 6.2)
                band_sag = lerp(0.0, 0.8, clamp01(dt2 * 2.0))
            root_tilt_y = rad(-2.0 * exp(-10.0 * dt) + 3.0 * damped_osc(dt, 4.2, 7.2))

    slingshot_root.location = ROOT_PIVOT.copy()
    slingshot_root.rotation_euler = Euler((0.0, root_tilt_y, 0.0), "XYZ")
    root_rot_m = Euler((0.0, root_tilt_y, 0.0), "XYZ").to_matrix()

    # Exact Scheme-2C Single-Turn Cam Law: 193.4 deg over full draw into 67.2% Let-Off Valley!
    draw_payout = max(0.0, -(pouch_pos_w.x - (-2.0)))
    roller_rad_abs = rad(193.4 * clamp01(draw_payout / 123.0))
    roller_rot_y = -roller_rad_abs - rad(band_whip * 0.8)
    clamp_l.rotation_euler = Euler((0.0, roller_rot_y, 0.0), "XYZ")
    clamp_r.rotation_euler = Euler((0.0, roller_rot_y, 0.0), "XYZ")

    pouch_eul = Euler((0.0, -rad(90.0 * pouch_fold), 0.0), "XYZ")
    pouch_rot_m = pouch_eul.to_matrix()
    update_deformable_pouch(pouch_fold)
    pouch_ob.location = pouch_pos_w - ROOT_PIVOT
    pouch_ob.rotation_euler = pouch_eul

    if show_bands:
        update_two_track_rigging(pouch_pos_w, pouch_fold, roller_rad_abs, sag=band_sag, whip_x=band_whip)

    pouch_ball_w = pouch_pos_w + pouch_rot_m @ Vector((0.0, 0.0, -4.88))
    stationary_seat_w = Vector((0.0, 0.0, CATCH_BALL_Z))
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
            elif f < 474:
                b_ob.location = ROOT_PIVOT + root_rot_m @ (stationary_seat_w - ROOT_PIVOT)
            elif f < 490:
                z_lift = lerp(CATCH_BALL_Z, pouch_ball_w.z, lift_frac_1)
                x_lift = lerp(0.0, pouch_ball_w.x, lift_frac_1 ** 1.85)
                clip_petal_open = max(clip_petal_open, clip_flex_for_ball_z(z_lift))
                b_ob.location = ROOT_PIVOT + root_rot_m @ (Vector((x_lift, 0.0, z_lift)) - ROOT_PIVOT)
            elif f < 530:
                b_ob.location = ROOT_PIVOT + root_rot_m @ (pouch_ball_w - ROOT_PIVOT)
            elif f <= 533:
                t = ease_in_cubic(f, 530, 533)
                bx = pouch_pos_w.x + 4.88 + 16.0 * (t ** 3)
                b_ob.location = ROOT_PIVOT + root_rot_m @ (Vector((bx, 0.0, FIRE_LINE_Z)) - ROOT_PIVOT)
            elif f <= 539:
                t = lin(f, 533, 539)
                bx = lerp(18.88, TARGET_X - 4.5, t)
                bz = lerp(FIRE_LINE_Z, TARGET_Z + 1.0, t) + 2.4 * sin(pi * t)
                b_ob.location = Vector((bx, 1.5 * t, bz))
            else:
                set_vis(b_ob, False)
        elif k == 1 and f >= 572:
            if f < 578:
                z_cur = lerp(86.00, CATCH_BALL_Z, ease_out_cubic(f, 572, 578))
                clip_petal_open = max(clip_petal_open, clip_flex_for_ball_z(z_cur))
                b_ob.location = ROOT_PIVOT + root_rot_m @ (Vector((0.0, 0.0, z_cur)) - ROOT_PIVOT)
            elif f < 584:
                b_ob.location = ROOT_PIVOT + root_rot_m @ (stationary_seat_w - ROOT_PIVOT)
            elif f < 598:
                z_lift = lerp(CATCH_BALL_Z, pouch_ball_w.z, lift_frac_2)
                x_lift = lerp(0.0, pouch_ball_w.x, lift_frac_2 ** 1.85)
                clip_petal_open = max(clip_petal_open, clip_flex_for_ball_z(z_lift))
                b_ob.location = ROOT_PIVOT + root_rot_m @ (Vector((x_lift, 0.0, z_lift)) - ROOT_PIVOT)
            elif f < 626:
                b_ob.location = ROOT_PIVOT + root_rot_m @ (pouch_ball_w - ROOT_PIVOT)
            elif f <= 629:
                t = ease_in_cubic(f, 626, 629)
                bx = pouch_pos_w.x + 4.88 + 16.0 * (t ** 3)
                b_ob.location = ROOT_PIVOT + root_rot_m @ (Vector((bx, 0.0, FIRE_LINE_Z)) - ROOT_PIVOT)
            elif f <= 634:
                t = lin(f, 629, 634)
                bx = lerp(18.88, TARGET_X - 4.5, t)
                bz = lerp(FIRE_LINE_Z, TARGET_Z - 2.5, t) + 2.2 * sin(pi * t)
                b_ob.location = Vector((bx, -4.0 * t, bz))
            else:
                set_vis(b_ob, False)
        else:
            b_ob.location = ROOT_PIVOT + root_rot_m @ (Vector((0.0, 0.0, stack_z)) - ROOT_PIVOT)
    update_deformed_clip_petals(clip_petal_open)

    # Target Swing & Clay Dust Burst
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

    # =======================================================================
    # CINEMATIC CAMERA FRAMING (Tailored to 111.8mm Outboard Fork & Ø56mm Cams!)
    # =======================================================================
    cam_keys = [
        (  1, (-215, -285, 128), ( -6,   0,  52), 49.0),
        ( 95, (-220, -310, 160), ( -8,   0,  70), 47.0),
        (150, ( 175, -345, 212), (-16,   0, 118), 47.0),
        (255, ( 185, -355, 206), (-16,   0, 116), 46.0),
        (280, (-175, -265, -25), (-12,   0, -66), 49.0),
        (388, (-160, -250, -18), (-12,   0, -60), 49.0),
        (415, ( 155, -435, 124), (-22,   0,  74), 42.0),
        (458, ( 165, -440, 130), (-22,   0,  80), 42.0),
        (474, (-190, -650, 214), ( 88,   0, 110), 39.0),
        (530, (-205, -645, 212), ( 82,   0, 110), 39.0),
        (552, (-140, -625, 212), (112,   0, 112), 40.0),
        (574, ( 135, -595, 204), ( 68,   0, 108), 40.0),
        (624, (-205, -645, 212), ( 82,   0, 110), 39.0),
        (648, (-135, -620, 212), (116,   0, 112), 40.0),
        (686, (-255, -440, 140), (-14,   0,  52), 42.0),
        (720, (-225, -450, 146), (-14,   0,  54), 42.0),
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


if MODE == "preview":
    preview_frames = [36, 92, 175, 245, 324, 376, 448, 484, 528, 698]
    print(f"\n=== RENDERING {len(preview_frames)} PREVIEW MILESTONE FRAMES ===", flush=True)
    for pf in preview_frames:
        sc.frame_set(pf)
        apply_pose(pf)
        bpy.context.view_layer.update()
        out_p = PREV_DIR / f"preview_f{pf:03d}.png"
        sc.render.filepath = str(out_p)
        bpy.ops.render.render(write_still=True)
        print(f"  [PREVIEW] f={pf:03d} -> {out_p.name}", flush=True)
    print("PREVIEW COMPLETE!", flush=True)
elif MODE == "render":
    print(f"\n=== RENDERING ALL {TOTAL_FRAMES} ANIMATION FRAMES (1280x720 @ 30fps EEVEE GPU) ===", flush=True)
    for f in range(1, TOTAL_FRAMES + 1):
        sc.frame_set(f)
        apply_pose(f)
        bpy.context.view_layer.update()
        out_p = FRAMES_DIR / f"f_{f:04d}.png"
        sc.render.filepath = str(out_p)
        bpy.ops.render.render(write_still=True)
        if f % 60 == 0 or f == 1 or f == TOTAL_FRAMES:
            print(f"  [FRAME] {f:03d}/{TOTAL_FRAMES} ({100.0 * f / TOTAL_FRAMES:5.1f}%)", flush=True)
    print("ALL 720 FRAMES RENDERED!", flush=True)
