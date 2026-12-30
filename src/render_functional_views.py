"""Render 3 publication-grade Cycles Metal GPU visualizations for the 8mm Compound-Roller Magazine-Fed Slingshot:
  1. cutaway_raw.png   -> Front Grip Half & Front Fork Half cutaway, revealing the complete internal 8mm clay-ball
                          feeding path, 09 bow-spring FeedTrigger, 04 MagCatch, hollow magazine + cam-opened lips,
                          and right-wing 03 Compound Eccentric Cam-Roller + M4x20 Roller/Anchor axles!
  2. exploded_raw.png  -> Full 12-part + reference hardware exploded assembly diagram with 3D guide axes!
  3. plate_raw.png     -> Zero-support All-in-One 12-piece layout on a textured PEI print bed!

Run:
  "/Applications/Blender 5.3.app/Contents/MacOS/Blender" -b \
      "/Volumes/workspace/ai/物理学/3D打印版-供弹可发射改装版/弹弓与弹夹-8mm供弹改装工程.blend" \
      --factory-startup --python-exit-code 1 -P src_print_functional/render_functional_views.py
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import bmesh
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Euler, Matrix, Vector

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "3D打印版-供弹可发射改装版"
QA_DIR = ROOT / ".qa" / "print_functional"
QA_DIR.mkdir(parents=True, exist_ok=True)

sc = bpy.context.scene
for lc in sc.view_layers[0].layer_collection.children:
    lc.exclude = False
bpy.context.view_layer.update()

sc.render.engine = "CYCLES"
try:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == "METAL")
    sc.cycles.device = "GPU"
except Exception as e:
    print("Metal fallback:", e, flush=True)
    sc.cycles.device = "CPU"

sc.cycles.samples = 80
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.015
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 8
sc.view_settings.view_transform = "AgX"
try:
    sc.view_settings.look = "AgX - Punchy"
except TypeError:
    pass
sc.view_settings.exposure = -0.15

world = bpy.data.worlds.new("FuncStudioWorld")
sc.world = world
wnt = world.node_tree
wnt.nodes.clear()
w_out = wnt.nodes.new("ShaderNodeOutputWorld")
w_bg = wnt.nodes.new("ShaderNodeBackground")
w_bg.inputs["Color"].default_value = (0.84, 0.87, 0.91, 1.0)
w_bg.inputs["Strength"].default_value = 0.75
wnt.links.new(w_bg.outputs["Background"], w_out.inputs["Surface"])

sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"


def tune_mat(name, base_col, metallic, roughness, layer_bump=0.10):
    m = bpy.data.materials.get(name)
    if not m:
        return
    nt = m.node_tree
    bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bs.inputs["Base Color"].default_value = base_col
    bs.inputs["Metallic"].default_value = metallic
    bs.inputs["Roughness"].default_value = roughness
    if "Coat Weight" in bs.inputs:
        bs.inputs["Coat Weight"].default_value = 0.14 if metallic > 0.3 else 0.06
    if layer_bump > 0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 2.0 * math.pi / 0.16
        sn = nt.nodes.new("ShaderNodeMath"); sn.operation = "SINE"
        bmp = nt.nodes.new("ShaderNodeBump"); bmp.inputs["Strength"].default_value = layer_bump; bmp.inputs["Distance"].default_value = 0.012
        nt.links.new(tc.outputs["Object"], sep.inputs[0])
        nt.links.new(sep.outputs[2], mul.inputs[0])
        nt.links.new(mul.outputs[0], sn.inputs[0])
        nt.links.new(sn.outputs[0], bmp.inputs["Height"])
        nt.links.new(bmp.outputs[0], bs.inputs["Normal"])


tune_mat("M_PETG_TacticalSilver", (0.56, 0.62, 0.68, 1.0), 0.58, 0.30, 0.10)
tune_mat("M_PETG_SteelGrey",      (0.38, 0.44, 0.50, 1.0), 0.52, 0.34, 0.10)
tune_mat("M_PETG_CoolGrey",       (0.70, 0.75, 0.80, 1.0), 0.64, 0.26, 0.08)
tune_mat("M_PETG_CompoundCam",    (0.80, 0.85, 0.90, 1.0), 0.82, 0.20, 0.06)
tune_mat("M_PETG_SignalOrange",   (0.86, 0.22, 0.04, 1.0), 0.04, 0.34, 0.08)
tune_mat("M_PETG_Charcoal",       (0.08, 0.10, 0.12, 1.0), 0.08, 0.42, 0.08)
tune_mat("M_TPU_Mint",            (0.04, 0.64, 0.46, 1.0), 0.04, 0.36, 0.08)
tune_mat("M_Hardware_Steel",      (0.24, 0.27, 0.31, 1.0), 0.94, 0.22, 0.00)
tune_mat("M_ClayBall_8mm",        (0.34, 0.18, 0.09, 1.0), 0.00, 0.66, 0.00)

col_studio = bpy.data.collections.new("_Studio")
sc.collection.children.link(col_studio)

cam_d = bpy.data.cameras.new("Cam")
cam_d.type = "ORTHO"
cam_d.clip_start = 1.0
cam_d.clip_end = 5000.0
cam = bpy.data.objects.new("Cam", cam_d)
col_studio.objects.link(cam)
sc.camera = cam


def aim(ob, target):
    ob.rotation_euler = (Vector(target) - ob.location).to_track_quat("-Z", "Y").to_euler()


def add_light(pos, target, w, h, energy, color):
    ld = bpy.data.lights.new("L", "AREA")
    ld.shape = "RECTANGLE"; ld.size = w; ld.size_y = h; ld.energy = energy; ld.color = color
    lo = bpy.data.objects.new("L", ld)
    col_studio.objects.link(lo)
    lo.location = Vector(pos)
    aim(lo, target)
    return lo


add_light((-240, -360, 290), (10, 0, 70), 260, 320, 620000, (1.0, 0.98, 0.95))
add_light((300, -200, 220),  (10, 0, 70), 220, 260, 280000, (0.86, 0.93, 1.0))
add_light((220, 260, 240),   (10, 0, 70), 240, 300, 440000, (0.92, 0.96, 1.0))
add_light((-80, -240, -200), (10, 0, 70), 260, 260, 200000, (0.90, 0.94, 1.0))

flag_mat = bpy.data.materials.new("M_DarkFlag")
fbs = next(n for n in flag_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
fbs.inputs["Base Color"].default_value = (0.02, 0.03, 0.04, 1.0)
fbs.inputs["Roughness"].default_value = 0.9
for idx, (pos, sz) in enumerate([((360, -340, 80), (260, 440)), ((-360, 120, 100), (260, 440))]):
    bm = bmesh.new()
    hw, hh = sz[0] * 0.5, sz[1] * 0.5
    bm.faces.new([bm.verts.new((-hw, -hh, 0)), bm.verts.new((hw, -hh, 0)),
                  bm.verts.new((hw, hh, 0)), bm.verts.new((-hw, hh, 0))])
    me = bpy.data.meshes.new(f"Flag_{idx}"); bm.to_mesh(me); bm.free(); me.materials.append(flag_mat)
    ob = bpy.data.objects.new(f"Flag_{idx}", me)
    col_studio.objects.link(ob); ob.location = Vector(pos); aim(ob, (10, 0, 70))
    ob.visible_camera = False; ob.visible_shadow = False


def set_only_collections(names):
    for lc in sc.view_layers[0].layer_collection.children:
        lc.exclude = (lc.name not in names and lc.name != "_Studio")
    bpy.context.view_layer.update()


def proj(pt3, w, h):
    co = world_to_camera_view(sc, cam, Vector(pt3))
    return [round(co.x * w, 1), round((1.0 - co.y) * h, 1)]


def dup(src, col, offset=(0, 0, 0), rot_deg=(0, 0, 0)):
    me = src.data.copy()
    ob = bpy.data.objects.new(src.name + "_v", me)
    col.objects.link(ob)
    ob.location = Vector(src.location) + Vector(offset)
    ob.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
    return ob


def add_dashed_axis(col, p0, p1, r=0.42, dash=4.0, gap=3.2):
    v0, v1 = Vector(p0), Vector(p1)
    d = v1 - v0
    L = d.length
    if L < 1e-3:
        return
    u_dir = d / L
    mat = bpy.data.materials.get("M_DashAxis")
    if not mat:
        mat = bpy.data.materials.new("M_DashAxis")
        bs = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bs.inputs["Base Color"].default_value = (0.08, 0.42, 0.62, 1.0)
        bs.inputs["Roughness"].default_value = 0.45
    t = 0.0
    bm = bmesh.new()
    while t < L:
        t2 = min(L, t + dash)
        a = v0 + u_dir * t
        b = v0 + u_dir * t2
        mid = (a + b) * 0.5
        seg_l = (b - a).length
        q = Vector((0, 0, 1)).rotation_difference(u_dir).to_matrix().to_4x4()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=10,
                              radius1=r, radius2=r, depth=seg_l,
                              matrix=Matrix.Translation(mid) @ q)
        t += dash + gap
    me = bpy.data.meshes.new("DashAxis"); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    ob = bpy.data.objects.new("DashAxis", me)
    col.objects.link(ob)


asm = {o.name: o for o in bpy.data.collections["01_Assembled_组装预览"].objects}
demo = {o.name: o for o in bpy.data.collections["00_Demo_参考五金与泥丸"].objects}

# ===========================================================================
# RENDER 1: INTERNAL CUTAWAY MECHANISM VIEW (cutaway_raw.png)
# ===========================================================================
print("\n=== RENDER 1: INTERNAL CUTAWAY MECHANISM VIEW ===", flush=True)
col_cut = bpy.data.collections.new("_Cutaway")
sc.collection.children.link(col_cut)

dup(asm["01B_握把后壳_Grip_Back"], col_cut)
dup(asm["04_弹夹释放卡扣_MagCatch"], col_cut)
dup(asm["09_食指供弹扳机_FeedTrigger"], col_cut)
dup(asm["06A_弹夹底盖_MagBase"], col_cut)
dup(asm["06B_尾钮锁销_BaseLockPin"], col_cut)
dup(asm["07_托弹板_Follower"], col_cut)
dup(asm["08_出弹口限位圈_FeedCollar"], col_cut)
dup(asm["03_复合偏心滚轮_R_CompoundRoller_R"], col_cut)
if "11_8mm打印练习弹丸_PracticeBall" in asm:
    dup(asm["11_8mm打印练习弹丸_PracticeBall"], col_cut)

# Half-section 10_顶部磁吸捏环座_MagPouchClip (Z=114.6..129.1) & Demo_SuedePouch (Z=160.5) on -Y so seated ball, N52 magnet & top pouch are crystal-clear!
clip_cut = dup(asm["10_顶部磁吸捏环座_MagPouchClip"], col_cut)
ccut_box = bpy.data.objects.new("_TmpCCut", bpy.data.meshes.new("_TmpCCut"))
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
for v in bm.verts:
    v.co.x *= 36.0; v.co.y = -10.5 + v.co.y * 20.0; v.co.z = 141.0 + v.co.z * 58.0
bm.to_mesh(ccut_box.data); bm.free(); col_cut.objects.link(ccut_box)
m_cb = clip_cut.modifiers.new("Cut", "BOOLEAN"); m_cb.operation = "DIFFERENCE"; m_cb.solver = "MANIFOLD"; m_cb.object = ccut_box
bpy.context.view_layer.update()
with bpy.context.temp_override(active_object=clip_cut, object=clip_cut, selected_objects=[clip_cut], selected_editable_objects=[clip_cut]):
    bpy.ops.object.modifier_apply(modifier=m_cb.name)

pouch_cut = dup(demo["Demo_SuedePouch"], col_cut)
m_pb = pouch_cut.modifiers.new("Cut", "BOOLEAN"); m_pb.operation = "DIFFERENCE"; m_pb.solver = "MANIFOLD"; m_pb.object = ccut_box
bpy.context.view_layer.update()
with bpy.context.temp_override(active_object=pouch_cut, object=pouch_cut, selected_objects=[pouch_cut], selected_editable_objects=[pouch_cut]):
    bpy.ops.object.modifier_apply(modifier=m_pb.name)
bpy.data.objects.remove(ccut_box, do_unlink=True)

mag_cut = dup(asm["05_空心供弹弹夹_MagBody"], col_cut)
cut_box = bpy.data.objects.new("_TmpCut", bpy.data.meshes.new("_TmpCut"))
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
for v in bm.verts:
    v.co.x *= 12.0; v.co.y = -5.5 + v.co.y * 6.6; v.co.z = 45.0 + v.co.z * 84.0
bm.to_mesh(cut_box.data); bm.free(); col_cut.objects.link(cut_box)
m_bool = mag_cut.modifiers.new("Cut", "BOOLEAN"); m_bool.operation = "DIFFERENCE"; m_bool.solver = "MANIFOLD"; m_bool.object = cut_box
bpy.context.view_layer.update()
with bpy.context.temp_override(active_object=mag_cut, object=mag_cut, selected_objects=[mag_cut], selected_editable_objects=[mag_cut]):
    bpy.ops.object.modifier_apply(modifier=m_bool.name)
bpy.data.objects.remove(cut_box, do_unlink=True)

fork_cut = dup(asm["02_供弹弓头_Fork"], col_cut)
fcut_box = bpy.data.objects.new("_TmpFCut", bpy.data.meshes.new("_TmpFCut"))
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
for v in bm.verts:
    v.co.x *= 64.0; v.co.y = -33.0 + v.co.y * 65.0; v.co.z = 115.0 + v.co.z * 86.0
bm.to_mesh(fcut_box.data); bm.free(); col_cut.objects.link(fcut_box)
m_fb = fork_cut.modifiers.new("Cut", "BOOLEAN"); m_fb.operation = "DIFFERENCE"; m_fb.solver = "MANIFOLD"; m_fb.object = fcut_box
bpy.context.view_layer.update()
with bpy.context.temp_override(active_object=fork_cut, object=fork_cut, selected_objects=[fork_cut], selected_editable_objects=[fork_cut]):
    bpy.ops.object.modifier_apply(modifier=m_fb.name)
bpy.data.objects.remove(fcut_box, do_unlink=True)

dup(asm["01A_握把前壳_Grip_Front"], col_cut, offset=(-86.0, -4.0, 0.0), rot_deg=(0.0, 0.0, 12.0))

# Include all demo clay balls, N52 magnet, spring & +Y right-wing M4 bolts, nuts & MR84ZZ bearing
for k, o in demo.items():
    if k.startswith(("Demo_ClayBall", "Demo_Spring", "Demo_N52_Magnet")) or "_1_" in k or k.endswith("_1"):
        dup(o, col_cut)

set_only_collections({"_Cutaway"})
sc.render.film_transparent = True
W_CUT, H_CUT = 1800, 1460
sc.render.resolution_x = W_CUT
sc.render.resolution_y = H_CUT
cam.location = Vector((-142.0, -425.0, 174.0))
cam_d.ortho_scale = 244.0
aim(cam, (-14.0, 5.0, 80.0))
bpy.context.view_layer.update()

cut_anchors = {
    "mag_clip":     proj((0.0, 3.0, 143.5), W_CUT, H_CUT),
    "adsorbed_ball":proj((0.0, 0.0, 130.0), W_CUT, H_CUT),
    "ready_ball":   proj((0.0, 0.0, 113.5), W_CUT, H_CUT),
    "feed_collar":  proj((6.0, 2.0, 112.5), W_CUT, H_CUT),
    "band_clamp_r": proj((-3.6, 35.2, 136.0), W_CUT, H_CUT),
    "fork_m4":      proj((0.0, 14.0, 108.0), W_CUT, H_CUT),
    "cam_wedge":    proj((5.0, 4.0, 87.5), W_CUT, H_CUT),
    "feed_trig":    proj((39.5, 0.0, 86.0), W_CUT, H_CUT),
    "trig_gate":    proj((3.0, 0.0, 91.8), W_CUT, H_CUT),
    "mag_catch":    proj((-18.5, 0.0, 32.5), W_CUT, H_CUT),
    "catch_hook":   proj((-8.0, 0.0, 58.0), W_CUT, H_CUT),
    "catch_spring": proj((-14.5, 0.0, 72.0), W_CUT, H_CUT),
    "clay_balls":   proj((0.0, 0.0, 68.0), W_CUT, H_CUT),
    "follower":     proj((0.0, -4.0, 18.0), W_CUT, H_CUT),
    "spring":       proj((0.0, 0.0, 5.5), W_CUT, H_CUT),
    "base_lock":    proj((0.0, 0.0, -6.5), W_CUT, H_CUT),
    "front_shell":  proj((-86.0, -14.0, 58.0), W_CUT, H_CUT),
    "finger_loop":  proj((40.0, 0.0, 86.0), W_CUT, H_CUT),
}
sc.render.filepath = str(QA_DIR / "cutaway_raw.png")
bpy.ops.render.render(write_still=True)

# ===========================================================================
# RENDER 2: EXPLODED ASSEMBLY DIAGRAM (exploded_raw.png)
# ===========================================================================
print("\n=== RENDER 2: EXPLODED ASSEMBLY DIAGRAM ===", flush=True)
col_exp = bpy.data.collections.new("_Exploded")
sc.collection.children.link(col_exp)

offsets = {
    "01A_握把前壳_Grip_Front":             (  0.0, -40.0,   0.0),
    "01B_握把后壳_Grip_Back":              (  0.0,  38.0,   0.0),
    "04_弹夹释放卡扣_MagCatch":            (-56.0,   0.0,   0.0),
    "09_食指供弹扳机_FeedTrigger":         ( 46.0,   0.0,   0.0),
    "02_供弹弓头_Fork":                    (  0.0,   0.0,  34.0),
    "08_出弹口限位圈_FeedCollar":          (  0.0,   0.0,  58.0),
    "03_复合偏心滚轮_L_CompoundRoller_L":   (-14.0, -32.0,  58.0),
    "03_复合偏心滚轮_R_CompoundRoller_R":   (-14.0,  32.0,  58.0),
    "10_顶部磁吸捏环座_MagPouchClip":       (-18.0,   0.0,  76.0),
    "11_8mm打印练习弹丸_PracticeBall":      (  0.0,   0.0, 104.0),
    "05_空心供弹弹夹_MagBody":             (  0.0,   0.0, -72.0),
    "07_托弹板_Follower":                  (  0.0, -32.0, -72.0),
    "06A_弹夹底盖_MagBase":                (  0.0,   0.0, -96.0),
    "06B_尾钮锁销_BaseLockPin":            (  0.0,   0.0, -118.0),
}
for name, off in offsets.items():
    dup(asm[name], col_exp, offset=off)

dup(demo["Demo_N52_Magnet_8x4"], col_exp, offset=(-36.0, 0.0, 76.0))
dup(demo["Demo_ClayBall_06"], col_exp, offset=(0.0, 0.0, -48.0))
dup(demo["Demo_Spring_0.35x7.0"], col_exp, offset=(0.0, 0.0, -86.0))

add_dashed_axis(col_exp, (0, 0, -118), (0, 0, 236))
add_dashed_axis(col_exp, (-36, 0, 211.2), (0, 0, 211.2))
add_dashed_axis(col_exp, (0, -40, 45), (0, 38, 45))
add_dashed_axis(col_exp, (-56, 0, 45), (-14, 0, 45))
add_dashed_axis(col_exp, (10, 0, 91.8), (85, 0, 91.8))
add_dashed_axis(col_exp, (-3.6, -35.2, 165.2), (-17.6, -67.2, 189.2))
add_dashed_axis(col_exp, (-3.6,  35.2, 165.2), (-17.6,  67.2, 189.2))
add_dashed_axis(col_exp, (0, -32, -54), (0, 0, -54))

set_only_collections({"_Exploded"})
W_EXP, H_EXP = 1800, 1900
sc.render.resolution_x = W_EXP
sc.render.resolution_y = H_EXP
cam.location = Vector((-290.0, -340.0, 208.0))
cam_d.ortho_scale = 408.0
aim(cam, (2.0, 0.0, 54.0))
bpy.context.view_layer.update()

exp_anchors = {
    "01A":    proj((0.0, -52.0, 62.0), W_EXP, H_EXP),
    "01B":    proj((0.0,  50.0, 50.0), W_EXP, H_EXP),
    "02":     proj((0.0,  36.0, 156.0), W_EXP, H_EXP),
    "03L":    proj((-17.6, -67.2, 189.2), W_EXP, H_EXP),
    "03R":    proj((-17.6,  67.2, 189.2), W_EXP, H_EXP),
    "04":     proj((-73.0, 0.0, 42.0), W_EXP, H_EXP),
    "09":     proj(( 82.0, 0.0, 86.0), W_EXP, H_EXP),
    "05":     proj((0.0,  -6.0, -24.0), W_EXP, H_EXP),
    "06A":    proj((0.0,  -7.0, -98.0), W_EXP, H_EXP),
    "06B":    proj((0.0,   0.0, -121.0), W_EXP, H_EXP),
    "07":     proj((0.0, -36.0, -54.0), W_EXP, H_EXP),
    "08":     proj((0.0,   0.0, 171.0), W_EXP, H_EXP),
    "10":     proj((-18.0,  4.0, 213.0), W_EXP, H_EXP),
    "11":     proj((0.0,   0.0, 234.0), W_EXP, H_EXP),
    "ball":   proj((0.0,   0.0, 234.0), W_EXP, H_EXP),
}
sc.render.filepath = str(QA_DIR / "exploded_raw.png")
bpy.ops.render.render(write_still=True)

# ===========================================================================
# RENDER 3: ZERO-SUPPORT ALL-IN-ONE BUILD PLATE VIEW (plate_raw.png)
# ===========================================================================
print("\n=== RENDER 3: ZERO-SUPPORT BUILD PLATE VIEW ===", flush=True)
col_bed = bpy.data.collections.new("_BedVisual")
sc.collection.children.link(col_bed)

plate_objs = list(bpy.data.collections["02_Plate_All_整盘打印"].objects)
pxs = [v.co.x for o in plate_objs if o.type == "MESH" for v in o.data.vertices]
pys = [v.co.y for o in plate_objs if o.type == "MESH" for v in o.data.vertices]
bed_cx = (min(pxs) + max(pxs)) * 0.5
bed_cy = (min(pys) + max(pys)) * 0.5

bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
for v in bm.verts:
    v.co.x = bed_cx + v.co.x * 258.0
    v.co.y = bed_cy + v.co.y * 258.0
    v.co.z = -1.5 + v.co.z * 3.0
me_bed = bpy.data.meshes.new("PEIBed"); bm.to_mesh(me_bed); bm.free()
m_bed = bpy.data.materials.new("M_PEIBed")
bbs = next(n for n in m_bed.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
bbs.inputs["Base Color"].default_value = (0.045, 0.052, 0.062, 1.0)
bbs.inputs["Roughness"].default_value = 0.58
bbs.inputs["Metallic"].default_value = 0.15
me_bed.materials.append(m_bed)
col_bed.objects.link(bpy.data.objects.new("PEIBed", me_bed))

m_grid = bpy.data.materials.new("M_PEIGrid")
gbs = next(n for n in m_grid.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
gbs.inputs["Base Color"].default_value = (0.16, 0.20, 0.25, 1.0)
gbs.inputs["Roughness"].default_value = 0.5
bm_g = bmesh.new()
for i in range(-6, 7):
    p = i * 20.0
    bmesh.ops.create_cube(bm_g, size=1.0, matrix=Matrix.Translation((bed_cx, bed_cy + p, 0.04)) @ Matrix.Diagonal((252.0, 0.35, 0.08, 1.0)))
    bmesh.ops.create_cube(bm_g, size=1.0, matrix=Matrix.Translation((bed_cx + p, bed_cy, 0.04)) @ Matrix.Diagonal((0.35, 252.0, 0.08, 1.0)))
me_g = bpy.data.meshes.new("PEIGrid"); bm_g.to_mesh(me_g); bm_g.free(); me_g.materials.append(m_grid)
col_bed.objects.link(bpy.data.objects.new("PEIGrid", me_g))

set_only_collections({"02_Plate_All_整盘打印", "_BedVisual"})
W_BED, H_BED = 1800, 1280
sc.render.resolution_x = W_BED
sc.render.resolution_y = H_BED
cam.location = Vector((bed_cx, bed_cy - 280.0, 325.0))
cam_d.ortho_scale = 296.0
aim(cam, (bed_cx, bed_cy + 5.0, 8.0))
bpy.context.view_layer.update()

sc.render.filepath = str(QA_DIR / "plate_raw.png")
bpy.ops.render.render(write_still=True)

# ===========================================================================
# RENDER 4: TOP N52 MAGNETIC ADSORPTION MECHANISM CLOSEUP (mag_top_closeup_raw.png)
# ===========================================================================
print("\n=== RENDER 4: TOP N52 MAGNETIC ADSORPTION CLOSEUP ===", flush=True)
add_dashed_axis(col_cut, (0.0, 0.0, 94.0), (0.0, 0.0, 127.0), r=0.36, dash=2.6, gap=2.0)
set_only_collections({"_Cutaway"})
sc.render.film_transparent = True
W_MAG, H_MAG = 1260, 1040
sc.render.resolution_x = W_MAG
sc.render.resolution_y = H_MAG
cam.location = Vector((-105.0, -320.0, 150.0))
cam_d.ortho_scale = 76.0
aim(cam, (0.0, 4.0, 130.0))
bpy.context.view_layer.update()

mag_anchors = {
    "pinch_loop":   proj((0.0, 2.0, 146.5), W_MAG, H_MAG),
    "n52_magnet":   proj((0.7, 1.5, 135.2), W_MAG, H_MAG),
    "pouch_strap":  proj((0.0, 10.0, 137.1), W_MAG, H_MAG),
    "adsorbed_ball":proj((0.0, 0.0, 130.0), W_MAG, H_MAG),
    "feed_collar":  proj((4.5, 2.0, 112.5), W_MAG, H_MAG),
    "roller_r":     proj((-3.6, 35.2, 131.2), W_MAG, H_MAG),
    "trig_gate":    proj((3.5, 0.0, 91.8), W_MAG, H_MAG),
}
sc.render.filepath = str(QA_DIR / "mag_top_closeup_raw.png")
bpy.ops.render.render(write_still=True)

meta = {
    "cutaway": {"w": W_CUT, "h": H_CUT, "anchors": cut_anchors},
    "exploded": {"w": W_EXP, "h": H_EXP, "anchors": exp_anchors},
    "plate": {"w": W_BED, "h": H_BED},
    "mag_closeup": {"w": W_MAG, "h": H_MAG, "anchors": mag_anchors},
}
(QA_DIR / "render_anchors.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2))
print("\nALL 4 RENDERS COMPLETE!", flush=True)
